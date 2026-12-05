"""Value-level rules of Document Comparison 0.1 (deterministic, no ML, no tolerance, no unit conversion).

Every function receives the two Output candidates (dicts exactly as Stage 07 delivered them, or None when the document has no such candidate) and returns a `Verdict`. The rule catalogue
(config/comparison_rules.json) decides WHICH fields are compared; this module decides WHAT the values say. Order of reasoning, identical for every rule:

  1. a value that is absent from Output / not present on the document        -> MISSING_VALUE (two absent values are never a match, C2)
  2. a value Extraction or Interpretation flagged (ambiguous, unreadable ...) -> AMBIGUOUS
  3. the rule's own equality / relation on the normalised values
  4. a DIFFERENCE found on a value whose location Stage 06 did not fully verify, or whose table row is untrusted, is never asserted as MISMATCH -> REQUIRES_REVIEW
"""
import sys

sys.dont_write_bytecode = True

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from comparison.models import vocabulary as V  # noqa: E402
from comparison.models.document_view import UNTRUSTED_EXTRACTION, UNTRUSTED_INTERPRETATION, trust_of  # noqa: E402
from comparison.normalization import normalizers as N  # noqa: E402


class Verdict:
    __slots__ = ("outcome", "reasons", "explanation", "norm_a", "norm_b", "basis", "qualifiers", "category")

    def __init__(self, outcome, reasons, explanation, norm_a=None, norm_b=None, basis=None, qualifiers=None, category=None):
        self.outcome, self.reasons, self.explanation = outcome, list(reasons), explanation
        self.norm_a, self.norm_b, self.basis, self.qualifiers, self.category = norm_a, norm_b, basis or {}, list(qualifiers or []), category


def _text_of(cand):
    """The text to compare: Interpretation's value when it exists, else the raw value as extracted."""
    interp = cand.get("interpreted") or {}
    v = interp.get("value")
    return v if v not in (None, "") else cand.get("raw_value")


def classify(cand):
    """-> (state, reason, detail). state: ok | absent | not_applicable | ambiguous."""
    if cand is None:
        return "absent", "VALUE_NOT_IN_OUTPUT", "Output has no candidate for this field"
    st = cand.get("extraction_state")
    if st == "not_present":
        return "absent", "VALUE_NOT_PRESENT", "the field is not present on the document (a missing value is not zero)"
    if st == "not_applicable":
        return "not_applicable", "FIELD_NOT_APPLICABLE", "the field does not apply to this document"
    if st in UNTRUSTED_EXTRACTION:
        return "ambiguous", "VALUE_" + st.upper(), "Extraction marked the value %s" % st
    istat = (cand.get("interpreted") or {}).get("status")
    if istat in UNTRUSTED_INTERPRETATION:
        return "ambiguous", "INTERPRETATION_" + str(istat).upper(), "Interpretation marked the value %s: %s" % (istat, (cand.get("interpreted") or {}).get("reason"))
    return "ok", None, None


def _missing_or_ambiguous(ca, cb):
    sa, sb = classify(ca), classify(cb)
    if sa[0] == "ok" and sb[0] == "ok":
        return None
    if sa[0] == "absent" and sb[0] == "absent":
        return Verdict(V.MISSING_VALUE, ["BOTH_VALUES_MISSING"], "Both values are missing. Two missing values are never a match (rule C2).")
    for side, s in (("A", sa), ("B", sb)):
        if s[0] == "absent":
            return Verdict(V.MISSING_VALUE, [s[1], "MISSING_ON_" + side], "Side %s: %s." % (side, s[2]))
    for side, s in (("A", sa), ("B", sb)):
        if s[0] == "not_applicable":
            return Verdict(V.NOT_COMPARABLE, [s[1], "NOT_APPLICABLE_ON_" + side], "Side %s: %s." % (side, s[2]))
    bad = [(side, s) for side, s in (("A", sa), ("B", sb)) if s[0] == "ambiguous"]
    return Verdict(V.AMBIGUOUS, [s[1] for _, s in bad], "; ".join("Side %s: %s" % (side, s[2]) for side, s in bad))


def _limited(ca, cb, ra=None, rb=None):
    la, _ = trust_of(ca, ra)
    lb, _ = trust_of(cb, rb)
    return la != "verified_location" or lb != "verified_location"


