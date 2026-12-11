# Excel trade reconciliation - local test report

> LOCAL, NON-AUTHORITATIVE test result produced by the deterministic engine `globiq.excel_reconciliation` (xl-recon/0.1.0). No LLM was used. Not an approval, a settlement or a Backend record.

Content digest: `cfb0ba063fc2e59be6f6f8f40725c58c23a1167153c30680660dbecd990047bd`  
Direction: Every signed difference is Document B minus Document A (B - A). A positive difference means B records more than A.

## Documents

| | Document A | Document B |
|---|---|---|
| File name (label only) | SYN-A_po_outstanding_details.xlsx | SYN-B_pending_received.xlsx |
| SHA-256 | `273803942b2c550a053ada4672f6023581868829aab0112d242325bdf40d3eec` | `6434ab851804912036b996b3b23e56398cbe475641c0f6ed62a6ffca37508257` |
| Worksheet / header row | PO Outstanding / row 1 | SYN-PO-2526-0001 / row 2 |
| Company (represented) | Synthetic Buyer Co. (test label) (USER_PROVIDED_LABEL_UNVERIFIED) | SYNTHETIC SUPPLIER TRADING CO (TEST DATA) (USER_CONFIRMED_FROM_SOURCE) |
| Company role | BUYER | SUPPLIER |
| Issuer | unresolved (UNRESOLVED) | unresolved (UNRESOLVED) |
| Document type (proposal) | PO_OUTSTANDING_SCHEDULE (PROPOSED) | PO_RECEIPT_STATUS (PROPOSED) |
| Currency | XTS (DECLARED_BY_USER) | XTS (DECLARED_BY_USER) |
| Unit of measure | unresolved (UNRESOLVED) | unresolved (UNRESOLVED) |
| Data rows | 313 | 310 |

## Discrepancy summary

| Measure | Count |
|---|---|
| Total findings (all need review) | 105 |
| Quantity discrepancies | 49 |
| Monetary discrepancies | 17 |
| Missing or duplicate items | 23 |
| Returns or exceptions requiring review | 10 |
| Unresolved cases | 8 |

Items: rows a 313, rows b 310, distinct items a 312, distinct items b 309, in both 300, only in a 12, only in b 9, duplicate codes a 1, duplicate codes b 1, rows without identifier a 0, rows without identifier b 1, fully matched items 253

Comparisons: 1490 (AMBIGUOUS 1, MATCH 1420, MISMATCH 66, NOT_COMPARABLE 3). Matching values are kept for audit and are not findings.

## Financial totals

Currency XTS (DECLARED_BY_USER_FOR_BOTH_WORKBOOKS). Observed differences in RECORDED amounts (B - A). Positive and negative differences are shown separately and never netted. Not a settlement or approved amount.

| Field | Positive differences | Negative differences |
|---|---|---|
| PO amount | +3384.6 (6 items) | -1282 (6 items) |
| Received amount | not compared: mapped in B only | - |
| Outstanding amount | not compared: mapped in B only | - |

## Findings

### XF-0001 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN 10010305` - TUNDRA 50ML - EDP.
- B: SYN 10010305 (raw `SYN 10010305`) at SYN-PO-2526-0001!A285
- **OBSERVED_DIFFERENCE**: Item code SYN 10010305 is on row 285 of B (SYN-PO-2526-0001) and not on any data row of A.
- **POSSIBLE_EXPLANATION**: A has the unmatched code 'SYN-10010305' at PO Outstanding!D308, which differs from SYN 10010305 only in punctuation or spacing. They may be the same item; they are not matched automatically.

### XF-0002 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10010300` - ORCHID-50ML.
- A: SYN-10010300 (raw `SYN-10010300`) at PO Outstanding!D303
- **OBSERVED_DIFFERENCE**: Item code SYN-10010300 is on row 303 of A (PO Outstanding) and not on any data row of B.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from B.

### XF-0003 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10010301` - PRISM-50ML.
- A: SYN-10010301 (raw `SYN-10010301`) at PO Outstanding!D304
- **OBSERVED_DIFFERENCE**: Item code SYN-10010301 is on row 304 of A (PO Outstanding) and not on any data row of B.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from B.

### XF-0004 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10010302` - QUARTZ-50ML.
- A: SYN-10010302 (raw `SYN-10010302`) at PO Outstanding!D305
- **OBSERVED_DIFFERENCE**: Item code SYN-10010302 is on row 305 of A (PO Outstanding) and not on any data row of B.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from B.

### XF-0005 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10010303` - RIVIERA-50ML.
- A: SYN-10010303 (raw `SYN-10010303`) at PO Outstanding!D306
- **OBSERVED_DIFFERENCE**: Item code SYN-10010303 is on row 306 of A (PO Outstanding) and not on any data row of B.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from B.

### XF-0006 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10010304` - SAFFRON-50ML.
- A: SYN-10010304 (raw `SYN-10010304`) at PO Outstanding!D307
- **OBSERVED_DIFFERENCE**: Item code SYN-10010304 is on row 307 of A (PO Outstanding) and not on any data row of B.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from B.

### XF-0007 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10010305` - TUNDRA-50ML.
- A: SYN-10010305 (raw `SYN-10010305`) at PO Outstanding!D308
- **OBSERVED_DIFFERENCE**: Item code SYN-10010305 is on row 308 of A (PO Outstanding) and not on any data row of B.
- **POSSIBLE_EXPLANATION**: B has the unmatched code 'SYN 10010305' at SYN-PO-2526-0001!A285, which differs from SYN-10010305 only in punctuation or spacing. They may be the same item; they are not matched automatically.

### XF-0008 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10010306` - UMBRA-50ML.
- A: SYN-10010306 (raw `SYN-10010306`) at PO Outstanding!D309
- **OBSERVED_DIFFERENCE**: Item code SYN-10010306 is on row 309 of A (PO Outstanding) and not on any data row of B.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from B.

### XF-0009 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10010307` - VELVET-50ML.
- A: SYN-10010307 (raw `SYN-10010307`) at PO Outstanding!D310
- **OBSERVED_DIFFERENCE**: Item code SYN-10010307 is on row 310 of A (PO Outstanding) and not on any data row of B.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from B.

### XF-0010 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10010308` - WILLOW-50ML.
- A: SYN-10010308 (raw `SYN-10010308`) at PO Outstanding!D311
- **OBSERVED_DIFFERENCE**: Item code SYN-10010308 is on row 311 of A (PO Outstanding) and not on any data row of B.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from B.

### XF-0011 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10010309` - XENIA-50ML.
- A: SYN-10010309 (raw `SYN-10010309`) at PO Outstanding!D312
- **OBSERVED_DIFFERENCE**: Item code SYN-10010309 is on row 312 of A (PO Outstanding) and not on any data row of B.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from B.

### XF-0012 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10010310` - YARROW-50ML.
- A: SYN-10010310 (raw `SYN-10010310`) at PO Outstanding!D313
- **OBSERVED_DIFFERENCE**: Item code SYN-10010310 is on row 313 of A (PO Outstanding) and not on any data row of B.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from B.

### XF-0013 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10010311` - ZEPHYR-50ML.
- A: SYN-10010311 (raw `SYN-10010311`) at PO Outstanding!D314
- **OBSERVED_DIFFERENCE**: Item code SYN-10010311 is on row 314 of A (PO Outstanding) and not on any data row of B.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from B.

### XF-0014 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10020000` - AURORA 30ML - EDP.
- B: SYN-10020000 (raw `SYN-10020000`) at SYN-PO-2526-0001!A277
- **OBSERVED_DIFFERENCE**: Item code SYN-10020000 is on row 277 of B (SYN-PO-2526-0001) and not on any data row of A.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from A.

### XF-0015 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10020001` - DUNE 50ML - EDT.
- B: SYN-10020001 (raw `SYN-10020001`) at SYN-PO-2526-0001!A205
- **OBSERVED_DIFFERENCE**: Item code SYN-10020001 is on row 205 of B (SYN-PO-2526-0001) and not on any data row of A.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from A.

### XF-0016 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10020002` - GROVE 75ML - BODY MIST.
- B: SYN-10020002 (raw `SYN-10020002`) at SYN-PO-2526-0001!A16
- **OBSERVED_DIFFERENCE**: Item code SYN-10020002 is on row 16 of B (SYN-PO-2526-0001) and not on any data row of A.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from A.

