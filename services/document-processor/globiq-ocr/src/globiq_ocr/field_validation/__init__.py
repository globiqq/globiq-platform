"""Field-type validation of OCR text for critical trade-document values.

For the consumer of OCR output (Ragab's NLP side): after a field has been extracted from the OCR lines, call
`validate(field_type, text)` to check it against what that field type allows. The OCR response itself is never
changed: handoff 0.1 returns text exactly as read.

    >>> validate("iban", "GB580FX103603665258293").value       # O and I read as 0 and 1, confirmed by checksum
    'GB58OFXI03603665258293'
    >>> validate("amount", "51.41").status
    'valid'

Principles (details in docs/FIELD_VALIDATION.md):
- A look-alike character (O/0, I/1, S/5, ...) is corrected only where a checksum confirms it (IBAN, container
  number) and exactly one reading passes. Elsewhere the reading is a suggestion in `candidates`, never applied.
- A separator repair in a number ('482.378.40' -> 482378.40) is applied only if the OCR line was not flagged
  low_confidence; otherwise it is a suggestion.
- Nothing is replaced globally.
- Where several readings are possible, the value is `invalid` with reason `ambiguous`: nothing is guessed.
- A value that is already well formed is returned unchanged (`valid`).
"""
from __future__ import annotations

from .checks import CORRECTED, INVALID, UNCHECKED, VALID, Result
from .codes import (validate_container, validate_currency, validate_hs_code, validate_iban, validate_identifier,
                    validate_swift)
from .dates import validate_date
from .numbers import validate_number

FIELD_TYPES = ("iban", "container_number", "swift", "currency", "date", "amount", "count", "measure", "hs_code",
               "identifier")


def validate(field_type: str, text: str | None, *, decimal_separator: str | None = None, decimals: int | None = None,
             date_order: str | None = None, low_confidence: bool = False) -> Result:
    """Validate one extracted value.

    decimal_separator  '.' or ',' if the document's number convention is known (amount, count, measure)
    decimals           required number of decimal places (amount, measure), e.g. 2 for money
    date_order         'DMY' or 'MDY' for numeric dates such as 05/07/2026
    low_confidence     True if the OCR line carrying the value was flagged low_confidence (no number repairs then)
    """
    if decimal_separator not in (None, ".", ","):
        raise ValueError("decimal_separator must be '.', ',' or None")
    if date_order not in (None, "DMY", "MDY"):
        raise ValueError("date_order must be 'DMY', 'MDY' or None")
    text = "" if text is None else str(text)
    if field_type == "iban":
        return validate_iban(text)
    if field_type == "container_number":
        return validate_container(text)
    if field_type == "swift":
        return validate_swift(text)
    if field_type == "currency":
        return validate_currency(text)
    if field_type == "date":
        return validate_date(text, date_order)
    if field_type in ("amount", "count", "measure"):
        return validate_number(field_type, text, decimal_separator, decimals, low_confidence)
    if field_type == "hs_code":
        return validate_hs_code(text)
    if field_type == "identifier":
        return validate_identifier(text)
    return Result(field_type, UNCHECKED, text, reason="unknown_field_type")


from .context import FieldContext  # noqa: E402
from .review import (ACCEPT_CONFIDENCE, ACCEPTED, DECISIONS, NEEDS_REVIEW, REJECTED, REVIEW_PAGE_FLAGS,  # noqa: E402
                     Review, review, review_block_value)

__all__ = ["validate", "Result", "FIELD_TYPES", "VALID", "CORRECTED", "INVALID", "UNCHECKED",
           "review", "review_block_value", "Review", "ACCEPTED", "NEEDS_REVIEW", "REJECTED", "DECISIONS",
           "ACCEPT_CONFIDENCE", "REVIEW_PAGE_FLAGS", "FieldContext"]