def _guard(v, ca, cb, ra=None, rb=None):
    """Rule 4: a MISMATCH is only asserted on values whose location (and row) Stage 06 verified."""
    if v.outcome == V.MISMATCH and _limited(ca, cb, ra, rb):
        v.outcome = V.REQUIRES_REVIEW
        v.reasons = ["DIFFERENCE_ON_LIMITED_TRUST"] + v.reasons
        v.explanation += " The difference is NOT asserted as a mismatch: at least one value's location or table row is not fully verified."
    return v


# ------------------------------------------------------------------------------------------------------------------ header kinds
def cmp_reference(ca, cb, ra=None, rb=None):
    early = _missing_or_ambiguous(ca, cb)
    if early:
        return early
    ta, tb = _text_of(ca), _text_of(cb)
    na, nb = N.norm_reference(ta), N.norm_reference(tb)
    basis = {"normalisation": "N-REF (NFKC, whitespace collapsed, case-folded; separators kept)"}
    if na is None or nb is None:
        return Verdict(V.MISSING_VALUE, ["VALUE_EMPTY"], "A reference is empty after normalisation.", na, nb, basis)
    if na == nb:
        return Verdict(V.MATCH, [], "The two references are equal after N-REF normalisation.", na, nb, basis)
    if N.reference_without_separators(ta) == N.reference_without_separators(tb):
        return Verdict(V.REQUIRES_REVIEW, ["REFERENCE_FORMAT_VARIANT"], "The references differ only by separators (space - _ / .): they are NOT silently merged.", na, nb, basis)
    return _guard(Verdict(V.MISMATCH, ["REFERENCE_DIFFERS"], "The two references are different.", na, nb, basis), ca, cb, ra, rb)


def cmp_name(ca, cb, ra=None, rb=None, differ_outcome=V.MISMATCH):
    early = _missing_or_ambiguous(ca, cb)
    if early:
        return early
    ta, tb = _text_of(ca), _text_of(cb)
    na, nb = N.norm_name(ta), N.norm_name(tb)
    basis = {"normalisation": "N-NAME (NFKC, whitespace and line breaks collapsed, case-folded; punctuation and legal suffix kept)"}
    if na is None or nb is None:
        return Verdict(V.MISSING_VALUE, ["VALUE_EMPTY"], "A name is empty after normalisation.", na, nb, basis)
    if na == nb:
        return Verdict(V.MATCH, [], "The two names are equal after N-NAME normalisation.", na, nb, basis)
    ka, kb = N.name_tokens(ta), N.name_tokens(tb)
    if ka and kb and (ka <= kb or kb <= ka):
        return Verdict(V.REQUIRES_REVIEW, ["NAME_PARTIAL_OVERLAP"], "One name contains all words of the other (e.g. a legal suffix is missing): a human must decide whether they are the same party.", na, nb, basis)
    return _guard(Verdict(differ_outcome, ["NAME_DIFFERS"], "The two names are different.", na, nb, basis), ca, cb, ra, rb)


def cmp_description(ca, cb, ra=None, rb=None):
    v = cmp_name(ca, cb, ra, rb, differ_outcome=V.REQUIRES_REVIEW)
    if v.outcome == V.REQUIRES_REVIEW and "NAME_DIFFERS" in v.reasons:
        v.reasons = ["DESCRIPTION_DIFFERS"]
        v.explanation = "The item descriptions differ in wording; the item key is equal, so a human decides whether it is the same item."
    return v


def cmp_date(ca, cb, ra=None, rb=None):
    early = _missing_or_ambiguous(ca, cb)
    if early:
        return early
    ia, ib = ca.get("interpreted") or {}, cb.get("interpreted") or {}
    na = N.norm_date(ia.get("value")) if ia.get("type") == "date" else None
    nb = N.norm_date(ib.get("value")) if ib.get("type") == "date" else None
    if na is None or nb is None:
        return Verdict(V.AMBIGUOUS, ["DATE_NOT_INTERPRETED"], "At least one value is not an interpreted date (Interpretation's day/month decision is required).", na, nb)
    basis = {"normalisation": "N-DATE (Interpretation's ISO date)", "assumptions_A": ia.get("assumptions") or [], "assumptions_B": ib.get("assumptions") or []}
    if na == nb:
        return Verdict(V.MATCH, [], "The two dates are equal (as interpreted by Stage 05).", na, nb, basis)
    return _guard(Verdict(V.MISMATCH, ["DATE_DIFFERS"], "The two dates are different.", na, nb, basis), ca, cb, ra, rb)