### XF-0017 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10020003` - JUNIPER 100ML - GIFT SET.
- B: SYN-10020003 (raw `SYN-10020003`) at SYN-PO-2526-0001!A100
- **OBSERVED_DIFFERENCE**: Item code SYN-10020003 is on row 100 of B (SYN-PO-2526-0001) and not on any data row of A.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from A.

### XF-0018 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10020004` - MERIDIAN 150ML - HAIR MIST.
- B: SYN-10020004 (raw `SYN-10020004`) at SYN-PO-2526-0001!A26
- **OBSERVED_DIFFERENCE**: Item code SYN-10020004 is on row 26 of B (SYN-PO-2526-0001) and not on any data row of A.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from A.

### XF-0019 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10020005` - PRISM 30ML - EDP.
- B: SYN-10020005 (raw `SYN-10020005`) at SYN-PO-2526-0001!A193
- **OBSERVED_DIFFERENCE**: Item code SYN-10020005 is on row 193 of B (SYN-PO-2526-0001) and not on any data row of A.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from A.

### XF-0020 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10020006` - SAFFRON 50ML - EDT.
- B: SYN-10020006 (raw `SYN-10020006`) at SYN-PO-2526-0001!A310
- **OBSERVED_DIFFERENCE**: Item code SYN-10020006 is on row 310 of B (SYN-PO-2526-0001) and not on any data row of A.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from A.

### XF-0021 - Missing item - MISSING

Rule `XR-ITEM-MISSING`. Item `SYN-10020007` - VELVET 75ML - BODY MIST.
- B: SYN-10020007 (raw `SYN-10020007`) at SYN-PO-2526-0001!A178
- **OBSERVED_DIFFERENCE**: Item code SYN-10020007 is on row 178 of B (SYN-PO-2526-0001) and not on any data row of A.
- **UNKNOWN_REASON**: Neither workbook records why the item is absent from A.

### XF-0022 - Duplicate item - AMBIGUOUS

Rule `XR-ITEM-DUPLICATE`. Item `SYN-10010130` - AURORA-30ML.
- A: SYN-10010130 (raw `SYN-10010130`) at PO Outstanding!D132 PO Outstanding!D172
- **OBSERVED_DIFFERENCE**: Item code SYN-10010130 appears on 2 rows of A (rows 132, 172). The item is not compared, because the right row cannot be chosen automatically; B has it on row 123.
- **UNKNOWN_REASON**: The workbook does not record why the item appears more than once.

### XF-0023 - Duplicate item - AMBIGUOUS

Rule `XR-ITEM-DUPLICATE`. Item `SYN-10010140` - KESTREL 30ML - EDP.
- B: SYN-10010140 (raw `SYN-10010140`) at SYN-PO-2526-0001!A95 SYN-PO-2526-0001!A194
- **OBSERVED_DIFFERENCE**: Item code SYN-10010140 appears on 2 rows of B (rows 95, 194). The item is not compared, because the right row cannot be chosen automatically; A has it on row 142.
- **UNKNOWN_REASON**: The workbook does not record why the item appears more than once.

### XF-0024 - Quantity mismatch - MISMATCH

Rule `XR-QTY-PO`. Item `SYN-10010010` - KESTREL-30ML / KESTREL 30ML - EDP.
- A: 48 (raw `48`) at PO Outstanding!E12
- B: 60 (raw `60`) at SYN-PO-2526-0001!F3
- Difference: B - A = 60 - 48 = +12
- **OBSERVED_DIFFERENCE**: PO quantity differs: A records 48 (unit unresolved) (PO Outstanding!E12); B records 60 (unit unresolved) (SYN-PO-2526-0001!F3). B - A = +12 (unit unresolved).
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0025 - Quantity mismatch - MISMATCH

Rule `XR-QTY-PO`. Item `SYN-10010020` - UMBRA-30ML / UMBRA 30ML - EDP.
- A: 48 (raw `48`) at PO Outstanding!E22
- B: 24 (raw `24`) at SYN-PO-2526-0001!F141
- Difference: B - A = 24 - 48 = -24
- **OBSERVED_DIFFERENCE**: PO quantity differs: A records 48 (unit unresolved) (PO Outstanding!E22); B records 24 (unit unresolved) (SYN-PO-2526-0001!F141). B - A = -24 (unit unresolved).
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0026 - Quantity mismatch - MISMATCH

Rule `XR-QTY-PO`. Item `SYN-10010030` - EMBER-50ML / EMBER 50ML - EDP.
- A: 72 (raw `72`) at PO Outstanding!E32
- B: 96 (raw `96`) at SYN-PO-2526-0001!F111
- Difference: B - A = 96 - 72 = +24
- **OBSERVED_DIFFERENCE**: PO quantity differs: A records 72 (unit unresolved) (PO Outstanding!E32); B records 96 (unit unresolved) (SYN-PO-2526-0001!F111). B - A = +24 (unit unresolved).
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0027 - Quantity mismatch - MISMATCH

Rule `XR-QTY-PO`. Item `SYN-10010040` - ORCHID-50ML / ORCHID 50ML - EDP.
- A: 96 (raw `96`) at PO Outstanding!E42
- B: 84 (raw `84`) at SYN-PO-2526-0001!F248
- Difference: B - A = 84 - 96 = -12
- **OBSERVED_DIFFERENCE**: PO quantity differs: A records 96 (unit unresolved) (PO Outstanding!E42); B records 84 (unit unresolved) (SYN-PO-2526-0001!F248). B - A = -12 (unit unresolved).
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0028 - Quantity mismatch - MISMATCH

Rule `XR-QTY-PO`. Item `SYN-10010050` - YARROW-50ML / YARROW 50ML - EDP.
- A: 60 (raw `60`) at PO Outstanding!E52
- B: 108 (raw `108`) at SYN-PO-2526-0001!F59
- Difference: B - A = 108 - 60 = +48
- **OBSERVED_DIFFERENCE**: PO quantity differs: A records 60 (unit unresolved) (PO Outstanding!E52); B records 108 (unit unresolved) (SYN-PO-2526-0001!F59). B - A = +48 (unit unresolved).
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0029 - Quantity mismatch - MISMATCH

Rule `XR-QTY-PO`. Item `SYN-10010060` - IRIS-75ML / IRIS 75ML - EDP.
- A: 48 (raw `48`) at PO Outstanding!E62
- B: 12 (raw `12`) at SYN-PO-2526-0001!F250
- Difference: B - A = 12 - 48 = -36
- **OBSERVED_DIFFERENCE**: PO quantity differs: A records 48 (unit unresolved) (PO Outstanding!E62); B records 12 (unit unresolved) (SYN-PO-2526-0001!F250). B - A = -36 (unit unresolved).
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0030 - Quantity mismatch - MISMATCH

Rule `XR-QTY-RECEIVED`. Item `SYN-10010070` - SAFFRON-75ML / SAFFRON 75ML - EDP.
- A: 180 (raw `180`) at PO Outstanding!H72 PO Outstanding!J72
- B: 132 (raw `132`) at SYN-PO-2526-0001!H220
- Difference: B - A = 132 - 180 = -48
- **OBSERVED_DIFFERENCE**: Received quantity differs: A records 180 (unit unresolved) (PO Outstanding!H72, PO Outstanding!J72); B records 132 (unit unresolved) (SYN-PO-2526-0001!H220). B - A = -48 (unit unresolved).
- **RECORDED_REASON**: A records a return of 48 on '05/03/2026 return' (date order ambiguous: 2026-03-05 or 2026-05-03) with the reason 'wrong barcode' (PO Outstanding!U72). The reason is quoted from the source; it is not verified and it is not shown to have caused this difference.
- **POSSIBLE_EXPLANATION**: The absolute difference (48) equals the return of 48 recorded in A (PO Outstanding!N72, PO Outstanding!U72). This is consistent with the return being counted in one workbook's figure and not the other's; it is not proven.
- Assumption: Empty receipt-event cells are read as 'no receipt recorded on that date' (they contribute nothing to the sum).
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0031 - Quantity mismatch - MISMATCH

