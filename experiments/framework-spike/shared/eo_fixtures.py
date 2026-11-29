"""Framework-neutral loader for the frozen WP-M1-01 oracles (EO-01 to EO-15).

The canonical inputs are read from ../WP-M1-01.md, never copied. Loading fails
if an input digest or an expected-outcome row differs from what was approved at
commit 9924a1d0be5ee237a215c6763bf3b442faa241b7 (ledger L-029).
"""
import hashlib
import json
import re
from pathlib import Path

SPEC = Path(__file__).resolve().parents[1] / 'WP-M1-01.md'

APPROVED_DIGESTS = {
    'EO-01': '30e30ace4bf2ae02b9326bed57adefe50218ee7da13310e32733b1373c478eed',
    'EO-02': '97e7956f9d0018b91ec1a797b5447cb034a1eedbcf787dc77183027480d34248',
    'EO-03': '6831b4989099a0ad9e61e82a439973e42a045b57af68220c93514a10c205a32e',
    'EO-04': '30762b59b395784c62974756256984c1dc90d4b892f59c659a479214acdb5cf4',
    'EO-05': '85682f2b126e4b454b55b5373c5a8be881325a9216f60c663c5e07e5fcd1409a',
    'EO-06': '30b102829d3e7b73c6e50f74a23faf1916bca8f9e2769e892ca4ebbd8e60bb89',
    'EO-07': '64e509024517c88a4803db3a14a59248835cce88463113d02f7c846714b3ac77',
    'EO-08': '9a996eb937f3507602dcb207868679883fd95bdea253a30e0fdf86da42f33ddd',
    'EO-09': 'b53d9946ed70aecd904cc7faa565279f40abaad574aceefc501777bc23b6f848',
    'EO-10': 'b0c78fbe3217857b8ba61c67fabbfce46d10df4407d3a8cf3a7624649f024541',
    'EO-11': '9d104040ba5f1a55e7017cccdc5c2598d33de53ef611249da1aaf7a66f777fa8',
    'EO-12': '02138c86b87ffc54331834107288845d8db8c62a9e22b1e14d86d32f8e71b0d2',
    'EO-13': 'ee438445795b9a140ed3f191f1d00723e936804c85efe26c7280d56c3cec32f7',
    'EO-14': 'd3504b70f405f541720f94c45fd28fde84d81e7545ae31ab49a5738e64f2217d',
    'EO-15': '97c956009ec73c84f90684b217bea17220eb01c694d98ba45f32dc5f8dbe1bc5',
}
# SHA-256 of the 15 expected-outcome table rows, joined by "\n".
APPROVED_ORACLE_ROWS = '356b0ff16d1e31f677c888e4a7868a049c2b8eb690fd1c04d248fdc4b0cf286e'


class FrozenFixtureError(Exception):
    pass


def digest(fixture_id, merged):
    text = json.dumps({'fixture_id': fixture_id, 'input': merged}, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=True)
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def load(spec=SPEC):
    """{fixture id: (merged input, digest)} for exactly EO-01 to EO-15."""
    text = Path(spec).read_text(encoding='utf-8')
    rows = re.findall(r'^\| EO-\d\d \|.*$', text, re.M)
    if hashlib.sha256('\n'.join(rows).encode('utf-8')).hexdigest() != APPROVED_ORACLE_ROWS:
        raise FrozenFixtureError('expected-outcome rows differ from the approved specification')
    base = json.loads(re.search(r'```json\n(\{.*?\})\n```', text, re.S).group(1))
    table = re.findall(r'^\| `(EO-\d\d)` \| `(\{.*?\})` \| `([0-9a-f]{64})` \|$', text, re.M)
    if [row[0] for row in table] != list(APPROVED_DIGESTS):
        raise FrozenFixtureError('fixture table does not list exactly EO-01 to EO-15 in order')
    out = {}
    for fixture_id, override, listed in table:
        merged = {**base, **json.loads(override)}
        computed = digest(fixture_id, merged)
        if not computed == listed == APPROVED_DIGESTS[fixture_id]:
            raise FrozenFixtureError(f'{fixture_id}: digest differs from the approved value')
        out[fixture_id] = (merged, computed)
    return out