def cmp_receipt_date(ca, cb, cc, ra=None, rb=None):
    """GRN receipt date versus the PO delivery date (cb) and the PO date (cc, optional). Early receipts need context (config note); lateness is NOT evaluated."""
    early = _missing_or_ambiguous(ca, cb)
    if early:
        return early
    ia, ib = ca.get("interpreted") or {}, cb.get("interpreted") or {}
    na = N.norm_date(ia.get("value")) if ia.get("type") == "date" else None
    nb = N.norm_date(ib.get("value")) if ib.get("type") == "date" else None
    if na is None or nb is None:
        return Verdict(V.AMBIGUOUS, ["DATE_NOT_INTERPRETED"], "A date is not interpreted.", na, nb)
    nc = None
    if cc is not None and classify(cc)[0] == "ok" and (cc.get("interpreted") or {}).get("type") == "date":
        nc = N.norm_date((cc.get("interpreted") or {}).get("value"))
    basis = {"rule": "ISO dates compare lexicographically; only an EARLY receipt is flagged", "po_order_date": nc}
    if nc is not None and na < nc:
        return Verdict(V.REQUIRES_REVIEW, ["RECEIPT_BEFORE_ORDER_DATE"], "The receipt date is before the PO date: needs version/context review.", na, nb, basis)
    if na < nb:
        return Verdict(V.REQUIRES_REVIEW, ["RECEIPT_EARLIER_THAN_DELIVERY_DATE"], "The goods were received before the agreed delivery date: an early date needs version/context review.", na, nb, basis)
    return Verdict(V.MATCH, [], "The receipt date is not earlier than the PO delivery date (lateness is not evaluated: no business rule exists).", na, nb, basis)


def cmp_count(ca, cb, ra=None, rb=None):
    early = _missing_or_ambiguous(ca, cb)
    if early:
        return early
    na, nb = N.norm_decimal((ca.get("interpreted") or {}).get("value")), N.norm_decimal((cb.get("interpreted") or {}).get("value"))
    if na is None or nb is None:
        return Verdict(V.AMBIGUOUS, ["VALUE_NOT_NUMERIC"], "A count is not an interpreted number.")
    basis = {"normalisation": "N-DECIMAL"}
    if na == nb:
        return Verdict(V.MATCH, [], "The two counts are equal.", N.decimal_text(na), N.decimal_text(nb), basis)
    return Verdict(V.REQUIRES_REVIEW, ["COUNT_DIFFERS"], "The counts differ. Package counts can have a different meaning on the two documents, so this is for a human, not a mismatch.",
                   N.decimal_text(na), N.decimal_text(nb), basis)


def cmp_weight(ca, cb, ra=None, rb=None):
    early = _missing_or_ambiguous(ca, cb)
    if early:
        return early
    ia, ib = ca.get("interpreted") or {}, cb.get("interpreted") or {}
    ua, ub = N.norm_unit(ia.get("raw_unit") or ia.get("unit")), N.norm_unit(ib.get("raw_unit") or ib.get("unit"))
    na, nb = N.norm_decimal(ia.get("raw_number") or ia.get("value")), N.norm_decimal(ib.get("raw_number") or ib.get("value"))
    if na is None or nb is None or ua is None or ub is None:
        return Verdict(V.AMBIGUOUS, ["WEIGHT_NOT_INTERPRETED"], "A weight lacks a number or a unit.")
    basis = {"unit_A": ua, "unit_B": ub, "conversion": "never"}
    if ua != ub:
        return Verdict(V.NOT_COMPARABLE, ["UNIT_DIFFERENT"], "The weights are printed in different units (%s / %s). No conversion is applied." % (ua, ub), "%s %s" % (N.decimal_text(na), ua), "%s %s" % (N.decimal_text(nb), ub), basis)
    if na == nb:
        return Verdict(V.MATCH, [], "The two total weights are equal in the same unit.", "%s %s" % (N.decimal_text(na), ua), "%s %s" % (N.decimal_text(nb), ub), basis)
    return Verdict(V.REQUIRES_REVIEW, ["WEIGHT_DIFFERS"], "The weights differ. A total weight may mean net, gross or with packaging on different documents: for a human.",
                   "%s %s" % (N.decimal_text(na), ua), "%s %s" % (N.decimal_text(nb), ub), basis)