Rule `XR-QTY-RECEIVED`. Item `SYN-10010071` - TUNDRA-75ML / TUNDRA 75ML - EDT.
- A: 180 (raw `180`) at PO Outstanding!H73 PO Outstanding!J73
- B: 122 (raw `122`) at SYN-PO-2526-0001!H171
- Difference: B - A = 122 - 180 = -58
- **OBSERVED_DIFFERENCE**: Received quantity differs: A records 180 (unit unresolved) (PO Outstanding!H73, PO Outstanding!J73); B records 122 (unit unresolved) (SYN-PO-2526-0001!H171). B - A = -58 (unit unresolved).
- **RECORDED_REASON**: A records a return of 58 on '05/03/2026 return' (date order ambiguous: 2026-03-05 or 2026-05-03) with the reason 'different package' (PO Outstanding!U73). The reason is quoted from the source; it is not verified and it is not shown to have caused this difference.
- **POSSIBLE_EXPLANATION**: The absolute difference (58) equals the return of 58 recorded in A (PO Outstanding!N73, PO Outstanding!U73). This is consistent with the return being counted in one workbook's figure and not the other's; it is not proven.
- Assumption: Empty receipt-event cells are read as 'no receipt recorded on that date' (they contribute nothing to the sum).
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0032 - Quantity mismatch - MISMATCH

Rule `XR-QTY-RECEIVED`. Item `SYN-10010072` - UMBRA-75ML / UMBRA 75ML - BODY MIST.
- A: 180 (raw `180`) at PO Outstanding!H74 PO Outstanding!J74
- B: 156 (raw `156`) at SYN-PO-2526-0001!H46
- Difference: B - A = 156 - 180 = -24
- **OBSERVED_DIFFERENCE**: Received quantity differs: A records 180 (unit unresolved) (PO Outstanding!H74, PO Outstanding!J74); B records 156 (unit unresolved) (SYN-PO-2526-0001!H46). B - A = -24 (unit unresolved).
- **RECORDED_REASON**: A records a return of 24 on 2026-04-14 with the reason 'wrong barcode' (PO Outstanding!V74). The reason is quoted from the source; it is not verified and it is not shown to have caused this difference.
- **POSSIBLE_EXPLANATION**: The absolute difference (24) equals the return of 24 recorded in A (PO Outstanding!O74, PO Outstanding!V74). This is consistent with the return being counted in one workbook's figure and not the other's; it is not proven.
- Assumption: Empty receipt-event cells are read as 'no receipt recorded on that date' (they contribute nothing to the sum).
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0033 - Quantity mismatch - MISMATCH

Rule `XR-QTY-RECEIVED`. Item `SYN-10010073` - VELVET-75ML / VELVET 75ML - GIFT SET.
- A: 180 (raw `180`) at PO Outstanding!H75 PO Outstanding!J75
- B: 168 (raw `168`) at SYN-PO-2526-0001!H149
- Difference: B - A = 168 - 180 = -12
- **OBSERVED_DIFFERENCE**: Received quantity differs: A records 180 (unit unresolved) (PO Outstanding!H75, PO Outstanding!J75); B records 168 (unit unresolved) (SYN-PO-2526-0001!H149). B - A = -12 (unit unresolved).
- **RECORDED_REASON**: A records a return of 12 on 2026-04-14 with the reason 'damaged in transit' (PO Outstanding!V75). The reason is quoted from the source; it is not verified and it is not shown to have caused this difference.
- **POSSIBLE_EXPLANATION**: The absolute difference (12) equals the return of 12 recorded in A (PO Outstanding!O75, PO Outstanding!V75). This is consistent with the return being counted in one workbook's figure and not the other's; it is not proven.
- Assumption: Empty receipt-event cells are read as 'no receipt recorded on that date' (they contribute nothing to the sum).
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0034 - Quantity mismatch - MISMATCH

Rule `XR-QTY-RECEIVED`. Item `SYN-10010090` - MERIDIAN-100ML / MERIDIAN 100ML - EDP.
- A: 180 (raw `180`) at PO Outstanding!H92 PO Outstanding!J92
- B: 186 (raw `186`) at SYN-PO-2526-0001!H268
- Difference: B - A = 186 - 180 = +6
- **OBSERVED_DIFFERENCE**: Received quantity differs: A records 180 (unit unresolved) (PO Outstanding!H92, PO Outstanding!J92); B records 186 (unit unresolved) (SYN-PO-2526-0001!H268). B - A = +6 (unit unresolved).
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.
- Assumption: Empty receipt-event cells are read as 'no receipt recorded on that date' (they contribute nothing to the sum).
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0035 - Quantity mismatch - MISMATCH

Rule `XR-QTY-RECEIVED`. Item `SYN-10010091` - NOVA-100ML / NOVA 100ML - EDT.
- A: 180 (raw `180`) at PO Outstanding!H93 PO Outstanding!J93
- B: 170 (raw `170`) at SYN-PO-2526-0001!H126
- Difference: B - A = 170 - 180 = -10
- **OBSERVED_DIFFERENCE**: Received quantity differs: A records 180 (unit unresolved) (PO Outstanding!H93, PO Outstanding!J93); B records 170 (unit unresolved) (SYN-PO-2526-0001!H126). B - A = -10 (unit unresolved).
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.
- Assumption: Empty receipt-event cells are read as 'no receipt recorded on that date' (they contribute nothing to the sum).
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0036 - Quantity mismatch - MISMATCH

Rule `XR-QTY-RECEIVED`. Item `SYN-10010092` - ORCHID-100ML / ORCHID 100ML - BODY MIST.
- A: 180 (raw `180`) at PO Outstanding!H94 PO Outstanding!J94
- B: 183 (raw `183`) at SYN-PO-2526-0001!H213
- Difference: B - A = 183 - 180 = +3
- **OBSERVED_DIFFERENCE**: Received quantity differs: A records 180 (unit unresolved) (PO Outstanding!H94, PO Outstanding!J94); B records 183 (unit unresolved) (SYN-PO-2526-0001!H213). B - A = +3 (unit unresolved).
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.
- Assumption: Empty receipt-event cells are read as 'no receipt recorded on that date' (they contribute nothing to the sum).
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0037 - Financial difference - MISMATCH

Rule `XR-AMT-PO`. Item `SYN-10010010` - KESTREL-30ML / KESTREL 30ML - EDP.
- A: 2908.8 (raw `2908.8`) at PO Outstanding!G12
- B: 3636 (raw `3636`) at SYN-PO-2526-0001!G3
- Difference: B - A = 3636 - 2908.8 = +727.2
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: PO amount differs: A records 2908.8 XTS (PO Outstanding!G12); B records 3636 XTS (SYN-PO-2526-0001!G3). B - A = +727.2 XTS.
- **POSSIBLE_EXPLANATION**: The PO amount difference (+727.2) equals the unit cost 60.6 x the PO quantity difference +12. It is consistent with the quantity difference; it is not proven.

### XF-0038 - Financial difference - MISMATCH

Rule `XR-AMT-PO`. Item `SYN-10010015` - PRISM-30ML / PRISM 30ML - EDP.
- A: 324 (raw `324`) at PO Outstanding!G17
- B: 333 (raw `333`) at SYN-PO-2526-0001!G179
- Difference: B - A = 333 - 324 = +9
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: PO amount differs: A records 324 XTS (PO Outstanding!G17); B records 333 XTS (SYN-PO-2526-0001!G179). B - A = +9 XTS.
- **POSSIBLE_EXPLANATION**: The PO amount difference (+9) equals the PO quantity 36 x the unit-cost difference +0.25. It is consistent with the unit-cost difference; it is not proven.

### XF-0039 - Financial difference - MISMATCH

Rule `XR-PRICE-UNIT-COST`. Item `SYN-10010015` - PRISM-30ML / PRISM 30ML - EDP.
- A: 9 (raw `9`) at PO Outstanding!F17
- B: 9.25 (raw `9.25`) at SYN-PO-2526-0001!E179
- Difference: B - A = 9.25 - 9 = +0.25
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: Unit cost differs: A records 9 XTS (PO Outstanding!F17); B records 9.25 XTS (SYN-PO-2526-0001!E179). B - A = +0.25 XTS.
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.

### XF-0040 - Financial difference - MISMATCH

Rule `XR-AMT-PO`. Item `SYN-10010020` - UMBRA-30ML / UMBRA 30ML - EDP.
- A: 1056 (raw `1056`) at PO Outstanding!G22
- B: 528 (raw `528`) at SYN-PO-2526-0001!G141
- Difference: B - A = 528 - 1056 = -528
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: PO amount differs: A records 1056 XTS (PO Outstanding!G22); B records 528 XTS (SYN-PO-2526-0001!G141). B - A = -528 XTS.
- **POSSIBLE_EXPLANATION**: The PO amount difference (-528) equals the unit cost 22 x the PO quantity difference -24. It is consistent with the quantity difference; it is not proven.

