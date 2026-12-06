import logging
import os
import stat

import pytest

from globiq_ocr.platform_paths import IS_WINDOWS
from globiq_ocr.safety import private_workdir, install_redacting_logger


@pytest.mark.skipif(IS_WINDOWS, reason="POSIX file modes are not enforced on Windows")
def test_workdir_permissions_and_cleanup():
    with private_workdir() as d:
        assert d.is_dir()
        assert stat.S_IMODE(os.stat(d).st_mode) == 0o700
        (d / "x.png").write_bytes(b"1")
        path = d
    assert not path.exists()


def test_workdir_removed_on_exception():
    holder = {}
    with pytest.raises(ValueError):
        with private_workdir() as d:
            holder["d"] = d
            raise ValueError("boom")
    assert not holder["d"].exists()


def test_logger_rejects_free_text(caplog):
    log = install_redacting_logger()
    with caplog.at_level(logging.INFO, logger="globiq_ocr"):
        log.info("page_done page=%s seconds=%s text=%s", 1, 0.5, "ACME TRADING LLC")
    msg = caplog.records[-1].getMessage()
    assert "ACME" not in msg
    assert "[redacted]" in msg
    assert "page=1" in msg