def cmp_role_note(ca, cb, ra=None, rb=None):
    early = _missing_or_ambiguous(ca, cb)
    if early:
        return early
    na, nb = N.norm_name(_text_of(ca)), N.norm_name(_text_of(cb))
    return Verdict(V.NOT_COMPARABLE, ["ROLE_DIFFERENT"], "A consignee is not automatically the buyer; the two roles are not equated. The values are shown for the reviewer (%s)." %
                   ("equal text" if na == nb else "different text"), na, nb, {"values_equal_text": na == nb})


# ------------------------------------------------------------------------------------------------------------------ money / currency
def currency_of(cand):
    cur = ((cand or {}).get("interpreted") or {}).get("currency") or {}
    if cur.get("code"):
        return ("code", str(cur["code"]).upper())
    if cur.get("symbol"):
        return ("symbol", cur["symbol"])
    sym = ((cand or {}).get("interpreted") or {}).get("symbol")
    return ("symbol", sym) if sym else None


def currency_basis(ca, cb):
    """-> (state, qualifier, detail). state: ok | incompatible | uncertain."""
    a, b = currency_of(ca), currency_of(cb)
    if a is None and b is None:
        return "ok", "CURRENCY_NOT_STATED", "neither amount states a currency"
    if a is None or b is None:
        return "uncertain", None, "a currency is stated on one side only"
    if a[0] == "code" and b[0] == "code":
        return ("ok", None, "the same currency code %s" % a[1]) if a[1] == b[1] else ("incompatible", None, "different currency codes %s / %s (never converted)" % (a[1], b[1]))
    if a[0] == "symbol" and b[0] == "symbol":
        return ("ok", "CURRENCY_SYMBOL_ONLY", "the same bare symbol %s on both; a symbol does not establish a currency code" % a[1]) if a[1] == b[1] \
            else ("incompatible", None, "different currency symbols %s / %s (never converted)" % (a[1], b[1]))
    return "uncertain", None, "a currency code on one side and only a symbol on the other"


def cmp_currency(ca, cb, ra=None, rb=None):
    early = _missing_or_ambiguous(ca, cb)
    if early:
        return early
    state, qual, detail = currency_basis(ca, cb)
    basis = {"A": currency_of(ca), "B": currency_of(cb)}
    if state == "incompatible":
        return Verdict(V.NOT_COMPARABLE, ["CURRENCY_DIFFERENT"], "The amounts are in different currencies: %s." % detail, basis=basis)
    if state == "uncertain":
        return Verdict(V.REQUIRES_REVIEW, ["CURRENCY_BASIS_UNCERTAIN"], "The currency basis is uncertain: %s." % detail, basis=basis)
    return Verdict(V.MATCH, [], "Currency basis: %s." % detail, basis=basis, qualifiers=[qual] if qual else [])


def cmp_money(ca, cb, ra=None, rb=None, policy="equal_review"):
    early = _missing_or_ambiguous(ca, cb)
    if early:
        return early
    na, nb = N.norm_decimal((ca.get("interpreted") or {}).get("value")), N.norm_decimal((cb.get("interpreted") or {}).get("value"))
    if na is None or nb is None:
        return Verdict(V.AMBIGUOUS, ["VALUE_NOT_NUMERIC"], "An amount is not an interpreted number.")
    state, qual, detail = currency_basis(ca, cb)
    basis = {"normalisation": "N-DECIMAL (exact, no tolerance)", "currency_basis": detail, "currency_A": currency_of(ca), "currency_B": currency_of(cb)}
    qualifiers = [qual] if qual else []
    ta, tb = N.decimal_text(na), N.decimal_text(nb)
    if state == "incompatible":
        return Verdict(V.NOT_COMPARABLE, ["CURRENCY_DIFFERENT"], "The amounts are in different currencies: %s." % detail, ta, tb, basis)
    if state == "uncertain":
        return Verdict(V.REQUIRES_REVIEW, ["CURRENCY_BASIS_UNCERTAIN"], "The currency basis is uncertain: %s." % detail, ta, tb, basis)
    if na == nb:
        return Verdict(V.MATCH, [], "The two amounts are equal (%s)." % detail, ta, tb, basis, qualifiers)
    if policy == "credit_total":
        if na > nb:
            return Verdict(V.REQUIRES_REVIEW, ["CREDIT_EXCEEDS_INVOICE_AMOUNT"], "The credit amount is higher than the invoice amount: needs context and review, not an automatic financial action.", ta, tb, basis, qualifiers)
        return Verdict(V.REQUIRES_REVIEW, ["PARTIAL_CREDIT_AMOUNT"], "The credit amount is lower than the invoice amount: consistent with a partial credit note, which a human confirms.", ta, tb, basis, qualifiers)
    if policy == "equal_strict":
        return _guard(Verdict(V.MISMATCH, ["AMOUNT_DIFFERS"], "The two amounts are different.", ta, tb, basis, qualifiers), ca, cb, ra, rb)
    return Verdict(V.REQUIRES_REVIEW, ["AMOUNT_DIFFERS"], "The two amounts differ; a business case (price adjustment, freight terms) may explain it: for a human.", ta, tb, basis, qualifiers)