### XF-0041 - Financial difference - MISMATCH

Rule `XR-AMT-PO`. Item `SYN-10010025` - ZEPHYR-30ML / ZEPHYR 30ML - EDP.
- A: 3600 (raw `3600`) at PO Outstanding!G27
- B: 3240 (raw `3240`) at SYN-PO-2526-0001!G47
- Difference: B - A = 3240 - 3600 = -360
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: PO amount differs: A records 3600 XTS (PO Outstanding!G27); B records 3240 XTS (SYN-PO-2526-0001!G47). B - A = -360 XTS.
- **POSSIBLE_EXPLANATION**: The PO amount difference (-360) equals the PO quantity 240 x the unit-cost difference -1.5. It is consistent with the unit-cost difference; it is not proven.

### XF-0042 - Financial difference - MISMATCH

Rule `XR-PRICE-UNIT-COST`. Item `SYN-10010025` - ZEPHYR-30ML / ZEPHYR 30ML - EDP.
- A: 15 (raw `15`) at PO Outstanding!F27
- B: 13.5 (raw `13.5`) at SYN-PO-2526-0001!E47
- Difference: B - A = 13.5 - 15 = -1.5
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: Unit cost differs: A records 15 XTS (PO Outstanding!F27); B records 13.5 XTS (SYN-PO-2526-0001!E47). B - A = -1.5 XTS.
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.

### XF-0043 - Financial difference - MISMATCH

Rule `XR-AMT-PO`. Item `SYN-10010030` - EMBER-50ML / EMBER 50ML - EDP.
- A: 4363.2 (raw `4363.2`) at PO Outstanding!G32
- B: 5817.6 (raw `5817.6`) at SYN-PO-2526-0001!G111
- Difference: B - A = 5817.6 - 4363.2 = +1454.4
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: PO amount differs: A records 4363.2 XTS (PO Outstanding!G32); B records 5817.6 XTS (SYN-PO-2526-0001!G111). B - A = +1454.4 XTS.
- **POSSIBLE_EXPLANATION**: The PO amount difference (+1454.4) equals the unit cost 60.6 x the PO quantity difference +24. It is consistent with the quantity difference; it is not proven.

### XF-0044 - Financial difference - MISMATCH

Rule `XR-AMT-PO`. Item `SYN-10010035` - JUNIPER-50ML / JUNIPER 50ML - EDP.
- A: 10800 (raw `10800`) at PO Outstanding!G37
- B: 11280 (raw `11280`) at SYN-PO-2526-0001!G127
- Difference: B - A = 11280 - 10800 = +480
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: PO amount differs: A records 10800 XTS (PO Outstanding!G37); B records 11280 XTS (SYN-PO-2526-0001!G127). B - A = +480 XTS.
- **POSSIBLE_EXPLANATION**: The PO amount difference (+480) equals the PO quantity 240 x the unit-cost difference +2. It is consistent with the unit-cost difference; it is not proven.

### XF-0045 - Financial difference - MISMATCH

Rule `XR-PRICE-UNIT-COST`. Item `SYN-10010035` - JUNIPER-50ML / JUNIPER 50ML - EDP.
- A: 45 (raw `45`) at PO Outstanding!F37
- B: 47 (raw `47`) at SYN-PO-2526-0001!E127
- Difference: B - A = 47 - 45 = +2
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: Unit cost differs: A records 45 XTS (PO Outstanding!F37); B records 47 XTS (SYN-PO-2526-0001!E127). B - A = +2 XTS.
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.

### XF-0046 - Financial difference - MISMATCH

Rule `XR-AMT-PO`. Item `SYN-10010040` - ORCHID-50ML / ORCHID 50ML - EDP.
- A: 432 (raw `432`) at PO Outstanding!G42
- B: 378 (raw `378`) at SYN-PO-2526-0001!G248
- Difference: B - A = 378 - 432 = -54
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: PO amount differs: A records 432 XTS (PO Outstanding!G42); B records 378 XTS (SYN-PO-2526-0001!G248). B - A = -54 XTS.
- **POSSIBLE_EXPLANATION**: The PO amount difference (-54) equals the unit cost 4.5 x the PO quantity difference -12. It is consistent with the quantity difference; it is not proven.

### XF-0047 - Financial difference - MISMATCH

Rule `XR-AMT-PO`. Item `SYN-10010045` - TUNDRA-50ML / TUNDRA 50ML - EDP.
- A: 216 (raw `216`) at PO Outstanding!G47
- B: 210 (raw `210`) at SYN-PO-2526-0001!G92
- Difference: B - A = 210 - 216 = -6
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: PO amount differs: A records 216 XTS (PO Outstanding!G47); B records 210 XTS (SYN-PO-2526-0001!G92). B - A = -6 XTS.
- **POSSIBLE_EXPLANATION**: The PO amount difference (-6) equals the PO quantity 48 x the unit-cost difference -0.125. It is consistent with the unit-cost difference; it is not proven.

### XF-0048 - Financial difference - MISMATCH

Rule `XR-PRICE-UNIT-COST`. Item `SYN-10010045` - TUNDRA-50ML / TUNDRA 50ML - EDP.
- A: 4.5 (raw `4.5`) at PO Outstanding!F47
- B: 4.375 (raw `4.375`) at SYN-PO-2526-0001!E92
- Difference: B - A = 4.375 - 4.5 = -0.125
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: Unit cost differs: A records 4.5 XTS (PO Outstanding!F47); B records 4.375 XTS (SYN-PO-2526-0001!E92). B - A = -0.125 XTS.
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.

### XF-0049 - Financial difference - MISMATCH

Rule `XR-AMT-PO`. Item `SYN-10010050` - YARROW-50ML / YARROW 50ML - EDP.
- A: 742.5 (raw `742.5`) at PO Outstanding!G52
- B: 1336.5 (raw `1336.5`) at SYN-PO-2526-0001!G59
- Difference: B - A = 1336.5 - 742.5 = +594
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: PO amount differs: A records 742.5 XTS (PO Outstanding!G52); B records 1336.5 XTS (SYN-PO-2526-0001!G59). B - A = +594 XTS.
- **POSSIBLE_EXPLANATION**: The PO amount difference (+594) equals the unit cost 12.375 x the PO quantity difference +48. It is consistent with the quantity difference; it is not proven.

### XF-0050 - Financial difference - MISMATCH

Rule `XR-AMT-PO`. Item `SYN-10010055` - DUNE-75ML / DUNE 75ML - EDP.
- A: 1454.4 (raw `1454.4`) at PO Outstanding!G57
- B: 1574.4 (raw `1574.4`) at SYN-PO-2526-0001!G39
- Difference: B - A = 1574.4 - 1454.4 = +120
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: PO amount differs: A records 1454.4 XTS (PO Outstanding!G57); B records 1574.4 XTS (SYN-PO-2526-0001!G39). B - A = +120 XTS.
- **POSSIBLE_EXPLANATION**: The PO amount difference (+120) equals the PO quantity 24 x the unit-cost difference +5. It is consistent with the unit-cost difference; it is not proven.

### XF-0051 - Financial difference - MISMATCH

Rule `XR-PRICE-UNIT-COST`. Item `SYN-10010055` - DUNE-75ML / DUNE 75ML - EDP.
- A: 60.6 (raw `60.6`) at PO Outstanding!F57
- B: 65.6 (raw `65.6`) at SYN-PO-2526-0001!E39
- Difference: B - A = 65.6 - 60.6 = +5
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: Unit cost differs: A records 60.6 XTS (PO Outstanding!F57); B records 65.6 XTS (SYN-PO-2526-0001!E39). B - A = +5 XTS.
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.

### XF-0052 - Financial difference - MISMATCH

Rule `XR-AMT-PO`. Item `SYN-10010060` - IRIS-75ML / IRIS 75ML - EDP.
- A: 432 (raw `432`) at PO Outstanding!G62
- B: 108 (raw `108`) at SYN-PO-2526-0001!G250
- Difference: B - A = 108 - 432 = -324
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: PO amount differs: A records 432 XTS (PO Outstanding!G62); B records 108 XTS (SYN-PO-2526-0001!G250). B - A = -324 XTS.
- **POSSIBLE_EXPLANATION**: The PO amount difference (-324) equals the unit cost 9 x the PO quantity difference -36. It is consistent with the quantity difference; it is not proven.

