# Critical errors

220 critical values were wrong, missing, or read where the annotator could not read.

| category | errors | silent (accepted) | meaning |
|---|---|---|---|
| text_where_annotator_could_not_read | 102 | 35 | OCR returned text where the annotator marked the value unreadable |
| missing_decimal_point | 35 | 0 | the decimal separator was lost ('1.68' -> '168') |
| confused_characters | 28 | 0 | look-alike letter/digit confusion (0/O, 1/I/l, 5/S, 8/B, 2/Z, 6/G) |
| incorrect_digit | 14 | 0 | a digit read as another digit ('6,569.84' -> '6,969.84') |
| incorrect_character | 14 | 0 | another character substitution |
| missing_short_numeric | 14 | 0 | no OCR line covers a short number (1-3 digits) |
| separator_changed | 12 | 0 | same digits, different separators or grouping ('8911.46.92' -> '8911 46 92') |
| missing_value | 12 | 0 | no OCR line covers the value |
| missing_characters | 8 | 0 | characters dropped |
| incorrect_currency | 5 | 0 | currency symbol or code differs |
| merged_cells | 4 | 0 | the value's OCR block also holds other annotated values |
| incorrect_bbox | 3 | 0 | the OCR block box overlaps the annotated line box by less than IoU 0.5 |
| whitespace | 2 | 0 | only spaces differ |

## Every error