# ------------------------------------------------------------------------------------------------------------------ quantities (item level)
def unit_of(row, qty_cand, unit_field):
    cell = (row or {}).get("cells", {}).get(unit_field)
    if cell is not None and cell.get("extraction_state") == "extracted":
        u = N.norm_unit(_text_of(cell))
        if u:
            return u
    return N.norm_unit(((qty_cand or {}).get("interpreted") or {}).get("unit"))


def _dec(cand):
    if cand is None:
        return None
    return N.norm_decimal((cand.get("interpreted") or {}).get("value"))


def cmp_quantity(ca, cb, ra, rb, policy, unit_field, strict_units, ctx_a=None, ctx_b=None):
    """ctx_a / ctx_b: optional dicts {"ordered": cand, "backordered": cand} read from the row that carries the shipment context (packing slip)."""
    early = _missing_or_ambiguous(ca, cb)
    if early:
        return early
    na, nb = _dec(ca), _dec(cb)
    if na is None or nb is None:
        return Verdict(V.AMBIGUOUS, ["VALUE_NOT_NUMERIC"], "A quantity is not an interpreted number.")
    ta, tb = N.decimal_text(na), N.decimal_text(nb)
    ua, ub = unit_of(ra, ca, unit_field), unit_of(rb, cb, unit_field)
    basis = {"normalisation": "N-DECIMAL (exact, no tolerance)", "unit_A": ua, "unit_B": ub, "policy": policy, "conversion": "never"}
    qualifiers = []
    if ua and ub:
        if ua != ub:
            return Verdict(V.NOT_COMPARABLE, ["UNIT_DIFFERENT"], "The quantities are in different units (%s / %s). No conversion is applied." % (ua, ub), ta, tb, basis)
    elif ua or ub:
        return Verdict(V.REQUIRES_REVIEW, ["UNIT_ON_ONE_SIDE_ONLY"], "A unit is printed on one document only (%s): the two scopes cannot be confirmed to be the same." % (ua or ub), ta, tb, basis)
    else:
        if strict_units:
            return Verdict(V.NOT_COMPARABLE, ["UNIT_NOT_STATED"], "Neither document prints a unit and strict-unit mode is on: no basis for comparison.", ta, tb, basis)
        qualifiers.append("UNITS_NOT_STATED")
    ca_ctx, cb_ctx = ctx_a or {}, ctx_b or {}
    v = _POLICIES[policy](na, nb, ta, tb, basis, ca_ctx, cb_ctx)
    v.qualifiers = qualifiers + v.qualifiers
    if v.outcome == V.MATCH and "UNITS_NOT_STATED" in qualifiers:
        v.explanation += " Neither document prints a unit: only the numbers are equal."
    return _guard(v, ca, cb, ra, rb)


def _p_equal_strict(na, nb, ta, tb, basis, xa, xb):
    if na == nb:
        return Verdict(V.MATCH, [], "The two quantities are equal.", ta, tb, basis)
    return Verdict(V.MISMATCH, ["QUANTITY_DIFFERS"], "The two quantities are different (%s / %s)." % (ta, tb), ta, tb, basis)


def _p_received_vs_ordered(na, nb, ta, tb, basis, xa, xb):  # A = received, B = ordered
    if na == nb:
        return Verdict(V.MATCH, [], "Received equals ordered.", ta, tb, basis)
    if na < nb:
        return Verdict(V.REQUIRES_REVIEW, ["RECEIVED_LESS_THAN_ORDERED"], "Received %s of %s ordered: possibly a partial receipt. Whether a partial receipt is acceptable is an unresolved business rule." % (ta, tb), ta, tb, basis)
    return Verdict(V.REQUIRES_REVIEW, ["RECEIVED_MORE_THAN_ORDERED"], "Received %s against %s ordered: a possible over-receipt alert." % (ta, tb), ta, tb, basis)