### XF-0053 - Financial difference - MISMATCH

Rule `XR-AMT-PO`. Item `SYN-10010150` - UMBRA-30ML / UMBRA 30ML - EDP.
- A: 2584 (raw `2584`) at PO Outstanding!G152
- B: 2574 (raw `2574`) at SYN-PO-2526-0001!G101
- Difference: B - A = 2574 - 2584 = -10
- Financial conclusion: OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT
- **OBSERVED_DIFFERENCE**: PO amount differs: A records 2584 XTS (PO Outstanding!G152); B records 2574 XTS (SYN-PO-2526-0001!G101). B - A = -10 XTS.
- **POSSIBLE_EXPLANATION**: PO Outstanding!G152 is a stored formula result that does not agree with its own formula (see the calculation check); the stored figure may be out of date.

### XF-0054 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010010` - KESTREL-30ML / KESTREL 30ML - EDP.
- A: 12 (raw `12`) at PO Outstanding!Q12
- B: 24 (raw `24`) at SYN-PO-2526-0001!J3
- Difference: B - A = 24 - 12 = +12
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 12 (unit unresolved) (PO Outstanding!Q12); B records 24 (unit unresolved) (SYN-PO-2526-0001!J3). B - A = +12 (unit unresolved).
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0055 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010020` - UMBRA-30ML / UMBRA 30ML - EDP.
- A: 48 (raw `48`) at PO Outstanding!Q22
- B: 24 (raw `24`) at SYN-PO-2526-0001!J141
- Difference: B - A = 24 - 48 = -24
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 48 (unit unresolved) (PO Outstanding!Q22); B records 24 (unit unresolved) (SYN-PO-2526-0001!J141). B - A = -24 (unit unresolved).
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0056 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010030` - EMBER-50ML / EMBER 50ML - EDP.
- A: 18 (raw `18`) at PO Outstanding!Q32
- B: 42 (raw `42`) at SYN-PO-2526-0001!J111
- Difference: B - A = 42 - 18 = +24
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 18 (unit unresolved) (PO Outstanding!Q32); B records 42 (unit unresolved) (SYN-PO-2526-0001!J111). B - A = +24 (unit unresolved).
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0057 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010040` - ORCHID-50ML / ORCHID 50ML - EDP.
- A: 96 (raw `96`) at PO Outstanding!Q42
- B: 84 (raw `84`) at SYN-PO-2526-0001!J248
- Difference: B - A = 84 - 96 = -12
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 96 (unit unresolved) (PO Outstanding!Q42); B records 84 (unit unresolved) (SYN-PO-2526-0001!J248). B - A = -12 (unit unresolved).
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0058 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010050` - YARROW-50ML / YARROW 50ML - EDP.
- A: 60 (raw `60`) at PO Outstanding!Q52
- B: 108 (raw `108`) at SYN-PO-2526-0001!J59
- Difference: B - A = 108 - 60 = +48
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 60 (unit unresolved) (PO Outstanding!Q52); B records 108 (unit unresolved) (SYN-PO-2526-0001!J59). B - A = +48 (unit unresolved).
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0059 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010060` - IRIS-75ML / IRIS 75ML - EDP.
- A: 48 (raw `48`) at PO Outstanding!Q62
- B: 12 (raw `12`) at SYN-PO-2526-0001!J250
- Difference: B - A = 12 - 48 = -36
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 48 (unit unresolved) (PO Outstanding!Q62); B records 12 (unit unresolved) (SYN-PO-2526-0001!J250). B - A = -36 (unit unresolved).
- **UNKNOWN_REASON**: Neither workbook records a reason for this difference and no deterministic explanation was found.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0060 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010070` - SAFFRON-75ML / SAFFRON 75ML - EDP.
- A: 12 (raw `12`) at PO Outstanding!Q72
- B: 108 (raw `108`) at SYN-PO-2526-0001!J220
- Difference: B - A = 108 - 12 = +96
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 12 (unit unresolved) (PO Outstanding!Q72); B records 108 (unit unresolved) (SYN-PO-2526-0001!J220). B - A = +96 (unit unresolved).
- **RECORDED_REASON**: A records a return of 48 on '05/03/2026 return' (date order ambiguous: 2026-03-05 or 2026-05-03) with the reason 'wrong barcode' (PO Outstanding!U72). The reason is quoted from the source; it is not verified and it is not shown to have caused this difference.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0061 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010071` - TUNDRA-75ML / TUNDRA 75ML - EDT.
- A: 2 (raw `2`) at PO Outstanding!Q73
- B: 118 (raw `118`) at SYN-PO-2526-0001!J171
- Difference: B - A = 118 - 2 = +116
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 2 (unit unresolved) (PO Outstanding!Q73); B records 118 (unit unresolved) (SYN-PO-2526-0001!J171). B - A = +116 (unit unresolved).
- **RECORDED_REASON**: A records a return of 58 on '05/03/2026 return' (date order ambiguous: 2026-03-05 or 2026-05-03) with the reason 'different package' (PO Outstanding!U73). The reason is quoted from the source; it is not verified and it is not shown to have caused this difference.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0062 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010072` - UMBRA-75ML / UMBRA 75ML - BODY MIST.
- A: 36 (raw `36`) at PO Outstanding!Q74
- B: 84 (raw `84`) at SYN-PO-2526-0001!J46
- Difference: B - A = 84 - 36 = +48
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 36 (unit unresolved) (PO Outstanding!Q74); B records 84 (unit unresolved) (SYN-PO-2526-0001!J46). B - A = +48 (unit unresolved).
- **RECORDED_REASON**: A records a return of 24 on 2026-04-14 with the reason 'wrong barcode' (PO Outstanding!V74). The reason is quoted from the source; it is not verified and it is not shown to have caused this difference.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0063 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010073` - VELVET-75ML / VELVET 75ML - GIFT SET.
- A: 48 (raw `48`) at PO Outstanding!Q75
- B: 72 (raw `72`) at SYN-PO-2526-0001!J149
- Difference: B - A = 72 - 48 = +24
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 48 (unit unresolved) (PO Outstanding!Q75); B records 72 (unit unresolved) (SYN-PO-2526-0001!J149). B - A = +24 (unit unresolved).
- **RECORDED_REASON**: A records a return of 12 on 2026-04-14 with the reason 'damaged in transit' (PO Outstanding!V75). The reason is quoted from the source; it is not verified and it is not shown to have caused this difference.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0064 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010074` - WILLOW-75ML / WILLOW 75ML - HAIR MIST.
- A: 30 (raw `30`) at PO Outstanding!Q76
- B: 60 (raw `60`) at SYN-PO-2526-0001!J73
- Difference: B - A = 60 - 30 = +30
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 30 (unit unresolved) (PO Outstanding!Q76); B records 60 (unit unresolved) (SYN-PO-2526-0001!J73). B - A = +30 (unit unresolved).
- **RECORDED_REASON**: A records a return of 36 on '05/03/2026 return' (date order ambiguous: 2026-03-05 or 2026-05-03) with the reason 'different package' (PO Outstanding!U76). The reason is quoted from the source; it is not verified and it is not shown to have caused this difference.
- **POSSIBLE_EXPLANATION**: The absolute difference (30) equals the return of 30 recorded in A (PO Outstanding!N76). This is consistent with the return being counted in one workbook's figure and not the other's; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0065 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010080` - CEDAR-100ML / CEDAR 100ML - EDP.
- A: 54 (raw `54`) at PO Outstanding!Q82
- B: 60 (raw `60`) at SYN-PO-2526-0001!J43
- Difference: B - A = 60 - 54 = +6
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 54 (unit unresolved) (PO Outstanding!Q82); B records 60 (unit unresolved) (SYN-PO-2526-0001!J43). B - A = +6 (unit unresolved).
- **RECORDED_REASON**: A records a return of 6 on '05/03/2026 return' (date order ambiguous: 2026-03-05 or 2026-05-03) with the reason 'wrong barcode' (PO Outstanding!U82). The reason is quoted from the source; it is not verified and it is not shown to have caused this difference.
- **POSSIBLE_EXPLANATION**: The absolute difference (6) equals the return of 6 recorded in A (PO Outstanding!N82, PO Outstanding!U82). This is consistent with the return being counted in one workbook's figure and not the other's; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0066 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010081` - DUNE-100ML / DUNE 100ML - EDT.
- A: 50 (raw `50`) at PO Outstanding!Q83
- B: 60 (raw `60`) at SYN-PO-2526-0001!J22
- Difference: B - A = 60 - 50 = +10
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 50 (unit unresolved) (PO Outstanding!Q83); B records 60 (unit unresolved) (SYN-PO-2526-0001!J22). B - A = +10 (unit unresolved).
- **RECORDED_REASON**: A records a return of 10 on 2026-04-14 with the reason 'different package' (PO Outstanding!V83). The reason is quoted from the source; it is not verified and it is not shown to have caused this difference.
- **POSSIBLE_EXPLANATION**: The absolute difference (10) equals the return of 10 recorded in A (PO Outstanding!O83, PO Outstanding!V83). This is consistent with the return being counted in one workbook's figure and not the other's; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0067 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010090` - MERIDIAN-100ML / MERIDIAN 100ML - EDP.
- A: 60 (raw `60`) at PO Outstanding!Q92
- B: 54 (raw `54`) at SYN-PO-2526-0001!J268
- Difference: B - A = 54 - 60 = -6
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 60 (unit unresolved) (PO Outstanding!Q92); B records 54 (unit unresolved) (SYN-PO-2526-0001!J268). B - A = -6 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The outstanding difference (-6) is the negative of the received difference (+6) while PO quantities agree. Consistent, not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0068 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010091` - NOVA-100ML / NOVA 100ML - EDT.
- A: 60 (raw `60`) at PO Outstanding!Q93
- B: 70 (raw `70`) at SYN-PO-2526-0001!J126
- Difference: B - A = 70 - 60 = +10
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 60 (unit unresolved) (PO Outstanding!Q93); B records 70 (unit unresolved) (SYN-PO-2526-0001!J126). B - A = +10 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The outstanding difference (+10) is the negative of the received difference (-10) while PO quantities agree. Consistent, not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0069 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010092` - ORCHID-100ML / ORCHID 100ML - BODY MIST.
- A: 60 (raw `60`) at PO Outstanding!Q94
- B: 57 (raw `57`) at SYN-PO-2526-0001!J213
- Difference: B - A = 57 - 60 = -3
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 60 (unit unresolved) (PO Outstanding!Q94); B records 57 (unit unresolved) (SYN-PO-2526-0001!J213). B - A = -3 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The outstanding difference (-3) is the negative of the received difference (+3) while PO quantities agree. Consistent, not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0070 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010100` - WILLOW-100ML / WILLOW 100ML - EDP.
- A: 0 (raw `0`) at PO Outstanding!Q102
- B: 120 (raw `120`) at SYN-PO-2526-0001!J83
- Difference: B - A = 120 - 0 = +120
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q102); B records 120 (unit unresolved) (SYN-PO-2526-0001!J83). B - A = +120 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (120) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L102, PO Outstanding!M102). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0071 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010101` - XENIA-100ML / XENIA 100ML - EDT.
- A: 0 (raw `0`) at PO Outstanding!Q103
- B: 180 (raw `180`) at SYN-PO-2526-0001!J217
- Difference: B - A = 180 - 0 = +180
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q103); B records 180 (unit unresolved) (SYN-PO-2526-0001!J217). B - A = +180 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (180) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L103, PO Outstanding!M103). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0072 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010102` - YARROW-100ML / YARROW 100ML - BODY MIST.
- A: 0 (raw `0`) at PO Outstanding!Q104
- B: 72 (raw `72`) at SYN-PO-2526-0001!J125
- Difference: B - A = 72 - 0 = +72
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q104); B records 72 (unit unresolved) (SYN-PO-2526-0001!J125). B - A = +72 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (72) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L104, PO Outstanding!M104). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0073 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010103` - ZEPHYR-100ML / ZEPHYR 100ML - GIFT SET.
- A: 0 (raw `0`) at PO Outstanding!Q105
- B: 24 (raw `24`) at SYN-PO-2526-0001!J103
- Difference: B - A = 24 - 0 = +24
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q105); B records 24 (unit unresolved) (SYN-PO-2526-0001!J103). B - A = +24 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (24) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L105, PO Outstanding!M105). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0074 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010104` - AURORA-150ML / AURORA 150ML - HAIR MIST.
- A: -12 (raw `-12`) at PO Outstanding!Q106
- B: 0 (raw `0`) at SYN-PO-2526-0001!J88
- Difference: B - A = 0 - -12 = +12
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records -12 (unit unresolved) (PO Outstanding!Q106); B records 0 (unit unresolved) (SYN-PO-2526-0001!J88). B - A = +12 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (12) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L106). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0075 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010105` - BASALT-150ML / BASALT 150ML - EDP.
- A: 0 (raw `0`) at PO Outstanding!Q107
- B: 27 (raw `27`) at SYN-PO-2526-0001!J190
- Difference: B - A = 27 - 0 = +27
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q107); B records 27 (unit unresolved) (SYN-PO-2526-0001!J190). B - A = +27 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (27) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L107, PO Outstanding!M107). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0076 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010106` - CEDAR-150ML / CEDAR 150ML - EDT.
- A: 0 (raw `0`) at PO Outstanding!Q108
- B: 72 (raw `72`) at SYN-PO-2526-0001!J305
- Difference: B - A = 72 - 0 = +72
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q108); B records 72 (unit unresolved) (SYN-PO-2526-0001!J305). B - A = +72 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (72) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L108, PO Outstanding!M108). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0077 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010107` - DUNE-150ML / DUNE 150ML - BODY MIST.
- A: 0 (raw `0`) at PO Outstanding!Q109
- B: 45 (raw `45`) at SYN-PO-2526-0001!J167
- Difference: B - A = 45 - 0 = +45
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q109); B records 45 (unit unresolved) (SYN-PO-2526-0001!J167). B - A = +45 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (45) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L109, PO Outstanding!M109). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0078 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010108` - EMBER-150ML / EMBER 150ML - GIFT SET.
- A: 0 (raw `0`) at PO Outstanding!Q110
- B: 96 (raw `96`) at SYN-PO-2526-0001!J301
- Difference: B - A = 96 - 0 = +96
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q110); B records 96 (unit unresolved) (SYN-PO-2526-0001!J301). B - A = +96 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (96) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L110, PO Outstanding!M110). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0079 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010109` - FJORD-150ML / FJORD 150ML - HAIR MIST.
- A: 0 (raw `0`) at PO Outstanding!Q111
- B: 48 (raw `48`) at SYN-PO-2526-0001!J54
- Difference: B - A = 48 - 0 = +48
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q111); B records 48 (unit unresolved) (SYN-PO-2526-0001!J54). B - A = +48 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (48) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L111, PO Outstanding!M111). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0080 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010110` - GROVE-150ML / GROVE 150ML - EDP.
- A: 0 (raw `0`) at PO Outstanding!Q112
- B: 60 (raw `60`) at SYN-PO-2526-0001!J255
- Difference: B - A = 60 - 0 = +60
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q112); B records 60 (unit unresolved) (SYN-PO-2526-0001!J255). B - A = +60 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (60) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L112, PO Outstanding!M112). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0081 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010111` - HALCYON-150ML / HALCYON 150ML - EDT.
- A: 0 (raw `0`) at PO Outstanding!Q113
- B: 30 (raw `30`) at SYN-PO-2526-0001!J37
- Difference: B - A = 30 - 0 = +30
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q113); B records 30 (unit unresolved) (SYN-PO-2526-0001!J37). B - A = +30 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (30) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L113, PO Outstanding!M113). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0082 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010112` - IRIS-150ML / IRIS 150ML - BODY MIST.
- A: 0 (raw `0`) at PO Outstanding!Q114
- B: 15 (raw `15`) at SYN-PO-2526-0001!J108
- Difference: B - A = 15 - 0 = +15
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q114); B records 15 (unit unresolved) (SYN-PO-2526-0001!J108). B - A = +15 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (15) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L114, PO Outstanding!M114). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0083 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010113` - JUNIPER-150ML / JUNIPER 150ML - GIFT SET.
- A: 0 (raw `0`) at PO Outstanding!Q115
- B: 72 (raw `72`) at SYN-PO-2526-0001!J41
- Difference: B - A = 72 - 0 = +72
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q115); B records 72 (unit unresolved) (SYN-PO-2526-0001!J41). B - A = +72 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (72) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L115, PO Outstanding!M115). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0084 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010114` - KESTREL-150ML / KESTREL 150ML - HAIR MIST.
- A: 0 (raw `0`) at PO Outstanding!Q116
- B: 30 (raw `30`) at SYN-PO-2526-0001!J297
- Difference: B - A = 30 - 0 = +30
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q116); B records 30 (unit unresolved) (SYN-PO-2526-0001!J297). B - A = +30 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (30) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L116, PO Outstanding!M116). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0085 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010115` - LUMEN-150ML / LUMEN 150ML - EDP.
- A: 0 (raw `0`) at PO Outstanding!Q117
- B: 18 (raw `18`) at SYN-PO-2526-0001!J264
- Difference: B - A = 18 - 0 = +18
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q117); B records 18 (unit unresolved) (SYN-PO-2526-0001!J264). B - A = +18 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (18) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L117, PO Outstanding!M117). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0086 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010116` - MERIDIAN-150ML / MERIDIAN 150ML - EDT.
- A: 0 (raw `0`) at PO Outstanding!Q118
- B: 12 (raw `12`) at SYN-PO-2526-0001!J122
- Difference: B - A = 12 - 0 = +12
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q118); B records 12 (unit unresolved) (SYN-PO-2526-0001!J122). B - A = +12 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (12) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L118, PO Outstanding!M118). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0087 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010117` - NOVA-150ML / NOVA 150ML - BODY MIST.
- A: 0 (raw `0`) at PO Outstanding!Q119
- B: 120 (raw `120`) at SYN-PO-2526-0001!J312
- Difference: B - A = 120 - 0 = +120
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q119); B records 120 (unit unresolved) (SYN-PO-2526-0001!J312). B - A = +120 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (120) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L119, PO Outstanding!M119). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0088 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010118` - ORCHID-150ML / ORCHID 150ML - GIFT SET.
- A: 0 (raw `0`) at PO Outstanding!Q120
- B: 180 (raw `180`) at SYN-PO-2526-0001!J132
- Difference: B - A = 180 - 0 = +180
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q120); B records 180 (unit unresolved) (SYN-PO-2526-0001!J132). B - A = +180 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (180) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L120, PO Outstanding!M120). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0089 - Outstanding difference - MISMATCH