| doc | page | field | printed | OCR | categories | decision | validation detected | pass | conf. |
|---|---|---|---|---|---|---|---|---|---|
| `syn_31a8c469acfe` | 1 | amount | `None` | `33,313.6` | text_where_annotator_could_not_read | accepted | True | None | 91.0 |
| `syn_31a8c469acfe` | 1 | amount | `None` | `26,889.3!` | text_where_annotator_could_not_read | rejected | True | None | 71.0 |
| `syn_31a8c469acfe` | 1 | amount | `None` | `46,937.11!` | text_where_annotator_could_not_read | rejected | True | None | 0.0 |
| `syn_31a8c469acfe` | 1 | amount | `None` | `482,378.` | text_where_annotator_could_not_read | rejected | True | None | 55.0 |
| `syn_31a8c469acfe` | 1 | amount | `None` | `160,781..` | text_where_annotator_could_not_read | rejected | True | None | 91.0 |
| `syn_2d532f28f7db` | 1 | quantity | `9,537` | `9,337` | incorrect_digit | needs_review | True | None | 70.0 |
| `syn_0fe7104c728b` | 1 | amount | `None` | `444,575.` | text_where_annotator_could_not_read | rejected | True | None | 95.0 |
| `syn_0fe7104c728b` | 1 | amount | `None` | `94,320.9` | text_where_annotator_could_not_read | accepted | True | None | 92.0 |
| `syn_0fe7104c728b` | 1 | amount | `None` | `295,680.` | text_where_annotator_could_not_read | rejected | True | None | 95.0 |
| `syn_0fe7104c728b` | 1 | amount | `None` | `402,691.` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_9b3fe645414c` | 1 | amount | `None` | `44,812.8C` | text_where_annotator_could_not_read | rejected | True | None | 61.0 |
| `syn_9b3fe645414c` | 1 | amount | `None` | `71,124.3€` | text_where_annotator_could_not_read | accepted | True | None | 89.0 |
| `syn_9b3fe645414c` | 1 | amount | `None` | `180,341.C` | text_where_annotator_could_not_read | rejected | True | None | 86.0 |
| `syn_9b3fe645414c` | 1 | amount | `None` | `288,492.7` | text_where_annotator_could_not_read | accepted | True | None | 91.0 |
| `syn_9b3fe645414c` | 1 | amount | `None` | `264,436.4` | text_where_annotator_could_not_read | accepted | True | None | 90.0 |
| `syn_4a71222bc33f` | 1 | cbm | `13.37` | `13537` | missing_decimal_point, incorrect_character | needs_review | True | None | 53.0 |
| `syn_a826d9d2f565` | 1 | gross_weight | `None` | `f 504.05` | text_where_annotator_could_not_read | rejected | True | None | 54.0 |
| `syn_f906b9dfbc15` | 1 | quantity | `1,270` | `1.270` | separator_changed | needs_review | True | None | 76.0 |
| `syn_f906b9dfbc15` | 1 | quantity | `1,671` | `1671` | missing_decimal_point | needs_review | False | None | 93.0 |
| `syn_13c38a038691` | 1 | cbm | `7.75` | `Tap` | missing_decimal_point, missing_characters, incorrect_character | rejected | True | None | 23.0 |
| `syn_13c38a038691` | 1 | cbm | `11.72` | `11972` | missing_decimal_point, incorrect_character | needs_review | True | None | 58.0 |
| `syn_13c38a038691` | 1 | gross_weight | `9,925.53` | `992523` | missing_decimal_point, incorrect_digit | needs_review | True | None | 8.0 |
| `syn_20434d54c019` | 1 | cbm | `9.37` | `9,37` | separator_changed | rejected | True | None | 90.0 |
| `syn_b16cf25b10af` | 1 | cbm | `15.58` | `5.5` | missing_characters, incorrect_bbox | needs_review | True | None | 94.0 |
| `syn_b16cf25b10af` | 1 | cbm | `None` | `3.5` | text_where_annotator_could_not_read | needs_review | True | None | 96.0 |
| `syn_b16cf25b10af` | 1 | cbm | `None` | `9.37` | text_where_annotator_could_not_read | needs_review | False | None | 95.0 |
| `syn_b16cf25b10af` | 1 | cbm | `None` | `| RECEIVED` | text_where_annotator_could_not_read | rejected | True | None | 76.0 |
| `syn_b16cf25b10af` | 1 | cbm | `None` | `16.95` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_065475787b01` | 1 | shipped_on_board_date | `None` | `Shipped on Board: 25 Jul 2026` | text_where_annotator_could_not_read | rejected | True | None | 87.0 |
| `syn_065475787b01` | 1 | cbm | `None` | `6.98` | text_where_annotator_could_not_read | needs_review | True | None | 96.0 |
| `syn_065475787b01` | 1 | cbm | `None` | `15.5` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_065475787b01` | 1 | cbm | `None` | `13.5` | text_where_annotator_could_not_read | accepted | True | None | 95.0 |
| `syn_065475787b01` | 1 | cbm | `None` | `9.37` | text_where_annotator_could_not_read | needs_review | True | None | 95.0 |
| `syn_065475787b01` | 1 | cbm | `None` | `14.4` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_065475787b01` | 1 | cbm | `None` | `16.9` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_12cc6319e454` | 1 | shipped_on_board_date | `None` | `Shipped on Board: 12 Jun 202` | text_where_annotator_could_not_read | rejected | True | None | 95.0 |
| `syn_12cc6319e454` | 1 | cbm | `None` | `16` | text_where_annotator_could_not_read | needs_review | False | None | 28.0 |
| `syn_12cc6319e454` | 1 | cbm | `None` | `5` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_12cc6319e454` | 1 | cbm | `None` | `27` | text_where_annotator_could_not_read | needs_review | False | None | 75.0 |
| `syn_12cc6319e454` | 1 | cbm | `None` | `1(` | text_where_annotator_could_not_read | rejected | True | None | 72.0 |
| `syn_b23a46d84dd2` | 1 | shipped_on_board_date | `None` | `Shipped on Board: 25 Jun 202` | text_where_annotator_could_not_read | rejected | True | None | 95.0 |
| `syn_b23a46d84dd2` | 1 | cbm | `None` | `9.36` | text_where_annotator_could_not_read | needs_review | False | None | 70.0 |
| `syn_b23a46d84dd2` | 1 | cbm | `None` | `6.62` | text_where_annotator_could_not_read | accepted | True | None | 90.0 |
| `syn_b23a46d84dd2` | 1 | cbm | `None` | `23.€` | text_where_annotator_could_not_read | rejected | True | None | 88.0 |
| `syn_cf537e5d86f6` | 1 | total_value | `None` | `Total Amount: GBP` | text_where_annotator_could_not_read | rejected | True | None | 89.0 |
| `syn_3a9d060679dc` | 1 | unit_price | `15.83` | `15785` | missing_decimal_point, incorrect_character, incorrect_digit | needs_review | True | None | 67.0 |
| `syn_93adfe595ae3` | 1 | unit_price | `31.95` | `3105` | missing_decimal_point, incorrect_digit | needs_review | True | None | 48.0 |
| `syn_93adfe595ae3` | 1 | quantity | `531` | `Sal` | confused_characters, incorrect_character | rejected | True | None | 52.0 |
| `syn_efd2697aa16e` | 1 | quantity | `3,529` | `None` | missing_value | missing | False | None | None |
| `syn_efd2697aa16e` | 1 | unit_price | `64.32` | `643` | missing_decimal_point, missing_characters | needs_review | True | None | 77.0 |
| `syn_3551bbd17833` | 1 | quantity | `2,220` | `None` | missing_value | missing | False | None | None |
| `syn_3551bbd17833` | 1 | quantity | `297` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_3551bbd17833` | 1 | quantity | `1,815` | `1815` | missing_decimal_point | needs_review | False | None | 86.0 |
| `syn_0a919100f1dc` | 1 | quantity | `5,267` | `None` | missing_value | missing | False | None | None |
| `syn_0a919100f1dc` | 1 | quantity | `5,304` | `None` | missing_value | missing | False | None | None |
| `syn_0b414a2a4fdd` | 1 | gross_weight | `None` | `26,351.57` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_0b414a2a4fdd` | 1 | net_weight | `None` | `21,037.24` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_0b414a2a4fdd` | 1 | gross_weight | `None` | `720.22` | text_where_annotator_could_not_read | needs_review | False | None | 10.0 |
| `syn_0b414a2a4fdd` | 1 | net_weight | `None` | `REGEIVED` | text_where_annotator_could_not_read | rejected | True | None | 85.0 |
| `syn_0b414a2a4fdd` | 1 | gross_weight | `None` | `,650.56` | text_where_annotator_could_not_read | rejected | True | None | 86.0 |
| `syn_9167ca374711` | 1 | gross_weight | `None` | `78,` | text_where_annotator_could_not_read | rejected | True | None | 75.0 |
| `syn_9167ca374711` | 1 | gross_weight | `None` | `26,` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_9167ca374711` | 1 | gross_weight | `None` | `22,` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_9167ca374711` | 1 | gross_weight | `None` | `74,` | text_where_annotator_could_not_read | rejected | True | None | 94.0 |
| `syn_b1d045073bd3` | 1 | invoice_number | `INV-2026-0928` | `INV -2026-0928` | whitespace | needs_review | True | None | 15.0 |
| `syn_b1d045073bd3` | 1 | quantity | `5,955` | `5.955` | separator_changed | needs_review | True | None | 83.0 |
| `syn_b1d045073bd3` | 1 | quantity | `945` | `845` | incorrect_digit | needs_review | False | None | 26.0 |
| `syn_aaf79a7188c1` | 1 | quantity | `5,955` | `51955` | missing_decimal_point, incorrect_character | needs_review | False | None | 36.0 |
| `syn_b7e29f27db89` | 1 | gross_weight | `None` | `95` | text_where_annotator_could_not_read | needs_review | True | None | 96.0 |
| `syn_b7e29f27db89` | 1 | gross_weight | `None` | `20` | text_where_annotator_could_not_read | needs_review | True | None | 96.0 |
| `syn_b7e29f27db89` | 1 | gross_weight | `None` | `6,:` | text_where_annotator_could_not_read | rejected | True | None | 52.0 |
| `syn_3158f95c32f2` | 1 | cbm | `14.51` | `14,51` | separator_changed | rejected | True | None | 89.0 |
| `syn_e9243a9a6389` | 1 | quantity | `969` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_e9243a9a6389` | 1 | quantity | `8,938` | `None` | missing_value | missing | False | None | None |
| `syn_e9243a9a6389` | 1 | net_weight | `97,432.71` | `97, 432.71` | whitespace | rejected | True | None | 72.0 |
| `syn_e9243a9a6389` | 1 | quantity | `346` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_e9243a9a6389` | 1 | net_weight | `4,403.45` | `None` | missing_value | missing | False | None | None |
| `syn_e9243a9a6389` | 1 | gross_weight | `76,627.63` | `7662763` | missing_decimal_point | needs_review | True | None | 88.0 |
| `syn_884959274f62` | 1 | cbm | `15.72` | `15:72` | missing_decimal_point | rejected | True | None | 90.0 |
| `syn_884959274f62` | 1 | cbm | `7.13` | `7:13` | missing_decimal_point | rejected | True | None | 75.0 |
| `syn_a120fe7eba1d` | 1 | cbm | `7.13` | `743` | missing_decimal_point, incorrect_digit | needs_review | True | None | 62.0 |
| `syn_b45780c2aa2e` | 1 | gross_weight | `None` | `3,9` | text_where_annotator_could_not_read | needs_review | True | None | 96.0 |
| `syn_b45780c2aa2e` | 1 | gross_weight | `None` | `1,2` | text_where_annotator_could_not_read | needs_review | True | None | 96.0 |
| `syn_b45780c2aa2e` | 1 | gross_weight | `None` | `10,` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_b45780c2aa2e` | 1 | gross_weight | `None` | `10!` | text_where_annotator_could_not_read | rejected | True | None | 76.0 |
| `syn_b45780c2aa2e` | 1 | gross_weight | `None` | `4,7` | text_where_annotator_could_not_read | needs_review | True | None | 91.0 |
| `syn_b45780c2aa2e` | 1 | gross_weight | `None` | `76,` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_5b2c229d6219` | 1 | quantity | `346` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_f733a0f934b1` | 1 | gross_weight | `5,509.90` | `5,909.90` | incorrect_digit | needs_review | False | None | 92.0 |
| `syn_5dc7724048fc` | 1 | gross_weight | `7,745.48` | `7.74548` | separator_changed | needs_review | False | None | 35.0 |
| `syn_5dc7724048fc` | 2 | gross_weight | `3,441.54` | `3IA4LS4` | missing_decimal_point, incorrect_character, missing_characters, confused_characters | rejected | True | None | 7.0 |
| `syn_5f26b279fe8b` | 1 | gross_weight | `5,509.90` | `5,909.90` | incorrect_digit | needs_review | False | None | 92.0 |
| `syn_5031b9967643` | 1 | gross_weight | `5,509.90` | `5,909.90` | incorrect_digit | needs_review | False | None | 92.0 |
| `syn_7b1ccb127af6` | 1 | gross_weight | `None` | `5,509` | text_where_annotator_could_not_read | needs_review | True | None | 91.0 |
| `syn_7b1ccb127af6` | 1 | gross_weight | `None` | `7,745.` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_7b1ccb127af6` | 1 | cbm | `None` | `22.93` | text_where_annotator_could_not_read | needs_review | False | None | 95.0 |
| `syn_7b1ccb127af6` | 2 | gross_weight | `None` | `RECEIVED` | text_where_annotator_could_not_read | rejected | True | None | 94.0 |
| `syn_7b1ccb127af6` | 2 | cbm | `None` | `0.51` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_ea55e7101623` | 1 | gross_weight | `5,509.90` | `5,909.90` | incorrect_digit | needs_review | False | None | 92.0 |
| `syn_4bef102dedb0` | 2 | gross_weight | `3,441.54` | `3441.54` | separator_changed | needs_review | False | None | 78.0 |
| `syn_59a0a7d46de2` | 1 | cbm | `8.51` | `851` | missing_decimal_point | needs_review | True | None | 77.0 |
| `syn_1b26fcc04f57` | 2 | gross_weight | `None` | `À eight 16` | text_where_annotator_could_not_read | rejected | True | None | 83.0 |
| `syn_deedbc9d63e6` | 1 | cbm | `0.96` | `0.%` | missing_characters, incorrect_character | rejected | True | None | 90.0 |
| `syn_deedbc9d63e6` | 2 | gross_weight | `4,873.15` | `4873.15` | separator_changed | needs_review | False | None | 92.0 |
| `syn_deedbc9d63e6` | 2 | gross_weight | `34,949.22` | `None` | missing_value | missing | False | None | None |
| `syn_c76efae5c982` | 1 | quantity | `494` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_c76efae5c982` | 1 | quantity | `344` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_c76efae5c982` | 1 | unit_price | `83.41` | `8341` | missing_decimal_point | needs_review | True | None | 88.0 |
| `syn_c76efae5c982` | 1 | quantity | `702` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_c76efae5c982` | 1 | unit_price | `8.35` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_c76efae5c982` | 1 | hs_code | `2712.43.41` | `27124341` | separator_changed | needs_review | False | None | 94.0 |
| `syn_c76efae5c982` | 1 | unit_price | `85.00` | `None` | missing_value | missing | False | None | None |
| `syn_801940ec8c12` | 1 | quantity | `72` | `22.` | incorrect_digit | rejected | True | None | 64.0 |
| `syn_834a56c56315` | 1 | hs_code | `None` | `3711.20.` | text_where_annotator_could_not_read | needs_review | False | None | 95.0 |
| `syn_834a56c56315` | 1 | hs_code | `None` | `6384` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_834a56c56315` | 1 | quantity | `None` | `702` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_834a56c56315` | 1 | hs_code | `None` | `2755` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_ad33951b0d54` | 1 | unit_price | `None` | `62.58` | text_where_annotator_could_not_read | accepted | True | None | 95.0 |
| `syn_ad33951b0d54` | 1 | unit_price | `None` | `12.20` | text_where_annotator_could_not_read | accepted | True | None | 95.0 |
| `syn_ad33951b0d54` | 1 | unit_price | `None` | `83.41` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_ad33951b0d54` | 1 | unit_price | `None` | `85.00` | text_where_annotator_could_not_read | accepted | True | None | 95.0 |
| `syn_ad33951b0d54` | 1 | unit_price | `None` | `20.09` | text_where_annotator_could_not_read | accepted | True | None | 95.0 |
| `syn_6fe874ee83b8` | 1 | quantity | `8,276` | `None` | missing_value | missing | False | None | None |
| `syn_6fe874ee83b8` | 1 | quantity | `588` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_6fe874ee83b8` | 1 | unit_price | `43.36` | `43.%6` | incorrect_character | rejected | True | None | 70.0 |
| `syn_e5c8bbcb92d2` | 1 | unit_price | `None` | `30.29` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_e5c8bbcb92d2` | 1 | unit_price | `None` | `20.35` | text_where_annotator_could_not_read | accepted | True | None | 95.0 |
| `syn_e5c8bbcb92d2` | 1 | unit_price | `None` | `93.96` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_e5c8bbcb92d2` | 1 | unit_price | `None` | `77.49` | text_where_annotator_could_not_read | accepted | True | None | 95.0 |
| `syn_e5c8bbcb92d2` | 1 | unit_price | `None` | `38.81` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_e5c8bbcb92d2` | 1 | unit_price | `None` | `43.36` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_e3ca1fac2981` | 1 | hs_code | `7793.77.40` | `7793.77 40` | separator_changed, merged_cells | needs_review | False | None | 63.0 |
| `syn_e3ca1fac2981` | 1 | quantity | `2,377` | `None` | missing_value | missing | False | None | None |
| `syn_e3ca1fac2981` | 1 | quantity | `423` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_3f650dc6c956` | 1 | unit_price | `None` | `41.79` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_3f650dc6c956` | 1 | unit_price | `None` | `91.64` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_3f650dc6c956` | 1 | unit_price | `None` | `48.85` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_3f650dc6c956` | 1 | unit_price | `None` | `15.48` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_3f650dc6c956` | 1 | unit_price | `None` | `47.10` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_3f650dc6c956` | 1 | unit_price | `None` | `61.70` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_dc0c157e0329` | 1 | quantity | `423` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_d66d30d20119` | 1 | unit_price | `36.27` | `3.27` | missing_characters | needs_review | True | None | 73.0 |
| `syn_d66d30d20119` | 1 | gross_weight | `166,745.98 kg` | `166,745.96 kg` | incorrect_digit | needs_review | False | None | 86.0 |
| `syn_22c93683b854` | 1 | unit_price | `5.51` | `5:51` | missing_decimal_point | rejected | True | None | 70.0 |
| `syn_22c93683b854` | 1 | unit_price | `72.52` | `2252` | missing_decimal_point, missing_characters, incorrect_character | needs_review | True | None | 0.0 |
| `syn_615d6a059a9b` | 1 | amount | `None` | `6,900.` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_615d6a059a9b` | 1 | amount | `None` | `74,557.34` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_615d6a059a9b` | 1 | amount | `None` | `32,634.00` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_51ace3533209` | 1 | iban | `GB58OFXI03603665258293` | `GB580FX103603665258293` | confused_characters | needs_review | True | None | 75.0 |
| `syn_c0b07fb4b0cd` | 1 | unit_price | `59.33` | `$9.33` | incorrect_currency | needs_review | True | None | 79.0 |
| `syn_c0b07fb4b0cd` | 1 | amount | `59,923.30` | `$9,923.30` | incorrect_currency | needs_review | True | None | 81.0 |
| `syn_c0b07fb4b0cd` | 1 | unit_price | `33.23` | `None` | missing_value | missing | False | None | None |
| `syn_c0b07fb4b0cd` | 1 | iban | `GB58OFXI03603665258293` | `GBS8OFXI03603665258293` | confused_characters | needs_review | True | None | 41.0 |
| `syn_8938e6a7eddb` | 1 | quantity | `460` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_8938e6a7eddb` | 1 | iban | `GB58OFXI03603665258293` | `GB580FX103603665258293` | confused_characters | needs_review | True | None | 80.0 |
| `syn_db93164cee82` | 1 | iban | `GB58OFXI03603665258293` | `GB580FX103603665258293` | confused_characters | needs_review | True | None | 77.0 |
| `syn_bdd4eaa1af76` | 1 | iban | `GB58OFXI03603665258293` | `GB580FX103603665258293` | confused_characters | needs_review | True | None | 75.0 |
| `syn_96eac165a002` | 1 | iban | `GB58OFXI03603665258293` | `GB580FX103603665258293` | confused_characters | needs_review | True | None | 75.0 |
| `syn_fcd60f5a00c2` | 1 | iban | `GB58OFXI03603665258293` | `GB580FX103603665258293` | confused_characters | needs_review | True | None | 67.0 |
| `syn_46a628828ab8` | 1 | unit_price | `5.77` | `Said` | missing_decimal_point, confused_characters, incorrect_character | rejected | True | None | 28.0 |
| `syn_46a628828ab8` | 1 | iban | `GB58OFXI03603665258293` | `GB580FX103603665258293` | confused_characters | needs_review | True | None | 73.0 |
| `syn_feda52f02679` | 1 | iban | `GB58OFXI03603665258293` | `GB580FX103603665258293` | confused_characters | needs_review | True | None | 75.0 |
| `syn_65d130723094` | 1 | iban | `GB58OFXI03603665258293` | `GB580FX103603665258293` | confused_characters | needs_review | True | None | 75.0 |
| `syn_d4c5d699db5c` | 1 | quantity | `460` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_d4c5d699db5c` | 1 | iban | `GB58OFXI03603665258293` | `GB580FX103603665258293` | confused_characters | needs_review | True | None | 79.0 |
| `syn_576e833ececa` | 1 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | confused_characters | needs_review | True | None | 90.0 |
| `syn_e27ffe744bf3` | 1 | unit_price | `40.25` | `43` | missing_decimal_point, missing_characters, incorrect_digit, merged_cells, incorrect_bbox | needs_review | True | None | 71.0 |
| `syn_e27ffe744bf3` | 1 | unit_price | `52.02` | `$2.02` | incorrect_currency | needs_review | True | None | 94.0 |
| `syn_e27ffe744bf3` | 1 | quantity | `7,622` | `7622` | missing_decimal_point | needs_review | True | None | 92.0 |
| `syn_e27ffe744bf3` | 1 | unit_price | `39.63` | `3963` | missing_decimal_point | needs_review | True | None | 83.0 |
| `syn_e27ffe744bf3` | 1 | iban | `GB04HXRZ83490165243827` | `GBOSHXRZB3490 165243827` | confused_characters, incorrect_character | rejected | True | None | 85.0 |
| `syn_b1dc5f992fb5` | 1 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | confused_characters | needs_review | True | None | 91.0 |
| `syn_8229c863d578` | 1 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | confused_characters | needs_review | True | None | 91.0 |
| `syn_22c72564a86f` | 1 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | confused_characters | needs_review | True | None | 90.0 |
| `syn_1d4a9a7dc9e9` | 1 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | confused_characters | needs_review | True | None | 90.0 |
| `syn_66f4f352b98e` | 1 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | confused_characters | needs_review | True | None | 92.0 |
| `syn_d2a394e3ddf0` | 1 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | confused_characters | needs_review | True | None | 92.0 |
| `syn_58cb4ad9874f` | 1 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | confused_characters | needs_review | True | None | 90.0 |
| `syn_c44520e27865` | 1 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | confused_characters | needs_review | True | None | 90.0 |
| `syn_ec917db5dde4` | 1 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490 165243827` | confused_characters | needs_review | True | None | 47.0 |
| `syn_54b1605abb42` | 1 | quantity | `9,615` | `9615` | missing_decimal_point | needs_review | False | None | 88.0 |
| `syn_54b1605abb42` | 1 | cbm | `21.21` | `2121` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_caa7f8d369b9` | 1 | net_weight | `None` | `3,73T.` | text_where_annotator_could_not_read | rejected | True | None | 85.0 |
| `syn_caa7f8d369b9` | 1 | net_weight | `None` | `17,605.70 \` | text_where_annotator_could_not_read | rejected | True | None | 90.0 |
| `syn_bb381efe1f30` | 1 | gross_weight | `None` | `121,883.1` | text_where_annotator_could_not_read | needs_review | True | None | 90.0 |
| `syn_bb381efe1f30` | 1 | gross_weight | `None` | `25,630.08` | text_where_annotator_could_not_read | accepted | True | None | 94.0 |
| `syn_bb381efe1f30` | 1 | gross_weight | `None` | `19,014.1¢` | text_where_annotator_could_not_read | rejected | True | None | 81.0 |
| `syn_3a0eb783e171` | 1 | gross_weight | `22,983.52 kg` | `22,963.52 kg` | incorrect_digit | needs_review | False | None | 77.0 |
| `syn_b23cbee49346` | 1 | cbm | `9.71` | `C7 A` | missing_decimal_point, incorrect_character | rejected | True | None | 0.0 |
| `syn_76acdc05deb3` | 1 | gross_weight | `None` | `13,603.2°` | text_where_annotator_could_not_read | rejected | True | None | 63.0 |
| `syn_357bebd888c8` | 1 | quantity | `1,617` | `1617` | missing_decimal_point | needs_review | False | None | 90.0 |
| `syn_357bebd888c8` | 1 | cbm | `4.03` | `403` | missing_decimal_point | needs_review | True | None | 93.0 |
| `syn_05a7155cae23` | 1 | gross_weight | `None` | `105,073.$` | text_where_annotator_could_not_read | rejected | True | None | 69.0 |
| `syn_05a7155cae23` | 1 | gross_weight | `None` | `19,536.92` | text_where_annotator_could_not_read | accepted | True | None | 84.0 |
| `syn_3046b8d94dd9` | 1 | quantity | `1,617` | `1617` | missing_decimal_point | needs_review | False | None | 91.0 |
| `syn_1f5082445ea6` | 1 | gross_weight | `443.02` | `None` | missing_value | missing | False | None | None |
| `syn_da3236cbb191` | 1 | shipped_on_board_date | `None` | `SHIPPED ON BOARD DATE: 16 Feb 20` | text_where_annotator_could_not_read | rejected | True | None | 50.0 |
| `syn_6f6d633f2f35` | 1 | container_number | `OOLU7566738` | `OOLU7S66738` | confused_characters | needs_review | True | None | 78.0 |
| `syn_6f6d633f2f35` | 1 | gross_weight | `4,011.91` | `401191` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_45b0161d06f0` | 1 | shipped_on_board_date | `None` | `SHIPPED ON BOARD DATE: 14 Apr 20` | text_where_annotator_could_not_read | rejected | True | None | 95.0 |
| `syn_3c4d6975ceac` | 1 | container_number | `OOLU5934553` | `OOLUS934553` | confused_characters | needs_review | True | None | 89.0 |
| `syn_11530f0cd300` | 1 | shipped_on_board_date | `None` | `SHIPPED ON BOARD DATE: 1 Jan 202` | text_where_annotator_could_not_read | rejected | True | None | 92.0 |
| `syn_72d6e5279fe9` | 1 | container_number | `OOLU5934553` | `OOLUS934553` | confused_characters | needs_review | True | None | 91.0 |
| `syn_c9b7ee7cd6e3` | 1 | quantity | `1,616` | `1616` | missing_decimal_point | needs_review | False | None | 90.0 |
| `syn_c9b7ee7cd6e3` | 1 | hs_code | `9592.14.76` | `95921476` | separator_changed | needs_review | False | None | 95.0 |
| `syn_942e29a5df60` | 1 | hs_code | `None` | `38.69` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_942e29a5df60` | 1 | quantity | `None` | `251` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_942e29a5df60` | 1 | quantity | `None` | `616` | text_where_annotator_could_not_read | needs_review | True | None | 96.0 |
| `syn_f88c5cb686ea` | 1 | unit_price | `26.08` | `2608` | missing_decimal_point | needs_review | True | None | 61.0 |
| `syn_be9f301f0ffa` | 1 | unit_price | `52.71` | `52571` | missing_decimal_point, incorrect_character | needs_review | True | None | 77.0 |
| `syn_0603ffcb492a` | 1 | unit_price | `None` | `52.71` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_0603ffcb492a` | 1 | unit_price | `None` | `76.09` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_0603ffcb492a` | 1 | unit_price | `None` | `26.08` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_0603ffcb492a` | 1 | unit_price | `None` | `23.44` | text_where_annotator_could_not_read | accepted | True | None | 95.0 |
| `syn_e6e7a45d0a6a` | 1 | quantity | `308` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_741ec87d07cf` | 1 | hs_code | `2851.24.58` | `28512458` | separator_changed, merged_cells | needs_review | False | None | 82.0 |
| `syn_741ec87d07cf` | 1 | unit_price | `28.92` | `2892` | missing_decimal_point | needs_review | True | None | 83.0 |
| `syn_741ec87d07cf` | 1 | quantity | `3,270` | `3270` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 86.0 |
| `syn_741ec87d07cf` | 1 | unit_price | `59.10` | `$9.10` | incorrect_currency | needs_review | True | None | 87.0 |
| `syn_741ec87d07cf` | 1 | total_value | `USD 226,844.37` | `USO 226,844.37` | incorrect_currency, separator_changed | rejected | True | None | 88.0 |