def _shortfall(ctx, shipped):
    """-> reason code or None. The document that prints shipment context shows a shortfall when: backordered > 0 (PARTIAL_SHIPMENT_DOCUMENTED) or shipped < ordered without any backorder (SHORT_SHIPMENT_NOT_BACKORDERED).
    Both are cases for a human; neither is an automatic error, and neither is silently treated as a match."""
    back, ordered = _dec((ctx or {}).get("backordered")), _dec((ctx or {}).get("ordered"))
    if back is not None and back > 0:
        return "PARTIAL_SHIPMENT_DOCUMENTED"
    if ordered is not None and shipped is not None and shipped < ordered:
        return "SHORT_SHIPMENT_NOT_BACKORDERED"
    return None


def _p_invoice_vs_packing(na, nb, ta, tb, basis, xa, xb):  # A = invoiced, B = shipped (+context on B)
    code = _shortfall(xb, nb)
    basis["shipment_shortfall_on_packing_slip"] = code
    if na == nb:
        note = " The packing slip shows a shortfall against its own ordered quantity (%s)." % code if code else ""
        return Verdict(V.MATCH, [], "Invoiced quantity equals shipped quantity." + note, ta, tb, basis)
    if na > nb and code:
        return Verdict(V.REQUIRES_REVIEW, [code], "Invoiced %s but shipped %s; the packing slip itself shows a shortfall (%s). A partial or short shipment is not an automatic error: for a human." % (ta, tb, code), ta, tb, basis)
    return Verdict(V.MISMATCH, ["QUANTITY_DIFFERS"], "Invoiced %s versus shipped %s and the packing slip shows no shortfall against its own ordered quantity." % (ta, tb), ta, tb, basis)


def _p_invoice_vs_shipping_order(na, nb, ta, tb, basis, xa, xb):  # A = invoiced, B = shipping order quantity
    if na == nb:
        return Verdict(V.MATCH, [], "Invoiced quantity equals the shipping-order quantity.", ta, tb, basis)
    if nb < na:
        return Verdict(V.REQUIRES_REVIEW, ["POSSIBLE_PARTIAL_SHIPMENT"], "Shipping order carries %s against %s invoiced: possibly a partial shipment (the shipping order prints no backorder information)." % (tb, ta), ta, tb, basis)
    return Verdict(V.MISMATCH, ["QUANTITY_DIFFERS"], "The shipping order carries more (%s) than was invoiced (%s)." % (tb, ta), ta, tb, basis)


def _p_packing_vs_shipping_order(na, nb, ta, tb, basis, xa, xb):  # A = packed shipped (+context on A), B = shipping-order quantity
    code = _shortfall(xa, na)
    basis["shipment_shortfall_on_packing_slip"] = code
    if na == nb:
        return Verdict(V.MATCH, [], "Packed quantity equals the shipping-order quantity.", ta, tb, basis)
    if code:
        return Verdict(V.REQUIRES_REVIEW, [code], "Packed %s, shipping order %s; the packing slip shows a shortfall (%s): for a human." % (ta, tb, code), ta, tb, basis)
    return Verdict(V.MISMATCH, ["QUANTITY_DIFFERS"], "Packed %s versus shipping order %s and the packing slip shows no shortfall." % (ta, tb), ta, tb, basis)


def _p_credit_vs_invoiced(na, nb, ta, tb, basis, xa, xb):  # A = credited, B = invoiced
    if na == nb:
        return Verdict(V.MATCH, [], "Credited quantity equals invoiced quantity.", ta, tb, basis)
    if na < nb:
        return Verdict(V.REQUIRES_REVIEW, ["PARTIAL_CREDIT"], "Credited %s of %s invoiced: consistent with a partial credit note, which a human confirms." % (ta, tb), ta, tb, basis)
    return Verdict(V.REQUIRES_REVIEW, ["CREDIT_EXCEEDS_INVOICED"], "Credited %s against %s invoiced: needs context and review, not an automatic financial action." % (ta, tb), ta, tb, basis)


_POLICIES = {"equal_strict": _p_equal_strict, "received_vs_ordered": _p_received_vs_ordered, "invoice_vs_packing": _p_invoice_vs_packing,
             "invoice_vs_shipping_order": _p_invoice_vs_shipping_order, "packing_vs_shipping_order": _p_packing_vs_shipping_order, "credit_vs_invoiced": _p_credit_vs_invoiced}
POLICY_NAMES = tuple(_POLICIES)