Rule `XR-QTY-OUTSTANDING`. Item `SYN-10010119` - PRISM-150ML / PRISM 150ML - HAIR MIST.
- A: 0 (raw `0`) at PO Outstanding!Q121
- B: 144 (raw `144`) at SYN-PO-2526-0001!J203
- Difference: B - A = 144 - 0 = +144
- **OBSERVED_DIFFERENCE**: Outstanding quantity differs: A records 0 (unit unresolved) (PO Outstanding!Q121); B records 144 (unit unresolved) (SYN-PO-2526-0001!J203). B - A = +144 (unit unresolved).
- **POSSIBLE_EXPLANATION**: The absolute difference (144) equals the quantity A records as SCHEDULED for this item (PO Outstanding!L121, PO Outstanding!M121). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven.
- Assumption: The unit of measure is not declared for A and B; the two quantities are compared as plain numbers, as if counted in the same unit.

### XF-0090 - Returns / exceptions - REQUIRES_REVIEW

Rule `XR-RETURN-RECORDED`. Item `SYN-10010070` - SAFFRON-75ML / SAFFRON 75ML - EDP.
- A: 48 (raw ``) at PO Outstanding!N72 PO Outstanding!U72
- B: NOT_AVAILABLE (raw ``) at no cell
- **RECORDED_REASON**: A records a return of 48 on '05/03/2026 return' (date order ambiguous: 2026-03-05 or 2026-05-03) with the reason 'wrong barcode' (PO Outstanding!U72). Normalized reason category: BARCODE_ISSUE_RECORDED. This is the recorded reason, not a verified root cause.
- **OBSERVED_DIFFERENCE**: A records this return twice for '05/03/2026 return' (date order ambiguous: 2026-03-05 or 2026-05-03): 48 in N72 and 48 in U72 - the quantities agree.
- **OBSERVED_DIFFERENCE**: Returns are reported, not netted: no received, outstanding or monetary figure is adjusted for them, because the business rule is unresolved.
- Not supported: Whether returns reduce received or outstanding quantities is not defined by an approved business rule.

