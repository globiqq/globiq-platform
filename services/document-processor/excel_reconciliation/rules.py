"""The reconciliation rule catalogue (xl-rules/0.1). Every finding, comparison and explanation names one of these ids."""

DIRECTION = "B_MINUS_A"
DIRECTION_TEXT = "Every signed difference is Document B minus Document A (B - A). A positive difference means B records more than A."

RULES = {
    # -- item matching
    "XR-MATCH-ITEM-CODE": {"title": "Match items by normalized item code", "kind": "MATCHING",
                           "text": "Rows are matched on the normalized item code (trimmed, internal spaces collapsed, upper-cased), independent of row order. No fuzzy matching."},
    "XR-ITEM-MISSING": {"title": "Item present in one workbook only", "kind": "MATCHING", "text": "An item code found in one workbook and not in the other is reported as MISSING."},
    "XR-ITEM-DUPLICATE": {"title": "Duplicate item code", "kind": "MATCHING",
                          "text": "An item code on more than one data row of the same workbook is AMBIGUOUS: the right row cannot be chosen automatically, so the item is not compared."},
    "XR-ITEM-NO-IDENTIFIER": {"title": "Data row without a usable item code", "kind": "DATA_QUALITY", "text": "A row with quantities or amounts but an empty or unreadable item code cannot be matched."},
    # -- field comparisons
    "XR-QTY-PO": {"title": "PO quantity", "kind": "COMPARISON", "formula": "difference = B.PO_QUANTITY - A.PO_QUANTITY"},
    "XR-PRICE-UNIT-COST": {"title": "Unit cost", "kind": "COMPARISON", "formula": "difference = B.UNIT_COST - A.UNIT_COST"},
    "XR-PRICE-RETAIL": {"title": "Unit retail price", "kind": "COMPARISON", "formula": "difference = B.UNIT_RETAIL_PRICE - A.UNIT_RETAIL_PRICE"},
    "XR-AMT-PO": {"title": "PO amount", "kind": "COMPARISON", "formula": "difference = B.PO_AMOUNT - A.PO_AMOUNT"},
    "XR-QTY-RECEIVED": {"title": "Received quantity", "kind": "COMPARISON",
                        "formula": "difference = B.received - A.received, where received is the mapped received column or the sum of the row's RECEIPT event cells"},
    "XR-AMT-RECEIVED": {"title": "Received amount", "kind": "COMPARISON", "formula": "difference = B.RECEIVED_AMOUNT - A.RECEIVED_AMOUNT"},
    "XR-QTY-OUTSTANDING": {"title": "Outstanding quantity", "kind": "COMPARISON", "formula": "difference = B.OUTSTANDING_QUANTITY - A.OUTSTANDING_QUANTITY"},
    "XR-AMT-OUTSTANDING": {"title": "Outstanding amount", "kind": "COMPARISON", "formula": "difference = B.OUTSTANDING_AMOUNT - A.OUTSTANDING_AMOUNT"},
    "XR-QTY-RECORDED-TOTAL": {"title": "Recorded total quantity", "kind": "COMPARISON", "formula": "difference = B.RECORDED_TOTAL_QUANTITY - A.RECORDED_TOTAL_QUANTITY"},
    "XR-NUM-FLOAT-PRECISION": {"title": "Binary floating-point precision", "kind": "COMPARISON",
                               "text": "Two values that differ by no more than 0.000001, where at least one is a stored binary floating-point result, are a MATCH with a note. Nothing else is tolerated."},
    "XR-UNIT-CONFLICT": {"title": "Declared units differ", "kind": "COMPARISON", "text": "Quantities with different declared units are NOT_COMPARABLE. No conversion is made."},
    "XR-CURRENCY-CONFLICT": {"title": "Declared currencies differ", "kind": "COMPARISON", "text": "Amounts with different declared currencies are NOT_COMPARABLE. No exchange rate is applied."},
    # -- returns and events
    "XR-RETURN-RECORDED": {"title": "Recorded return", "kind": "RETURNS",
                           "text": "A dated return (quantity and the reason text exactly as written) is reported for review. Returns are never netted against received or outstanding quantities."},
    "XR-RETURN-UNPARSED": {"title": "Return cell not readable", "kind": "RETURNS", "text": "A return cell that is neither a number nor 'quantity (reason)' is kept as raw text for review."},
    "XR-RETURN-QTY-CONSISTENCY": {"title": "Return quantity recorded twice", "kind": "RETURNS",
                                  "text": "When the same workbook records a return as a number and as 'quantity (reason)' for the same date, the two quantities are compared."},
    "XR-EVENT-UNRESOLVED": {"title": "Dated quantity of unresolved kind", "kind": "RETURNS",
                            "text": "A dated quantity whose column is not confirmed as RECEIPT, SCHEDULE or RETURN makes the derived received quantity AMBIGUOUS."},
    # -- calculation checks
    "XR-CALC-FORMULA": {"title": "Stored formula result re-check", "kind": "CALCULATION",
                        "text": "A recognised same-row formula (X*Y, X-Y, X+Y, SUM of a row range, =X) is recomputed with exact decimals from the stored values of the cells it references and compared with the stored result. Formulas are not executed."},
    "XR-CALC-PRODUCT": {"title": "Amount equals quantity x unit cost", "kind": "CALCULATION",
                        "text": "For a typed (non-formula) amount, checks amount = quantity x unit cost. This definition is an ASSUMPTION suggested by the column mapping, not an approved accounting rule."},
    "XR-CALC-TOTAL-SPANS-RETURNS": {"title": "Total includes return columns", "kind": "CALCULATION",
                                    "text": "A total or balance column whose formula range includes return-event columns is flagged: whether returns are counted as received is unresolved."},
    # -- explanations
    "XE-RETURN-QTY-EQUALS-DIFF": {"title": "Difference equals a recorded return quantity", "kind": "EXPLANATION",
                                  "text": "POSSIBLE_EXPLANATION when the absolute quantity difference equals one recorded return quantity (or the item's total recorded returns). Not proof of cause."},
    "XE-SCHEDULE-QTY-EQUALS-DIFF": {"title": "Difference equals a scheduled quantity", "kind": "EXPLANATION",
                                    "text": "POSSIBLE_EXPLANATION when the absolute quantity difference equals the item's SCHEDULE event total in one workbook (scheduled, not yet received, quantities counted in one figure). Not proof of cause."},
    "XE-RETURN-AMOUNT-EQUALS-DIFF": {"title": "Difference equals a recorded return valued at unit cost", "kind": "EXPLANATION",
                                     "text": "POSSIBLE_EXPLANATION when the absolute amount difference equals a recorded return quantity x the item's unit cost. Not proof of cause."},
    "XE-PRICE-DRIVES-AMOUNT": {"title": "Amount difference consistent with unit-cost difference", "kind": "EXPLANATION",
                               "text": "POSSIBLE_EXPLANATION when quantities agree and the amount difference equals quantity x unit-cost difference."},
    "XE-QTY-DRIVES-AMOUNT": {"title": "Amount difference consistent with quantity difference", "kind": "EXPLANATION",
                             "text": "POSSIBLE_EXPLANATION when unit costs agree and the amount difference equals unit cost x quantity difference."},
    "XE-RECEIVED-DRIVES-OUTSTANDING": {"title": "Outstanding difference mirrors received difference", "kind": "EXPLANATION",
                                       "text": "POSSIBLE_EXPLANATION when PO quantities agree and the outstanding difference is the negative of the received difference."},
    "XE-STALE-STORED-RESULT": {"title": "Stored formula result inconsistent", "kind": "EXPLANATION",
                               "text": "POSSIBLE_EXPLANATION when a compared value is a stored formula result that does not agree with its own formula."},
    "XE-KEY-VARIANT": {"title": "Possible item-code variant", "kind": "EXPLANATION",
                       "text": "POSSIBLE_EXPLANATION for a missing item when the other workbook has an unmatched code that differs only in punctuation or spacing. Never matched automatically."},
}

CATEGORIES = ("MISSING_ITEM", "DUPLICATE_ITEM", "QUANTITY_MISMATCH", "FINANCIAL_DIFFERENCE", "OUTSTANDING_DIFFERENCE", "RETURN_EXCEPTION", "CALCULATION_CHECK", "DATA_QUALITY")
CATEGORY_LABELS = {"MISSING_ITEM": "Missing item", "DUPLICATE_ITEM": "Duplicate item", "QUANTITY_MISMATCH": "Quantity mismatch", "FINANCIAL_DIFFERENCE": "Financial difference",
                   "OUTSTANDING_DIFFERENCE": "Outstanding difference", "RETURN_EXCEPTION": "Returns / exceptions", "CALCULATION_CHECK": "Calculation check",
                   "DATA_QUALITY": "Missing or ambiguous data"}
STATUSES = ("MATCH", "MISMATCH", "MISSING", "AMBIGUOUS", "NOT_COMPARABLE", "REQUIRES_REVIEW")
EXPLANATION_TYPES = ("OBSERVED_DIFFERENCE", "RECORDED_REASON", "POSSIBLE_EXPLANATION", "UNKNOWN_REASON")
