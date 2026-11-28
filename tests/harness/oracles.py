"""Test-only demo-rule reference oracle (WP-M0-04). NOT product code, NOT a qualified trade rule.

`demo_quantity_lot` / `demo-v0.1-not-qualified-for-trade` compares the quantity
candidates of one Invoice and one Packing List fixture for the same lot. It
exists only to give fixtures deterministic expected outcomes. Qualified
comparison rules belong to a trade-policy owner (S10-ADR-07, policy-gated).

It keeps the three Stage 6 axes separate:
- comparison_outcome (historical, never rewritten): MATCHED, POTENTIAL_DISCREPANCY,
  INCONCLUSIVE or NOT_RUN. "OPEN" is never an outcome.
- freshness: CURRENT, or STALE once a compared version is superseded.
- current_reliance: always UNKNOWN, because fixtures have no human review or
  confirmed link. This oracle never produces QUALIFIED or HELD.
"""
import copy

RULE_ID = 'demo_quantity_lot'
RULE_VERSION = 'demo-v0.1-not-qualified-for-trade'


def candidate(extraction, key):
    found = [c for c in extraction['field_candidates'] if c['field_key'] == key]
    if len(found) != 1:
        raise ValueError(f'{extraction["document_version_id"]}: expected exactly one {key!r} candidate')
    return found[0]


def compare(scenario_id, invoice, invoice_extraction, packing, packing_extraction, lot_ref):
    """Return a Stage 6 comparison_detail for the demo rule, at creation time (freshness CURRENT)."""
    qi, qp = candidate(invoice_extraction, 'quantity'), candidate(packing_extraction, 'quantity')
    differences = []
    if (qi['value_state'] != 'PRESENT' or qp['value_state'] != 'PRESENT'
            or invoice['lot_ref'] != lot_ref or packing['lot_ref'] != lot_ref):
        outcome = 'NOT_RUN'             # inputs not eligible; absence is never a discrepancy
    elif qi['uom'] != qp['uom']:
        outcome = 'INCONCLUSIVE'        # no qualified unit conversion exists
    elif qi['normalized_value'] == qp['normalized_value']:
        outcome = 'MATCHED'             # demo rule only; no compliance claim
    else:
        outcome = 'POTENTIAL_DISCREPANCY'
        differences = [{'field': 'quantity', 'invoice_value': qi['normalized_value'],
                        'packing_list_value': qp['normalized_value'], 'uom': qi['uom']}]
    return {
        'representation': 'DETAILED_COMPARISON',
        'comparison_id': f'cmp-syn-demo-{scenario_id.lower()}',
        'source_versions': [invoice['document_version_id'], packing['document_version_id']],
        'link_confirmation_id': f'link-syn-demo-{scenario_id.lower()}-not-confirmed',
        'scope': {'lot_ref': lot_ref},
        'comparison_outcome': outcome,
        'freshness': 'CURRENT',
        'current_reliance': 'UNKNOWN',
        'differences': differences,
    }


def apply_supersession(detail, superseded_version_ids):
    """A new version makes an earlier comparison STALE. Only freshness changes; no re-run."""
    out = copy.deepcopy(detail)
    if set(out['source_versions']) & set(superseded_version_ids):
        out['freshness'] = 'STALE'
    return out