### XF-0091 - Returns / exceptions - REQUIRES_REVIEW

Rule `XR-RETURN-RECORDED`. Item `SYN-10010071` - TUNDRA-75ML / TUNDRA 75ML - EDT.
- A: 58 (raw ``) at PO Outstanding!N73 PO Outstanding!U73
- B: NOT_AVAILABLE (raw ``) at no cell
- **RECORDED_REASON**: A records a return of 58 on '05/03/2026 return' (date order ambiguous: 2026-03-05 or 2026-05-03) with the reason 'different package' (PO Outstanding!U73). Normalized reason category: PACKAGING_DIFFERENCE_RECORDED. This is the recorded reason, not a verified root cause.
- **OBSERVED_DIFFERENCE**: A records this return twice for '05/03/2026 return' (date order ambiguous: 2026-03-05 or 2026-05-03): 58 in N73 and 58 in U73 - the quantities agree.
- **OBSERVED_DIFFERENCE**: Returns are reported, not netted: no received, outstanding or monetary figure is adjusted for them, because the business rule is unresolved.
- Not supported: Whether returns reduce received or outstanding quantities is not defined by an approved business rule.

### XF-0092 - Returns / exceptions - REQUIRES_REVIEW

Rule `XR-RETURN-RECORDED`. Item `SYN-10010072` - UMBRA-75ML / UMBRA 75ML - BODY MIST.
- A: 24 (raw ``) at PO Outstanding!O74 PO Outstanding!V74
- B: NOT_AVAILABLE (raw ``) at no cell
- **RECORDED_REASON**: A records a return of 24 on 2026-04-14 with the reason 'wrong barcode' (PO Outstanding!V74). Normalized reason category: BARCODE_ISSUE_RECORDED. This is the recorded reason, not a verified root cause.
- **OBSERVED_DIFFERENCE**: A records this return twice for 2026-04-14: 24 in O74 and 24 in V74 - the quantities agree.
- **OBSERVED_DIFFERENCE**: Returns are reported, not netted: no received, outstanding or monetary figure is adjusted for them, because the business rule is unresolved.
- Not supported: Whether returns reduce received or outstanding quantities is not defined by an approved business rule.

### XF-0093 - Returns / exceptions - REQUIRES_REVIEW

Rule `XR-RETURN-RECORDED`. Item `SYN-10010073` - VELVET-75ML / VELVET 75ML - GIFT SET.
- A: 12 (raw ``) at PO Outstanding!O75 PO Outstanding!V75
- B: NOT_AVAILABLE (raw ``) at no cell
- **RECORDED_REASON**: A records a return of 12 on 2026-04-14 with the reason 'damaged in transit' (PO Outstanding!V75). Normalized reason category: DAMAGE_RECORDED. This is the recorded reason, not a verified root cause.
- **OBSERVED_DIFFERENCE**: A records this return twice for 2026-04-14: 12 in O75 and 12 in V75 - the quantities agree.
- **OBSERVED_DIFFERENCE**: Returns are reported, not netted: no received, outstanding or monetary figure is adjusted for them, because the business rule is unresolved.
- Not supported: Whether returns reduce received or outstanding quantities is not defined by an approved business rule.

### XF-0094 - Returns / exceptions - REQUIRES_REVIEW

Rule `XR-RETURN-RECORDED`. Item `SYN-10010074` - WILLOW-75ML / WILLOW 75ML - HAIR MIST.
- A: AMBIGUOUS (raw ``) at PO Outstanding!N76 PO Outstanding!U76
- B: NOT_AVAILABLE (raw ``) at no cell
- **RECORDED_REASON**: A records a return of 36 on '05/03/2026 return' (date order ambiguous: 2026-03-05 or 2026-05-03) with the reason 'different package' (PO Outstanding!U76). Normalized reason category: PACKAGING_DIFFERENCE_RECORDED. This is the recorded reason, not a verified root cause.
- **OBSERVED_DIFFERENCE**: A records this return twice for '05/03/2026 return' (date order ambiguous: 2026-03-05 or 2026-05-03): 30 in N76 and 36 in U76 - the quantities DIFFER.
- **OBSERVED_DIFFERENCE**: Returns are reported, not netted: no received, outstanding or monetary figure is adjusted for them, because the business rule is unresolved.
- Not supported: Whether returns reduce received or outstanding quantities is not defined by an approved business rule.

### XF-0095 - Returns / exceptions - REQUIRES_REVIEW

