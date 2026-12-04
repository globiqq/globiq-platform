"""Deterministic regression tests for Intake's HTTP 429 handling (Phase 1.1).

No network and no real waiting: `requests.get` is replaced by a scripted fake and `time.sleep` by a recorder.
They pin: bounded retries, exponential backoff, Retry-After, the new failure code, and that every other
status keeps the behaviour it had before the change.

Run (from the project root):
    set PYTHONDONTWRITEBYTECODE=1 && python -m pytest ragab_nlp/tests/intake -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "intake"))
import intake_stage as I  # noqa: E402


class FakeResponse:
    def __init__(self, status, body=None, headers=None, text="", chunks=(b"%PDF-1.4 x",)):
        self.status_code, self._body, self.headers, self.text, self._chunks = status, body, headers or {}, text, chunks
        self.closed = False

    def json(self):
        if self._body is None:
            raise ValueError("not json")
        return self._body

    def iter_content(self, size):
        return iter(self._chunks)

    def close(self):
        self.closed = True

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


@pytest.fixture
def net(monkeypatch):
    """Scripted responses + recorded sleeps. net.script = list of responses/exceptions, consumed in order."""
    class Net:
        script, calls, sleeps = [], 0, []
    n = Net()
    n.script, n.calls, n.sleeps = [], 0, []

    def fake_get(url, **kw):
        n.calls += 1
        item = n.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return item

    monkeypatch.setattr(I.requests, "get", fake_get)
    monkeypatch.setattr(I.time, "sleep", lambda s: n.sleeps.append(s))
    return n


def r429(**headers):
    return FakeResponse(429, text="<html>Too Many Requests</html>", headers=headers)


OK = {"rows": [{"row": {"file_name": "x.pdf"}}], "num_rows_total": 7}


# --- api_get ---------------------------------------------------------------------
def test_429_then_success_returns_the_data_and_backs_off_exponentially(net):
    net.script = [r429(), r429(), FakeResponse(200, OK)]
    assert I.api_get("u", {}) == OK
    assert net.calls == 3 and net.sleeps == [2.0, 4.0]


def test_retry_after_seconds_is_honoured(net):
    net.script = [r429(**{"Retry-After": "7"}), FakeResponse(200, OK)]
    I.api_get("u", {})
    assert net.sleeps == [7.0]


def test_retry_after_is_capped_and_invalid_values_fall_back_to_backoff(net):
    net.script = [r429(**{"Retry-After": "99999"}), r429(**{"Retry-After": "soon"}), r429(**{"Retry-After": "-5"}), FakeResponse(200, OK)]
    I.api_get("u", {})
    assert net.sleeps == [I.BACKOFF_CAP_S, 4.0, 0.0]  # capped; unparsable -> 2*2**1; negative -> 0 (never negative)


def test_backoff_is_capped_and_retries_are_bounded(net):
    net.script = [r429() for _ in range(I.RATE_LIMIT_RETRIES + 5)]
    with pytest.raises(I.IntakeError) as err:
        I.api_get("u", {})
    assert err.value.code == "source_rate_limited" and "HTTP 429" in err.value.message
    assert net.calls == I.RATE_LIMIT_RETRIES + 1          # the first attempt plus the bounded retries, no more
    assert len(net.sleeps) == I.RATE_LIMIT_RETRIES
    assert net.sleeps == sorted(net.sleeps) and max(net.sleeps) <= I.BACKOFF_CAP_S


def test_429_does_not_use_up_the_transient_error_budget(net):
    net.script = [FakeResponse(500, text="boom"), r429(), r429(), FakeResponse(500, text="boom"), FakeResponse(200, OK)]
    assert I.api_get("u", {}, tries=3) == OK
    assert net.calls == 5


# --- behaviour that must NOT have changed ----------------------------------------------
def test_404_is_still_config_not_found_without_any_wait(net):
    net.script = [FakeResponse(404, text="nope")]
    with pytest.raises(I.IntakeError) as err:
        I.api_get("u", {})
    assert err.value.code == "dataset_config_not_found" and net.sleeps == [] and net.calls == 1


@pytest.mark.parametrize("status", [400, 401, 403, 422])
def test_other_4xx_are_still_rejected_immediately(net, status):
    net.script = [FakeResponse(status, text="no")]
    with pytest.raises(I.IntakeError) as err:
        I.api_get("u", {})
    assert err.value.code == "source_request_rejected" and net.sleeps == [] and net.calls == 1


def test_5xx_still_retried_three_times_with_a_2_second_pause_then_source_unreachable(net):
    net.script = [FakeResponse(503, text="x")] * 3
    with pytest.raises(I.IntakeError) as err:
        I.api_get("u", {})
    assert err.value.code == "source_unreachable" and net.calls == 3 and net.sleeps == [2, 2]


def test_network_errors_and_non_json_bodies_keep_the_old_retry_behaviour(net):
    net.script = [I.requests.ConnectionError("down"), FakeResponse(200, None), FakeResponse(200, OK)]
    assert I.api_get("u", {}) == OK and net.sleeps == [2, 2]


# --- download_pdf ----------------------------------------------------------------------
def test_download_retries_a_429_and_returns_the_bytes(net):
    first = r429(**{"Retry-After": "3"})
    net.script = [first, FakeResponse(200, headers={"content-length": "10"}, chunks=(b"%PDF-1.4 x",))]
    assert I.download_pdf("src", 1000) == b"%PDF-1.4 x"
    assert net.sleeps == [3.0] and first.closed


def test_download_gives_up_after_bounded_429s_with_the_rate_limit_code(net):
    net.script = [r429() for _ in range(I.RATE_LIMIT_RETRIES + 3)]
    with pytest.raises(I.IntakeError) as err:
        I.download_pdf("src", 1000)
    assert err.value.code == "source_rate_limited" and len(net.sleeps) == I.RATE_LIMIT_RETRIES


def test_download_non_429_errors_are_unchanged(net):
    net.script = [FakeResponse(403)]
    with pytest.raises(I.IntakeError) as err:
        I.download_pdf("src", 1000)
    assert err.value.code == "download_failed" and net.sleeps == []


# --- the whole stage ---------------------------------------------------------------------
def test_run_intake_reports_a_persistent_rate_limit_as_an_explicit_rejection(net):
    net.script = [r429() for _ in range(I.RATE_LIMIT_RETRIES + 3)]
    rec = I.run_intake("invoice", "validation", 3)
    assert rec["status"] == "rejected" and rec["failure"]["code"] == "source_rate_limited"
    assert rec["document_id"] == I.make_document_id("invoice", "validation", 3)  # id is unchanged by the fix