Rule `XR-RETURN-RECORDED`. Item `SYN-10010080` - CEDAR-100ML / CEDAR 100ML - EDP.
- A: 6 (raw ``) at PO Outstanding!N82 PO Outstanding!U82
- B: NOT_AVAILABLE (raw ``) at no cell
- **RECORDED_REASON**: A records a return of 6 on '05/03/2026 return' (date order ambiguous: 2026-03-05 or 2026-05-03) with the reason 'wrong barcode' (PO Outstanding!U82). Normalized reason category: BARCODE_ISSUE_RECORDED. This is the recorded reason, not a verified root cause.
- **OBSERVED_DIFFERENCE**: A records this return twice for '05/03/2026 return' (date order ambiguous: 2026-03-05 or 2026-05-03): 6 in N82 and 6 in U82 - the quantities agree.
- **OBSERVED_DIFFERENCE**: Returns are reported, not netted: no received, outstanding or monetary figure is adjusted for them, because the business rule is unresolved.
- Not supported: Whether returns reduce received or outstanding quantities is not defined by an approved business rule.

### XF-0096 - Returns / exceptions - REQUIRES_REVIEW

Rule `XR-RETURN-RECORDED`. Item `SYN-10010081` - DUNE-100ML / DUNE 100ML - EDT.
- A: 10 (raw ``) at PO Outstanding!O83 PO Outstanding!V83
- B: NOT_AVAILABLE (raw ``) at no cell
- **RECORDED_REASON**: A records a return of 10 on 2026-04-14 with the reason 'different package' (PO Outstanding!V83). Normalized reason category: PACKAGING_DIFFERENCE_RECORDED. This is the recorded reason, not a verified root cause.
- **OBSERVED_DIFFERENCE**: A records this return twice for 2026-04-14: 10 in O83 and 10 in V83 - the quantities agree.
- **OBSERVED_DIFFERENCE**: Returns are reported, not netted: no received, outstanding or monetary figure is adjusted for them, because the business rule is unresolved.
- Not supported: Whether returns reduce received or outstanding quantities is not defined by an approved business rule.

### XF-0097 - Returns / exceptions - REQUIRES_REVIEW

Rule `XR-RETURN-RECORDED`. Item `SYN-10010175` - TUNDRA-50ML / TUNDRA 50ML - EDP.
- A: EMPTY (raw ``) at no cell
- B: NOT_AVAILABLE (raw ``) at no cell
- **OBSERVED_DIFFERENCE**: PO Outstanding!V178 in A reads 'see note', which is neither a number nor 'quantity (reason)'. It is kept as raw text.
- **OBSERVED_DIFFERENCE**: Returns are reported, not netted: no received, outstanding or monetary figure is adjusted for them, because the business rule is unresolved.
- Not supported: Whether returns reduce received or outstanding quantities is not defined by an approved business rule.

### XF-0098 - Calculation check - REQUIRES_REVIEW

Rule `XR-CALC-FORMULA`. Item `SYN-10010150` - UMBRA-30ML.
- A: 2584 (raw `2584`) at PO Outstanding!G152
- **OBSERVED_DIFFERENCE**: In A, PO Outstanding!G152 stores 2584, but its own formula =E152*F152 gives 2574 from the stored values it references.
- **UNKNOWN_REASON**: The workbook does not record why the stored result differs (for example, it may not have been recalculated before saving). This is not verified.
- Not supported: The workbook was not recalculated; the stored value is what Excel last saved.

### XF-0099 - Calculation check - REQUIRES_REVIEW

Rule `XR-CALC-PRODUCT`. Item `SYN-10010170` - ORCHID 50ML - EDP.
- B: 667.5 (raw `667.5`) at SYN-PO-2526-0001!I163
- **OBSERVED_DIFFERENCE**: SYN-PO-2526-0001!I163 records 667.5; received quantity x unit cost gives 660.
- **UNKNOWN_REASON**: No reason is recorded in the workbook for this difference.
- Assumption: RECEIVED_AMOUNT is assumed to be RECEIVED_QUANTITY x unit cost (suggested by the column mapping; not an approved accounting definition).

### XF-0100 - Missing or ambiguous data - REQUIRES_REVIEW

Rule `XR-CALC-TOTAL-SPANS-RETURNS`. Item `-`.
- A: VALUE (raw `=SUM(H2:O2)`) at PO Outstanding!P2
- **OBSERVED_DIFFERENCE**: In A, column P ('TOTAL') is computed as =SUM(H2:O2) (for example PO Outstanding!P2), and that range includes the return column(s) N ('05/03/2026 return'), O ('14/04/2026 return').
- **UNKNOWN_REASON**: The workbook does not say whether returned quantities are meant to count as received. The business rule is unresolved, so no figure is adjusted.

### XF-0101 - Missing or ambiguous data - MISSING

Rule `XR-ITEM-NO-IDENTIFIER`. Item `-`.
- B: EMPTY (raw ``) at SYN-PO-2526-0001!A187
- **OBSERVED_DIFFERENCE**: Row 187 of B has quantities or amounts but no item code (SYN-PO-2526-0001!A187).
- **UNKNOWN_REASON**: The row cannot be matched to the other workbook without an item code.

### XF-0102 - Missing or ambiguous data - NOT_COMPARABLE

Rule `XR-AMT-PO`. Item `SYN-10010151` - VELVET-30ML / VELVET 30ML - EDT.
- A: FORMULA_NO_CACHE (raw `=E153*F153`) at PO Outstanding!G153
- B: 2970 (raw `2970`) at SYN-PO-2526-0001!G146
- **OBSERVED_DIFFERENCE**: PO amount is not comparable: A is formula no cache and B is value (PO Outstanding!G153 / SYN-PO-2526-0001!G146).

### XF-0103 - Missing or ambiguous data - NOT_COMPARABLE

Rule `XR-AMT-PO`. Item `SYN-10010160` - EMBER-50ML / EMBER 50ML - EDP.
- A: 427.5 (raw `427.5`) at PO Outstanding!G162
- B: ERROR (raw `#N/A`) at SYN-PO-2526-0001!G245
- **OBSERVED_DIFFERENCE**: PO amount is not comparable: A is value and B is error (PO Outstanding!G162 / SYN-PO-2526-0001!G245).

### XF-0104 - Missing or ambiguous data - NOT_COMPARABLE

Rule `XR-PRICE-UNIT-COST`. Item `SYN-10010160` - EMBER-50ML / EMBER 50ML - EDP.
- A: 7.125 (raw `7.125`) at PO Outstanding!F162
- B: ERROR (raw `#N/A`) at SYN-PO-2526-0001!E245
- **OBSERVED_DIFFERENCE**: Unit cost is not comparable: A is value and B is error (PO Outstanding!F162 / SYN-PO-2526-0001!E245).

### XF-0105 - Missing or ambiguous data - AMBIGUOUS

Rule `XR-QTY-RECEIVED`. Item `SYN-10010166` - KESTREL-50ML / KESTREL 50ML - EDT.
- A: 0 (raw `0`) at no cell
- B: AMBIGUOUS (raw `1,020`) at SYN-PO-2526-0001!H134
- **OBSERVED_DIFFERENCE**: Received quantity cannot be compared because a value is ambiguous: DIGIT_GROUPING_OR_DECIMAL_SEPARATOR_AMBIGUOUS.
- Assumption: Empty receipt-event cells are read as 'no receipt recorded on that date' (they contribute nothing to the sum).

## Evidence integrity

616 of 616 cell references were confirmed by an independent re-parse of the two workbooks (digest, sheet, cell, stored value, formula).

## Limitations

- Local, synthetic-data-first test tool. Not production approval, not an accounting or settlement result, and not authorization to process real customer documents.
- Column meanings, the worksheet, event kinds (receipt / schedule / return), currency, unit of measure and company identity are user confirmations or remain unresolved; none is verified by this tool.
- Formulas are never executed. Stored (cached) results are used as recorded and re-checked only for a small set of recognised same-row formula shapes.
- Returns are reported with their recorded reasons and are never netted against received or outstanding quantities. A recorded reason is not a verified root cause.
- Financial totals are shown only when both workbooks have the same declared currency. They are observed differences in recorded amounts, never a settlement or approved amount.
- Possible explanations are deterministic arithmetic coincidences supported by evidence. They are hypotheses, not causes.
- No LLM, model or external service is used. Nothing is sent to or stored in the Backend.
