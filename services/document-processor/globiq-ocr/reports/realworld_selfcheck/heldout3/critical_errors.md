# Critical errors

779 critical values were wrong, missing, or read where the annotator could not read.

| category | errors | silent (accepted) | meaning |
|---|---|---|---|
| missing_decimal_point | 187 | 0 | the decimal separator was lost ('1.68' -> '168') |
| merged_cells | 187 | 0 | the value's OCR block also holds other annotated values |
| whitespace | 173 | 0 | only spaces differ |
| incorrect_bbox | 150 | 0 | the OCR block box overlaps the annotated line box by less than IoU 0.5 |
| text_where_annotator_could_not_read | 138 | 17 | OCR returned text where the annotator marked the value unreadable |
| separator_changed | 114 | 0 | same digits, different separators or grouping ('8911.46.92' -> '8911 46 92') |
| missing_short_numeric | 50 | 0 | no OCR line covers a short number (1-3 digits) |
| missing_value | 50 | 0 | no OCR line covers the value |
| missing_characters | 47 | 0 | characters dropped |
| incorrect_character | 47 | 0 | another character substitution |
| incorrect_digit | 40 | 1 | a digit read as another digit ('6,569.84' -> '6,969.84') |
| confused_characters | 21 | 0 | look-alike letter/digit confusion (0/O, 1/I/l, 5/S, 8/B, 2/Z, 6/G) |
| extra_characters | 7 | 0 | characters added |
| incorrect_currency | 4 | 0 | currency symbol or code differs |
| incorrect_date | 1 | 0 | a date field read wrongly (with its character-level categories) |

## Every error

| doc | page | field | printed | OCR | categories | decision | validation detected | pass | conf. |
|---|---|---|---|---|---|---|---|---|---|
| `syn_ef70802ed1c9` | 1 | iban | `GB07CZIC71498512000210` | `GB07CZIC7149851 2000210` | whitespace | needs_review | False | None | 0.0 |
| `syn_415220dc0d91` | 1 | iban | `GB07CZIC71498512000210` | `GBO7CZIC7 14985 12000210` | confused_characters | needs_review | True | None | 66.0 |
| `syn_62a32dbcc8d4` | 1 | iban | `GB07CZIC71498512000210` | `GB07CZIC7149851 2000210` | whitespace | needs_review | False | None | 0.0 |
| `syn_da9493bb0c0a` | 1 | iban | `GB07CZIC71498512000210` | `GB07CZIC7149851 2000210` | whitespace | needs_review | False | None | 0.0 |
| `syn_0d520cbb1816` | 1 | iban | `GB07CZIC71498512000210` | `GB07CZIC7149851 2000210` | whitespace | needs_review | False | None | 0.0 |
| `syn_215b5574d76c` | 1 | quantity | `None` | `3,500` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_215b5574d76c` | 1 | iban | `GB07CZIC71498512000210` | `GB07CZIC7149851 2000210` | whitespace | needs_review | False | None | 0.0 |
| `syn_f7616ae33255` | 1 | iban | `GB07CZIC71498512000210` | `GB07CZIC7149851 2000210` | whitespace | needs_review | False | None | 0.0 |
| `syn_06019215f557` | 1 | iban | `GB07CZIC71498512000210` | `GBO7CZIC7 1498512000210` | confused_characters | needs_review | True | None | 9.0 |
| `syn_e2b5235463ba` | 1 | iban | `GB65DEIV99276690546631` | `GB65DE1V9927669054663 1` | confused_characters | needs_review | True | None | 86.0 |
| `syn_6ec157bdeaec` | 1 | unit_price | `None` | `53.19` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_6ec157bdeaec` | 1 | unit_price | `None` | `83.8` | text_where_annotator_could_not_read | needs_review | True | None | 96.0 |
| `syn_6ec157bdeaec` | 1 | amount | `None` | `751,608.08` | text_where_annotator_could_not_read | needs_review | True | None | 93.0 |
| `syn_6ec157bdeaec` | 1 | unit_price | `None` | `21.1` | text_where_annotator_could_not_read | needs_review | False | None | 95.0 |
| `syn_6ec157bdeaec` | 1 | amount | `None` | `45,496.08` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_beafea49afec` | 1 | iban | `GB65DEIV99276690546631` | `GB6SDEIV99276690546631` | confused_characters | needs_review | True | None | 77.0 |
| `syn_e97a4a2f9ae1` | 1 | unit_price | `47.57` | `4757` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 94.0 |
| `syn_e97a4a2f9ae1` | 1 | unit_price | `67.21` | `6721` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 85.0 |
| `syn_e97a4a2f9ae1` | 1 | quantity | `453` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_e97a4a2f9ae1` | 1 | iban | `GB76CSJX19800632775439` | `GB76CSJX 19800632775439` | whitespace | needs_review | False | None | 64.0 |
| `syn_4deae97e3276` | 1 | iban | `GB76CSJX19800632775439` | `GB76CSJX1 9800632775439` | whitespace | accepted | True | None | 86.0 |
| `syn_5d887f4e25d2` | 1 | iban | `GB76CSJX19800632775439` | `GB76CSJX1 9800632775439` | whitespace | accepted | True | None | 90.0 |
| `syn_96787b2f6045` | 1 | amount | `21,171.15` | `27115` | missing_decimal_point, missing_characters | needs_review | True | None | 0.0 |
| `syn_3b12cbf06dd4` | 1 | cbm | `22.50` | `2250` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_3b12cbf06dd4` | 1 | net_weight | `7,211.33` | `72113` | missing_decimal_point, missing_characters | needs_review | True | None | 69.0 |
| `syn_3b12cbf06dd4` | 1 | gross_weight | `2,943.54` | `2.943 54` | separator_changed | rejected | True | None | 57.0 |
| `syn_3b12cbf06dd4` | 1 | cbm | `7.47` | `747` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_7b4312392518` | 1 | quantity | `None` | `40` | text_where_annotator_could_not_read | needs_review | False | None | 92.0 |
| `syn_7b4312392518` | 1 | quantity | `None` | `732` | text_where_annotator_could_not_read | needs_review | False | None | 94.0 |
| `syn_40f29e6ae3ba` | 1 | cbm | `7.47` | `747` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_78676bf745c0` | 1 | cbm | `3.39` | `339` | missing_decimal_point | needs_review | True | None | 93.0 |
| `syn_78676bf745c0` | 1 | cbm | `12.28` | `1228` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_78676bf745c0` | 1 | cbm | `2.46` | `246` | missing_decimal_point | needs_review | True | None | 94.0 |
| `syn_78676bf745c0` | 1 | gross_weight | `7,125.49` | `7,12549` | separator_changed | rejected | True | None | 92.0 |
| `syn_eb7e153dc34a` | 1 | net_weight | `None` | `4,469.12` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_eb7e153dc34a` | 1 | net_weight | `None` | `RECEWED` | text_where_annotator_could_not_read | rejected | True | None | 83.0 |
| `syn_eb7e153dc34a` | 1 | net_weight | `None` | `6,597.68` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_5442e73d585c` | 1 | cbm | `9.28` | `928` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_5442e73d585c` | 1 | net_weight | `7,434.48` | `7AMAB` | missing_decimal_point, missing_characters, incorrect_character, confused_characters | rejected | True | None | 61.0 |
| `syn_f6f1acd47fbb` | 1 | gross_weight | `None` | `6,602.25` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_f6f1acd47fbb` | 1 | gross_weight | `None` | `8,029.24` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_f6f1acd47fbb` | 1 | gross_weight | `None` | `12,872.44` | text_where_annotator_could_not_read | needs_review | False | None | 94.0 |
| `syn_842526473ca6` | 1 | net_weight | `7,434.48` | `7434.48` | separator_changed | needs_review | False | None | 75.0 |
| `syn_d9c4ef2d7659` | 1 | cbm | `14.82` | `1482` | missing_decimal_point | needs_review | True | None | 89.0 |
| `syn_d9c4ef2d7659` | 1 | cbm | `22.54` | `2254` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_a9a60cd5c823` | 1 | cbm | `None` | `15.32` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_a9a60cd5c823` | 1 | cbm | `None` | `16.63` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_cbd918305463` | 1 | container_number | `TGHU1409238` | `TGHU 1409238` | whitespace | needs_review | False | None | 89.0 |
| `syn_cbd918305463` | 1 | cbm | `3.44` | `344` | missing_decimal_point | needs_review | True | None | 87.0 |
| `syn_cbd918305463` | 1 | cbm | `11.81` | `1181` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_cbbf66b708b2` | 1 | container_number | `TGHU1409238` | `T@HU1409238` | separator_changed | rejected | True | None | 88.0 |
| `syn_640f748acc0b` | 1 | cbm | `7.79` | `799` | missing_decimal_point, incorrect_digit | needs_review | True | None | 71.0 |
| `syn_4190925e4942` | 1 | container_number | `TGHU1409238` | `TGHU 1409238` | whitespace | needs_review | False | None | 0.0 |
| `syn_b8c576be4c75` | 1 | gross_weight | `576.27` | `57627` | missing_decimal_point | needs_review | True | None | 91.0 |
| `syn_b8c576be4c75` | 1 | cbm | `4.91` | `491` | missing_decimal_point | needs_review | True | None | 92.0 |
| `syn_b8c576be4c75` | 1 | gross_weight | `1,988.15` | `1,968.15` | incorrect_digit | needs_review | False | None | 77.0 |
| `syn_255fd580e47e` | 1 | gross_weight | `None` | `576.27` | text_where_annotator_could_not_read | needs_review | False | None | 95.0 |
| `syn_255fd580e47e` | 1 | gross_weight | `None` | `RECERVED` | text_where_annotator_could_not_read | rejected | True | None | 85.0 |
| `syn_255fd580e47e` | 1 | gross_weight | `None` | `2,323.05` | text_where_annotator_could_not_read | needs_review | False | None | 94.0 |
| `syn_255fd580e47e` | 1 | gross_weight | `None` | `1,988.15` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_932dda932ea1` | 1 | cbm | `4.91` | `491` | missing_decimal_point | needs_review | True | None | 93.0 |
| `syn_966bed563ea1` | 1 | hs_code | `2552.16.50` | `25521650` | separator_changed, merged_cells | needs_review | False | None | 91.0 |
| `syn_966bed563ea1` | 1 | unit_price | `82.94` | `8294` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 92.0 |
| `syn_966bed563ea1` | 1 | hs_code | `3957.88.19` | `39578819` | separator_changed, merged_cells | needs_review | False | None | 68.0 |
| `syn_966bed563ea1` | 1 | unit_price | `8.87` | `887` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 92.0 |
| `syn_966bed563ea1` | 1 | hs_code | `9748.66.25` | `97486625` | separator_changed, merged_cells | needs_review | False | None | 88.0 |
| `syn_3ad39a8d42bb` | 1 | unit_price | `None` | `82.9` | text_where_annotator_could_not_read | needs_review | True | None | 96.0 |
| `syn_3ad39a8d42bb` | 1 | amount | `None` | `179,896.86` | text_where_annotator_could_not_read | needs_review | True | None | 95.0 |
| `syn_3ad39a8d42bb` | 1 | unit_price | `None` | `8.8` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_3ad39a8d42bb` | 1 | unit_price | `None` | `68.9` | text_where_annotator_could_not_read | needs_review | True | None | 96.0 |
| `syn_3ad39a8d42bb` | 1 | amount | `None` | `204,909.87` | text_where_annotator_could_not_read | needs_review | True | None | 92.0 |
| `syn_b3652faa39ab` | 1 | hs_code | `5838.92.90` | `5838.92 90` | separator_changed, merged_cells, incorrect_bbox | needs_review | False | None | 88.0 |
| `syn_44b2f5b9a29b` | 1 | amount | `65,022.45` | `65,02245` | separator_changed | rejected | True | None | 90.0 |
| `syn_5de67752d89d` | 1 | amount | `2,426.79` | `2426.79` | separator_changed, merged_cells, incorrect_bbox | needs_review | False | None | 82.0 |
| `syn_8e93906f88bb` | 1 | hs_code | `None` | `9863.93.14` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_8e93906f88bb` | 1 | quantity | `None` | `10` | text_where_annotator_could_not_read | needs_review | True | None | 93.0 |
| `syn_8e93906f88bb` | 1 | hs_code | `None` | `5871.65.69` | text_where_annotator_could_not_read | needs_review | False | None | 95.0 |
| `syn_8e93906f88bb` | 1 | quantity | `None` | `,872` | text_where_annotator_could_not_read | rejected | True | None | 91.0 |
| `syn_8e93906f88bb` | 1 | hs_code | `None` | `8032.18.74` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_8e93906f88bb` | 1 | quantity | `None` | `123` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_f986b16681d0` | 1 | invoice_number | `INV-2026-3237` | `INV- 2026-3237` | whitespace | needs_review | True | None | 0.0 |
| `syn_f986b16681d0` | 1 | unit_price | `80.77` | `80. 77` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 88.0 |
| `syn_f986b16681d0` | 1 | quantity | `3,602` | `3, 602` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 73.0 |
| `syn_f986b16681d0` | 1 | unit_price | `80.21` | `80. 21` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 73.0 |
| `syn_f986b16681d0` | 1 | unit_price | `67.22` | `67. 22` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_f986b16681d0` | 1 | amount | `59,086.38` | `59, 086.38` | whitespace | needs_review | True | None | 89.0 |
| `syn_f986b16681d0` | 1 | unit_price | `48.51` | `48. 51` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_f986b16681d0` | 1 | unit_price | `47.15` | `47. 15` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 95.0 |
| `syn_f986b16681d0` | 1 | total_value | `EUR 915,241.05` | `EUR 915, 241.05` | whitespace | needs_review | True | None | 84.0 |
| `syn_a9750712555e` | 1 | invoice_number | `INV-2026-3237` | `INV- 2026-3237` | whitespace | needs_review | True | None | 23.0 |
| `syn_a9750712555e` | 1 | amount | `59,086.38` | `59, 086.38` | whitespace | rejected | True | None | 68.0 |
| `syn_a9750712555e` | 1 | amount | `38,905.02` | `38, 905.02` | whitespace | rejected | True | None | 0.0 |
| `syn_a9750712555e` | 1 | amount | `38,050.05` | `38,050 .05` | whitespace | rejected | True | None | 5.0 |
| `syn_e7588cbd6282` | 1 | unit_price | `41.08` | `41 08` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_e7588cbd6282` | 1 | quantity | `5,886` | `5, 886` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_e7588cbd6282` | 1 | unit_price | `80.77` | `80 77` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_e7588cbd6282` | 1 | unit_price | `80.21` | `80 21` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 89.0 |
| `syn_e7588cbd6282` | 1 | unit_price | `67.22` | `67 22` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_e7588cbd6282` | 1 | unit_price | `48.51` | `48 51` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_e7588cbd6282` | 1 | unit_price | `47.15` | `47 15` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 93.0 |
| `syn_cdb27628777c` | 1 | unit_price | `41.08` | `41 08` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 94.0 |
| `syn_cdb27628777c` | 1 | unit_price | `80.77` | `80 77` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 85.0 |
| `syn_cdb27628777c` | 1 | quantity | `3,602` | `3, 602` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 74.0 |
| `syn_cdb27628777c` | 1 | unit_price | `80.21` | `80 21` | missing_decimal_point, merged_cells, incorrect_bbox | rejected | True | None | 74.0 |
| `syn_cdb27628777c` | 1 | unit_price | `67.22` | `67 22` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_cdb27628777c` | 1 | unit_price | `48.51` | `48 51` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_cdb27628777c` | 1 | unit_price | `47.15` | `47 15` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 95.0 |
| `syn_cdb27628777c` | 1 | total_value | `EUR 915,241.05` | `EUR 915, 241.05` | whitespace | needs_review | True | None | 91.0 |
| `syn_dd3dd6b7aa03` | 1 | invoice_number | `INV-2026-3237` | `INV- 2026-3237` | whitespace | needs_review | True | None | 0.0 |
| `syn_dd3dd6b7aa03` | 1 | unit_price | `80.77` | `80. 77` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 88.0 |
| `syn_dd3dd6b7aa03` | 1 | quantity | `3,602` | `3, 602` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 73.0 |
| `syn_dd3dd6b7aa03` | 1 | unit_price | `80.21` | `80. 21` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 73.0 |
| `syn_dd3dd6b7aa03` | 1 | unit_price | `67.22` | `67. 22` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_dd3dd6b7aa03` | 1 | amount | `59,086.38` | `59, 086.38` | whitespace | needs_review | True | None | 89.0 |
| `syn_dd3dd6b7aa03` | 1 | unit_price | `48.51` | `48. 51` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_dd3dd6b7aa03` | 1 | unit_price | `47.15` | `47. 15` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 95.0 |
| `syn_dd3dd6b7aa03` | 1 | total_value | `EUR 915,241.05` | `EUR 915, 241.05` | whitespace | needs_review | True | None | 84.0 |
| `syn_37523e31fd0c` | 1 | invoice_number | `INV-2026-3237` | `INV- 2026-3237` | whitespace | needs_review | True | None | 0.0 |
| `syn_37523e31fd0c` | 1 | unit_price | `80.77` | `80. 77` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 88.0 |
| `syn_37523e31fd0c` | 1 | quantity | `3,602` | `3, 602` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 73.0 |
| `syn_37523e31fd0c` | 1 | unit_price | `80.21` | `80. 21` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 73.0 |
| `syn_37523e31fd0c` | 1 | unit_price | `67.22` | `67. 22` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_37523e31fd0c` | 1 | amount | `59,086.38` | `59, 086.38` | whitespace | needs_review | True | None | 89.0 |
| `syn_37523e31fd0c` | 1 | unit_price | `48.51` | `48. 51` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_37523e31fd0c` | 1 | unit_price | `47.15` | `47. 15` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 95.0 |
| `syn_37523e31fd0c` | 1 | total_value | `EUR 915,241.05` | `EUR 915, 241.05` | whitespace | needs_review | True | None | 84.0 |
| `syn_2db797fbbc2d` | 1 | total_value | `EUR 915,241.05` | `EUR 915, 241.05` | whitespace | rejected | True | None | 72.0 |
| `syn_501791acee16` | 1 | unit_price | `80.77` | `80. 77` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_501791acee16` | 1 | unit_price | `80.21` | `80. 21` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_501791acee16` | 1 | unit_price | `67.22` | `67. 22` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_501791acee16` | 1 | amount | `59,086.38` | `59, 086.38` | whitespace | needs_review | True | None | 84.0 |
| `syn_501791acee16` | 1 | unit_price | `48.51` | `48. 51` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 90.0 |
| `syn_501791acee16` | 1 | unit_price | `47.15` | `47. 15` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 95.0 |
| `syn_501791acee16` | 1 | total_value | `EUR 915,241.05` | `EUR 915, 241.05` | whitespace | needs_review | True | None | 88.0 |
| `syn_449d9ad5413d` | 1 | quantity | `3,602` | `3, 602` | whitespace | rejected | True | None | 73.0 |
| `syn_449d9ad5413d` | 1 | amount | `59,086.38` | `59, 086.38` | whitespace | needs_review | True | None | 89.0 |
| `syn_449d9ad5413d` | 1 | total_value | `EUR 915,241.05` | `EUR 915, 241.05` | whitespace | needs_review | True | None | 84.0 |
| `syn_9cf7713ed3c2` | 1 | invoice_number | `INV-2026-3237` | `INV- 2026-3237` | whitespace | needs_review | True | None | 0.0 |
| `syn_9cf7713ed3c2` | 1 | amount | `None` | `14,870.` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_9cf7713ed3c2` | 1 | unit_price | `80.77` | `80. 77` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 88.0 |
| `syn_9cf7713ed3c2` | 1 | amount | `None` | `475,412` | text_where_annotator_could_not_read | accepted | True | None | 87.0 |
| `syn_9cf7713ed3c2` | 1 | quantity | `3,602` | `3, 602` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 73.0 |
| `syn_9cf7713ed3c2` | 1 | unit_price | `80.21` | `80. 21` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 73.0 |
| `syn_9cf7713ed3c2` | 1 | amount | `None` | `288, 916` | text_where_annotator_could_not_read | needs_review | True | None | 91.0 |
| `syn_9cf7713ed3c2` | 1 | unit_price | `67.22` | `67. 22` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_9cf7713ed3c2` | 1 | amount | `None` | `59, 086.` | text_where_annotator_could_not_read | rejected | True | None | 83.0 |
| `syn_9cf7713ed3c2` | 1 | unit_price | `48.51` | `48. 51` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_9cf7713ed3c2` | 1 | amount | `None` | `38,905.` | text_where_annotator_could_not_read | rejected | True | None | 95.0 |
| `syn_9cf7713ed3c2` | 1 | unit_price | `47.15` | `47. 15` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 95.0 |
| `syn_9cf7713ed3c2` | 1 | amount | `None` | `38,050.` | text_where_annotator_could_not_read | rejected | True | None | 95.0 |
| `syn_79cb5f286904` | 1 | amount | `59,086.38` | `59,686.38` | incorrect_digit | needs_review | True | None | 93.0 |
| `syn_79cb5f286904` | 1 | amount | `38,905.02` | `38, 905.062` | extra_characters | rejected | True | None | 71.0 |
| `syn_b15e54937bec` | 1 | unit_price | `38.18` | `38 18` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_b15e54937bec` | 1 | unit_price | `75.04` | `75 04` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_b15e54937bec` | 1 | unit_price | `62.96` | `62 96` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_b15e54937bec` | 1 | amount | `61,448.96` | `61, 448.96` | whitespace | needs_review | True | None | 95.0 |
| `syn_b15e54937bec` | 1 | unit_price | `29.73` | `29 73` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_b15e54937bec` | 1 | unit_price | `93.68` | `93 68` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 95.0 |
| `syn_b15e54937bec` | 1 | amount | `668,313.12` | `668, 313.12` | whitespace | needs_review | True | None | 96.0 |
| `syn_b15e54937bec` | 1 | total_value | `USD 1,349,316.75` | `USD 1,349, 316.75` | whitespace | rejected | True | None | 0.0 |
| `syn_6e17b15983a3` | 1 | invoice_number | `INV-2025-2044` | `INV- 2025-2044` | whitespace | needs_review | True | None | 87.0 |
| `syn_6e17b15983a3` | 1 | currency | `USD` | `uso` | incorrect_currency, separator_changed | rejected | True | None | 89.0 |
| `syn_6e17b15983a3` | 1 | amount | `668,313.12` | `668, 313.12` | whitespace | needs_review | True | None | 94.0 |
| `syn_632479029112` | 1 | amount | `668,313.12` | `668, 313.12` | whitespace | rejected | True | None | 76.0 |
| `syn_d1df12ca39ba` | 1 | unit_price | `38.18` | `38. 18` | whitespace | needs_review | True | None | 96.0 |
| `syn_d1df12ca39ba` | 1 | unit_price | `75.04` | `75. 04` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_d1df12ca39ba` | 1 | unit_price | `62.96` | `62. 96` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_d1df12ca39ba` | 1 | unit_price | `29.73` | `29. 73` | whitespace | needs_review | True | None | 96.0 |
| `syn_d1df12ca39ba` | 1 | unit_price | `93.68` | `93. 68` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 95.0 |
| `syn_d1df12ca39ba` | 1 | amount | `668,313.12` | `668, 313.12` | whitespace | rejected | True | None | 41.0 |
| `syn_f677182d4478` | 1 | unit_price | `38.18` | `38 18` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_f677182d4478` | 1 | unit_price | `75.04` | `75 04` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_f677182d4478` | 1 | unit_price | `62.96` | `62 96` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_f677182d4478` | 1 | amount | `61,448.96` | `61, 448.96` | whitespace | needs_review | True | None | 95.0 |
| `syn_f677182d4478` | 1 | unit_price | `29.73` | `29 73` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_f677182d4478` | 1 | unit_price | `93.68` | `93 68` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 95.0 |
| `syn_f677182d4478` | 1 | amount | `668,313.12` | `668, 313.12` | whitespace | needs_review | True | None | 96.0 |
| `syn_f677182d4478` | 1 | total_value | `USD 1,349,316.75` | `USD 1,349, 316.75` | whitespace | rejected | True | None | 0.0 |
| `syn_f1ca56f312bb` | 1 | unit_price | `38.18` | `38 18` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_f1ca56f312bb` | 1 | unit_price | `75.04` | `75 04` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_f1ca56f312bb` | 1 | unit_price | `62.96` | `62 96` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_f1ca56f312bb` | 1 | amount | `61,448.96` | `61, 448.96` | whitespace | needs_review | True | None | 95.0 |
| `syn_f1ca56f312bb` | 1 | unit_price | `29.73` | `29 73` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_f1ca56f312bb` | 1 | unit_price | `93.68` | `93 68` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 95.0 |
| `syn_f1ca56f312bb` | 1 | amount | `668,313.12` | `668, 313.12` | whitespace | needs_review | True | None | 96.0 |
| `syn_f1ca56f312bb` | 1 | total_value | `USD 1,349,316.75` | `USD 1,349, 316.75` | whitespace | rejected | True | None | 0.0 |
| `syn_c34281b15c26` | 1 | unit_price | `38.18` | `38 18` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_c34281b15c26` | 1 | unit_price | `75.04` | `75 04` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 89.0 |
| `syn_c34281b15c26` | 1 | unit_price | `62.96` | `62 96` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_c34281b15c26` | 1 | unit_price | `29.73` | `29 73` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_c34281b15c26` | 1 | unit_price | `93.68` | `93 68` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 95.0 |
| `syn_c34281b15c26` | 1 | amount | `668,313.12` | `668, 313.12` | whitespace | needs_review | True | None | 92.0 |
| `syn_c34281b15c26` | 1 | total_value | `USD 1,349,316.75` | `USD 1,349, 316.75` | whitespace | rejected | True | None | 0.0 |
| `syn_c1264d5fea52` | 1 | unit_price | `38.18` | `38 18` | missing_decimal_point | rejected | True | None | 96.0 |
| `syn_c1264d5fea52` | 1 | unit_price | `75.04` | `75 04` | missing_decimal_point, merged_cells, incorrect_bbox | rejected | True | None | 90.0 |
| `syn_c1264d5fea52` | 1 | amount | `527,231.04` | `527, 231.04` | whitespace | needs_review | True | None | 94.0 |
| `syn_c1264d5fea52` | 1 | unit_price | `62.96` | `62 96` | missing_decimal_point, merged_cells, incorrect_bbox | rejected | True | None | 90.0 |
| `syn_c1264d5fea52` | 1 | amount | `61,448.96` | `61, 448.96` | whitespace | needs_review | True | None | 94.0 |
| `syn_c1264d5fea52` | 1 | unit_price | `29.73` | `29 73` | missing_decimal_point | rejected | True | None | 95.0 |
| `syn_c1264d5fea52` | 1 | unit_price | `93.68` | `93 68` | missing_decimal_point, merged_cells, incorrect_bbox | rejected | True | None | 96.0 |
| `syn_c1264d5fea52` | 1 | amount | `668,313.12` | `668, 313.12` | whitespace | needs_review | True | None | 95.0 |
| `syn_c1264d5fea52` | 1 | total_value | `USD 1,349,316.75` | `USD 1, 349,316.75` | whitespace | rejected | True | None | 0.0 |
| `syn_aff2dedd68d8` | 1 | unit_price | `38.18` | `38 18` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_aff2dedd68d8` | 1 | unit_price | `75.04` | `75 04` | missing_decimal_point, merged_cells, incorrect_bbox | rejected | True | None | 92.0 |
| `syn_aff2dedd68d8` | 1 | quantity | `None` | `976` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_aff2dedd68d8` | 1 | unit_price | `62.96` | `62 96` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_aff2dedd68d8` | 1 | amount | `61,448.96` | `61, 448.96` | whitespace | needs_review | True | None | 95.0 |
| `syn_aff2dedd68d8` | 1 | unit_price | `29.73` | `29 73` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_aff2dedd68d8` | 1 | unit_price | `93.68` | `93 68` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_aff2dedd68d8` | 1 | amount | `668,313.12` | `668, 313.12` | whitespace | needs_review | True | None | 96.0 |
| `syn_aff2dedd68d8` | 1 | total_value | `USD 1,349,316.75` | `USD 1,349, 316.75` | whitespace | rejected | True | None | 0.0 |
| `syn_4a9546fabe33` | 1 | unit_price | `38.18` | `38 18` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_4a9546fabe33` | 1 | unit_price | `75.04` | `75 04` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_4a9546fabe33` | 1 | amount | `None` | `527, 231.0` | text_where_annotator_could_not_read | rejected | True | None | 40.0 |
| `syn_4a9546fabe33` | 1 | unit_price | `62.96` | `62 96` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_4a9546fabe33` | 1 | amount | `None` | `61, 448.96` | text_where_annotator_could_not_read | needs_review | True | None | 94.0 |
| `syn_4a9546fabe33` | 1 | unit_price | `29.73` | `29 73` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_4a9546fabe33` | 1 | amount | `None` | `84,344.01` | text_where_annotator_could_not_read | accepted | True | None | 90.0 |
| `syn_4a9546fabe33` | 1 | unit_price | `93.68` | `93 68` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 96.0 |
| `syn_4a9546fabe33` | 1 | amount | `None` | `668, 313.1` | text_where_annotator_could_not_read | needs_review | True | None | 85.0 |
| `syn_3be0c8f74e24` | 1 | amount | `84,344.01` | `84,344.61` | incorrect_digit | needs_review | True | None | 78.0 |
| `syn_23d829918dae` | 1 | amount | `76,437.00` | `76, 437.00` | whitespace | needs_review | True | None | 85.0 |
| `syn_23d829918dae` | 1 | amount | `550,246.70` | `550, 246.70` | whitespace | needs_review | True | None | 91.0 |
| `syn_23d829918dae` | 1 | quantity | `6,879` | `6, 879` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 86.0 |
| `syn_23d829918dae` | 1 | total_value | `AED 1,273,687.94` | `AED 1, 273,687.94` | whitespace | rejected | True | None | 0.0 |
| `syn_74262c393311` | 1 | invoice_number | `INV-2025-9492` | `INV- 2025-9492` | whitespace | needs_review | True | None | 12.0 |
| `syn_74262c393311` | 1 | amount | `76,437.00` | `76, 437.00` | whitespace | rejected | True | None | 58.0 |
| `syn_dbdedfa1c565` | 1 | amount | `550,246.70` | `550, 246.70` | whitespace | needs_review | True | None | 83.0 |
| `syn_b0b87ba662aa` | 1 | amount | `550,246.70` | `550, 246.70` | whitespace | needs_review | True | None | 94.0 |
| `syn_84261609576b` | 1 | amount | `76,437.00` | `76, 437.00` | whitespace | needs_review | True | None | 85.0 |
| `syn_84261609576b` | 1 | amount | `550,246.70` | `550, 246.70` | whitespace | needs_review | True | None | 91.0 |
| `syn_84261609576b` | 1 | quantity | `6,879` | `6, 879` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 86.0 |
| `syn_84261609576b` | 1 | total_value | `AED 1,273,687.94` | `AED 1, 273,687.94` | whitespace | rejected | True | None | 0.0 |
| `syn_a41e5d65d79c` | 1 | amount | `76,437.00` | `76, 437.00` | whitespace | needs_review | True | None | 85.0 |
| `syn_a41e5d65d79c` | 1 | amount | `550,246.70` | `550, 246.70` | whitespace | needs_review | True | None | 91.0 |
| `syn_a41e5d65d79c` | 1 | quantity | `6,879` | `6, 879` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 86.0 |
| `syn_a41e5d65d79c` | 1 | total_value | `AED 1,273,687.94` | `AED 1, 273,687.94` | whitespace | rejected | True | None | 0.0 |
| `syn_09e0c9680c69` | 1 | amount | `76,437.00` | `76, 437.00` | whitespace | needs_review | True | None | 84.0 |
| `syn_09e0c9680c69` | 1 | amount | `550,246.70` | `550, 246.70` | whitespace | needs_review | True | None | 85.0 |
| `syn_62d6ee487df8` | 1 | amount | `76,437.00` | `76, 437.00` | whitespace | needs_review | True | None | 92.0 |
| `syn_62d6ee487df8` | 1 | amount | `550,246.70` | `550, 246.70` | whitespace | needs_review | True | None | 86.0 |
| `syn_62d6ee487df8` | 1 | total_value | `AED 1,273,687.94` | `AED 1, 273,687.94` | whitespace | rejected | True | None | 0.0 |
| `syn_4d10f15e60aa` | 1 | amount | `None` | `{ 490,728.78` | text_where_annotator_could_not_read | rejected | True | None | 52.0 |
| `syn_4d10f15e60aa` | 1 | amount | `None` | `[| RECEIVED` | text_where_annotator_could_not_read | rejected | True | None | 63.0 |
| `syn_4d10f15e60aa` | 1 | quantity | `6,879` | `6, 879` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 86.0 |
| `syn_4d10f15e60aa` | 1 | amount | `87,554.25` | `PE 25` | missing_decimal_point, missing_characters, incorrect_character | rejected | True | None | 18.0 |
| `syn_6aa547c00c00` | 1 | amount | `None` | `490, 728` | text_where_annotator_could_not_read | needs_review | True | None | 92.0 |
| `syn_6aa547c00c00` | 1 | amount | `None` | `76,437.` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_6aa547c00c00` | 1 | amount | `None` | `550,246` | text_where_annotator_could_not_read | accepted | True | None | 91.0 |
| `syn_6aa547c00c00` | 1 | amount | `None` | `68,721.` | text_where_annotator_could_not_read | rejected | True | None | 95.0 |
| `syn_6aa547c00c00` | 1 | amount | `None` | `87,554.` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_6aa547c00c00` | 1 | total_value | `AED 1,273,687.94` | `AED 1, 273,687.94` | whitespace | rejected | True | None | 0.0 |
| `syn_a456b304d8ae` | 1 | quantity | `5,994` | `5, 994` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 86.0 |
| `syn_a456b304d8ae` | 1 | amount | `76,437.00` | `76, 437.00` | whitespace | rejected | True | None | 70.0 |
| `syn_2fc89d98ad9c` | 1 | quantity | `9,256` | `9, 256` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 89.0 |
| `syn_92c04a9ef7fe` | 1 | invoice_number | `INV-2026-6896` | `INV- 2026-6896` | whitespace | needs_review | True | None | 6.0 |
| `syn_92c04a9ef7fe` | 1 | quantity | `9,256` | `9, 256` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 82.0 |
| `syn_92c04a9ef7fe` | 1 | net_weight | `53,439.96` | `53, 439.96` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 93.0 |
| `syn_92c04a9ef7fe` | 1 | net_weight | `70,744.01` | `760,744.01` | extra_characters, merged_cells, incorrect_bbox | needs_review | False | None | 66.0 |
| `syn_c1066592b88b` | 1 | invoice_number | `INV-2026-6896` | `INV- 2026-6896` | whitespace | needs_review | True | None | 0.0 |
| `syn_c1066592b88b` | 1 | quantity | `9,256` | `9, 256` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 72.0 |
| `syn_c1066592b88b` | 1 | gross_weight | `67,880.37` | `67, 880.37` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 94.0 |
| `syn_b9357d3b4700` | 1 | quantity | `9,256` | `9, 256` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 89.0 |
| `syn_540e2bb845da` | 1 | quantity | `9,256` | `9, 256` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 89.0 |
| `syn_fbca2e5b28b3` | 1 | gross_weight | `67,880.37` | `67, 880.37` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 82.0 |
| `syn_7e3247cbc560` | 1 | quantity | `9,256` | `9, 256` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 89.0 |
| `syn_7e3247cbc560` | 1 | gross_weight | `None` | `62,852.19 67, 880.37,` | text_where_annotator_could_not_read | rejected | True | None | 84.0 |
| `syn_7e3247cbc560` | 1 | gross_weight | `None` | `53,439.96 57,715.` | text_where_annotator_could_not_read | rejected | True | None | 91.0 |
| `syn_7e3247cbc560` | 1 | gross_weight | `None` | `2,003.` | text_where_annotator_could_not_read | rejected | True | None | 95.0 |
| `syn_7e3247cbc560` | 1 | gross_weight | `None` | `70,744.01 76, 403.` | text_where_annotator_could_not_read | rejected | True | None | 89.0 |
| `syn_d6268775cef6` | 1 | quantity | `9,256` | `9, 256` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 89.0 |
| `syn_d6268775cef6` | 1 | gross_weight | `None` | `62,852.19 67` | text_where_annotator_could_not_read | rejected | True | None | 95.0 |
| `syn_d6268775cef6` | 1 | gross_weight | `None` | `53,439.96 57` | text_where_annotator_could_not_read | rejected | True | None | 91.0 |
| `syn_d6268775cef6` | 1 | gross_weight | `None` | `2,` | text_where_annotator_could_not_read | rejected | True | None | 95.0 |
| `syn_d6268775cef6` | 1 | gross_weight | `None` | `70,744.01 76` | text_where_annotator_could_not_read | rejected | True | None | 95.0 |
| `syn_23809697d260` | 1 | net_weight | `70,744.01` | `76,744.01` | incorrect_digit, merged_cells, incorrect_bbox | needs_review | False | None | 80.0 |
| `syn_769ec932d954` | 1 | gross_weight | `147,887.43` | `147, 887.43` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_4e8315d5ac66` | 1 | net_weight | `2,352.35` | `2, 352.35` | whitespace | rejected | True | None | 0.0 |
| `syn_d2d39dd7df39` | 1 | cbm | `7.27` | `ASP` | incorrect_currency, missing_decimal_point, missing_characters, incorrect_character | rejected | True | None | 45.0 |
| `syn_a32784715cb1` | 1 | gross_weight | `None` | `2,5` | text_where_annotator_could_not_read | needs_review | True | None | 96.0 |
| `syn_a32784715cb1` | 1 | net_weight | `136,932.81` | `136,932.81 147` | extra_characters, merged_cells | rejected | True | None | 91.0 |
| `syn_a32784715cb1` | 1 | gross_weight | `None` | `136,932.81 147` | text_where_annotator_could_not_read | rejected | True | None | 91.0 |
| `syn_a32784715cb1` | 1 | gross_weight | `None` | `4,9` | text_where_annotator_could_not_read | needs_review | True | None | 95.0 |
| `syn_512493c97fb1` | 1 | quantity | `9,232` | `9, 232` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 89.0 |
| `syn_512493c97fb1` | 1 | gross_weight | `19,846.22` | `19, 846.22` | whitespace | rejected | True | None | 74.0 |
| `syn_ebe5761f73df` | 1 | invoice_number | `INV-2026-1663` | `INV- 2026-1663` | whitespace | needs_review | True | None | 0.0 |
| `syn_ebe5761f73df` | 1 | net_weight | `65,889.66` | `65, 889.66` | whitespace | needs_review | True | None | 87.0 |
| `syn_ebe5761f73df` | 1 | gross_weight | `19,846.22` | `19, 846.22` | whitespace | rejected | True | None | 72.0 |
| `syn_646872f2f55b` | 1 | net_weight | `65,889.66` | `65, 889.66` | whitespace | needs_review | True | None | 95.0 |
| `syn_646872f2f55b` | 1 | net_weight | `132,681.43` | `132, 681.43` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 0.0 |
| `syn_646872f2f55b` | 1 | gross_weight | `143,295.94` | `143, 295.94` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 0.0 |
| `syn_7d5a5014ebb5` | 1 | quantity | `9,232` | `9, 232` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 77.0 |
| `syn_7d5a5014ebb5` | 1 | net_weight | `132,681.43` | `132, 681.43` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 70.0 |
| `syn_f7b086fc3433` | 1 | quantity | `9,232` | `9, 232` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 89.0 |
| `syn_f7b086fc3433` | 1 | gross_weight | `19,846.22` | `19, 846.22` | whitespace | rejected | True | None | 74.0 |
| `syn_1767412072a5` | 1 | quantity | `9,232` | `9, 232` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 89.0 |
| `syn_1767412072a5` | 1 | gross_weight | `19,846.22` | `19, 846.22` | whitespace | rejected | True | None | 74.0 |
| `syn_7f9d96212cf0` | 1 | quantity | `9,232` | `9, 232` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_2e3eae955a29` | 1 | cbm | `12.11` | `745d ka` | missing_decimal_point, extra_characters, incorrect_digit, incorrect_character | rejected | True | None | 9.0 |
| `syn_2e3eae955a29` | 1 | quantity | `9,232` | `9, 232` | whitespace, merged_cells, incorrect_bbox | rejected | True | None | 66.0 |
| `syn_9c96fa705b37` | 1 | gross_weight | `None` | `71,160.83` | text_where_annotator_could_not_read | needs_review | False | None | 90.0 |
| `syn_9c96fa705b37` | 1 | net_weight | `None` | `{ 7,687.18` | text_where_annotator_could_not_read | rejected | True | None | 50.0 |
| `syn_9c96fa705b37` | 1 | gross_weight | `None` | `8, 302.15` | text_where_annotator_could_not_read | rejected | True | None | 23.0 |
| `syn_9c96fa705b37` | 1 | quantity | `9,232` | `9, 232` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 89.0 |
| `syn_9c96fa705b37` | 1 | gross_weight | `None` | `943,295.94 14.70` | text_where_annotator_could_not_read | rejected | True | None | 23.0 |
| `syn_9c96fa705b37` | 1 | gross_weight | `None` | `19, 846.22` | text_where_annotator_could_not_read | rejected | True | None | 76.0 |
| `syn_9c96fa705b37` | 1 | gross_weight | `None` | `271.30` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_9c96fa705b37` | 1 | net_weight | `72,558.81` | `72, 886-81` | incorrect_character, incorrect_digit, extra_characters, incorrect_bbox | rejected | True | None | 68.0 |
| `syn_f1431d8e2d84` | 1 | gross_weight | `None` | `71,` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_f1431d8e2d84` | 1 | gross_weight | `None` | `8,3` | text_where_annotator_could_not_read | needs_review | True | None | 90.0 |
| `syn_f1431d8e2d84` | 1 | quantity | `9,232` | `9, 232` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 89.0 |
| `syn_f1431d8e2d84` | 1 | net_weight | `132,681.43` | `132,681.43 143` | extra_characters, merged_cells | rejected | True | None | 88.0 |
| `syn_f1431d8e2d84` | 1 | gross_weight | `None` | `132,681.43 143` | text_where_annotator_could_not_read | rejected | True | None | 88.0 |
| `syn_f1431d8e2d84` | 1 | gross_weight | `None` | `19,` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_f1431d8e2d84` | 1 | gross_weight | `None` | `271` | text_where_annotator_could_not_read | needs_review | True | None | 96.0 |
| `syn_f1431d8e2d84` | 1 | gross_weight | `None` | `78,` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_2c8b72d7315c` | 1 | net_weight | `65,889.66` | `65, 889.66` | whitespace | needs_review | True | None | 81.0 |
| `syn_2c8b72d7315c` | 1 | cbm | `10.84` | `19.84` | incorrect_digit | needs_review | False | None | 68.0 |
| `syn_26f82b640829` | 1 | gross_weight | `36,073.16` | `36,673.16` | incorrect_digit | needs_review | False | None | 72.0 |
| `syn_ae70429ff3d9` | 1 | gross_weight | `154,269.48` | `154, 269.48` | whitespace, merged_cells | needs_review | True | None | 95.0 |
| `syn_49322a828842` | 2 | gross_weight | `None` | `TOTAL GROS RECENVED197) 540.11 kg` | text_where_annotator_could_not_read | rejected | True | None | 0.0 |
| `syn_49322a828842` | 2 | cbm | `None` | `VOLUME: 47\40` | text_where_annotator_could_not_read | rejected | True | None | 79.0 |
| `syn_b5c0ecc35f17` | 1 | gross_weight | `36,073.16` | `36,673.16` | incorrect_digit | needs_review | False | None | 62.0 |
| `syn_3ced3354a106` | 1 | container_number | `OOLU7135181` | `O0LU7135181` | confused_characters | needs_review | True | None | 72.0 |
| `syn_3ad3082500c7` | 1 | shipped_on_board_date | `6 Dec 2025` | `6 Dec 2625` | incorrect_digit, incorrect_date | needs_review | False | None | 88.0 |
| `syn_3ad3082500c7` | 1 | container_number | `OOLU7135181` | `00LU7135181` | confused_characters | needs_review | True | None | 86.0 |
| `syn_8a69032f8435` | 1 | container_number | `OOLU7135181` | `00LU7135181` | confused_characters | needs_review | True | None | 83.0 |
| `syn_5f5468044f3c` | 1 | container_number | `OOLU7135181` | `00LU7135181` | confused_characters | needs_review | True | None | 84.0 |
| `syn_2e48ad018128` | 1 | container_number | `OOLU7135181` | `O0LU7135181` | confused_characters | needs_review | True | None | 72.0 |
| `syn_b87265d81d51` | 1 | container_number | `OOLU7135181` | `O0LU7135181` | confused_characters | needs_review | True | None | 72.0 |
| `syn_a1ba58a41f6e` | 1 | container_number | `OOLU7135181` | `O0LU7135181` | confused_characters | needs_review | True | None | 52.0 |
| `syn_a131110a1a10` | 1 | container_number | `OOLU7135181` | `O0LU7135181` | confused_characters | needs_review | True | None | 72.0 |
| `syn_a131110a1a10` | 2 | gross_weight | `None` | `IGHT: 7,632.53 kg` | text_where_annotator_could_not_read | rejected | True | None | 92.0 |
| `syn_a131110a1a10` | 2 | cbm | `None` | `VRECEIVED. 40` | text_where_annotator_could_not_read | rejected | True | None | 86.0 |
| `syn_3b32a6a7d029` | 1 | container_number | `OOLU7135181` | `O0LU7135181` | confused_characters | needs_review | True | None | 72.0 |
| `syn_00cff5274668` | 1 | container_number | `OOLU7135181` | `00LU7135181` | confused_characters | needs_review | True | None | 90.0 |
| `syn_c4392b70bf93` | 1 | gross_weight | `10,095.03` | `10,095.63` | incorrect_digit | needs_review | False | None | 68.0 |
| `syn_514f75e5885b` | 1 | gross_weight | `10,095.03` | `10, 095.03` | whitespace | rejected | True | None | 72.0 |
| `syn_0f5000ca6260` | 1 | cbm | `22.12` | `22:12` | missing_decimal_point | rejected | True | None | 42.0 |
| `syn_922d1bf379a6` | 1 | cbm | `22.12` | `22:12` | missing_decimal_point | rejected | True | None | 37.0 |
| `syn_922d1bf379a6` | 1 | gross_weight | `10,095.03` | `10, 095.03` | whitespace | rejected | True | None | 15.0 |
| `syn_922d1bf379a6` | 1 | cbm | `22.21` | `22221` | missing_decimal_point, incorrect_character, merged_cells, incorrect_bbox | needs_review | True | None | 41.0 |
| `syn_59d471705392` | 1 | hs_code | `9167.56.70` | `9167.56.76` | incorrect_digit, merged_cells | needs_review | False | None | 59.0 |
| `syn_59d471705392` | 1 | amount | `17,503.92` | `17,563.92` | incorrect_digit | needs_review | True | None | 75.0 |
| `syn_80fb83902fdf` | 1 | amount | `653,562.91` | `653, 562.91` | whitespace | rejected | True | None | 72.0 |
| `syn_756144c3525a` | 1 | amount | `None` | `\27,503.92 J` | text_where_annotator_could_not_read | rejected | True | None | 81.0 |
| `syn_c326e494d58c` | 1 | hs_code | `9167.56.70` | `9167.56.76` | incorrect_digit, merged_cells | needs_review | False | None | 68.0 |
| `syn_c326e494d58c` | 1 | amount | `17,503.92` | `17,563.92` | incorrect_digit | needs_review | True | None | 75.0 |
| `syn_57a678dfbfbb` | 1 | hs_code | `1397.85.62` | `1397.85 62` | separator_changed, merged_cells, incorrect_bbox | accepted | True | None | 89.0 |
| `syn_57a678dfbfbb` | 1 | hs_code | `1410.82.55` | `1410.82 55` | separator_changed, merged_cells, incorrect_bbox | accepted | True | None | 89.0 |
| `syn_57a678dfbfbb` | 1 | hs_code | `2727.68.74` | `2727.68 74` | separator_changed, merged_cells | accepted | True | None | 95.0 |
| `syn_57a678dfbfbb` | 1 | hs_code | `8701.80.66` | `8701.80 66` | separator_changed, merged_cells | accepted | True | None | 95.0 |
| `syn_57a678dfbfbb` | 1 | hs_code | `1772.87.55` | `1772.87 55` | separator_changed, merged_cells | accepted | True | None | 93.0 |
| `syn_62f986a6375e` | 1 | hs_code | `1397.85.62` | `1397.85 62` | separator_changed, merged_cells, incorrect_bbox | accepted | True | None | 91.0 |
| `syn_62f986a6375e` | 1 | unit_price | `39.66` | `39. 66` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_62f986a6375e` | 1 | hs_code | `1410.82.55` | `1410.82 55` | separator_changed, merged_cells, incorrect_bbox | accepted | True | None | 94.0 |
| `syn_62f986a6375e` | 1 | unit_price | `75.12` | `75. 12` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 94.0 |
| `syn_62f986a6375e` | 1 | hs_code | `2727.68.74` | `2727.68 74` | separator_changed, merged_cells | accepted | True | None | 95.0 |
| `syn_62f986a6375e` | 1 | unit_price | `93.04` | `93. 04` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_62f986a6375e` | 1 | hs_code | `8701.80.66` | `8701.80 66` | separator_changed, merged_cells | accepted | True | None | 96.0 |
| `syn_62f986a6375e` | 1 | unit_price | `85.64` | `85. 64` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 96.0 |
| `syn_62f986a6375e` | 1 | hs_code | `1772.87.55` | `1772.87 55` | separator_changed, merged_cells | accepted | True | None | 96.0 |
| `syn_62f986a6375e` | 1 | unit_price | `93.11` | `93. 11` | whitespace, merged_cells, incorrect_bbox | needs_review | True | None | 91.0 |
| `syn_a75df8b7c5ec` | 1 | hs_code | `1397.85.62` | `1397.85 62` | separator_changed, merged_cells, incorrect_bbox | accepted | True | None | 91.0 |
| `syn_a75df8b7c5ec` | 1 | hs_code | `1410.82.55` | `1410.82 55` | separator_changed, merged_cells, incorrect_bbox | accepted | True | None | 93.0 |
| `syn_a75df8b7c5ec` | 1 | hs_code | `2727.68.74` | `2727.68 74` | separator_changed, merged_cells | accepted | True | None | 95.0 |
| `syn_a75df8b7c5ec` | 1 | hs_code | `8701.80.66` | `8701.80 66` | separator_changed, merged_cells | accepted | True | None | 96.0 |
| `syn_a75df8b7c5ec` | 1 | hs_code | `1772.87.55` | `1772.87 55` | separator_changed, merged_cells | accepted | True | None | 95.0 |
| `syn_a4e76f367e50` | 1 | hs_code | `1397.85.62` | `1397.85 62` | separator_changed, merged_cells, incorrect_bbox | accepted | True | None | 89.0 |
| `syn_a4e76f367e50` | 1 | hs_code | `1410.82.55` | `1410.82 55` | separator_changed, merged_cells, incorrect_bbox | accepted | True | None | 89.0 |
| `syn_a4e76f367e50` | 1 | hs_code | `2727.68.74` | `2727.68 74` | separator_changed, merged_cells | accepted | True | None | 95.0 |
| `syn_a4e76f367e50` | 1 | hs_code | `8701.80.66` | `8701.80 66` | separator_changed, merged_cells | accepted | True | None | 95.0 |
| `syn_a4e76f367e50` | 1 | hs_code | `1772.87.55` | `1772.87 55` | separator_changed, merged_cells | accepted | True | None | 93.0 |
| `syn_fdcedef09ed5` | 1 | hs_code | `1397.85.62` | `1397.85 62` | separator_changed, merged_cells, incorrect_bbox | accepted | True | None | 89.0 |
| `syn_fdcedef09ed5` | 1 | hs_code | `1410.82.55` | `1410.82 55` | separator_changed, merged_cells, incorrect_bbox | accepted | True | None | 89.0 |
| `syn_fdcedef09ed5` | 1 | hs_code | `2727.68.74` | `2727.68 74` | separator_changed, merged_cells | accepted | True | None | 95.0 |
| `syn_fdcedef09ed5` | 1 | hs_code | `8701.80.66` | `8701.80 66` | separator_changed, merged_cells | accepted | True | None | 95.0 |
| `syn_fdcedef09ed5` | 1 | hs_code | `1772.87.55` | `1772.87 55` | separator_changed, merged_cells | accepted | True | None | 93.0 |
| `syn_b46f04f8214b` | 1 | hs_code | `1397.85.62` | `1397.85 62` | separator_changed, merged_cells, incorrect_bbox | accepted | True | None | 93.0 |
| `syn_b46f04f8214b` | 1 | hs_code | `1410.82.55` | `1410.82 55` | separator_changed, merged_cells, incorrect_bbox | needs_review | False | None | 76.0 |
| `syn_b46f04f8214b` | 1 | unit_price | `75.12` | `15.12` | incorrect_digit, merged_cells, incorrect_bbox | needs_review | True | None | 76.0 |
| `syn_b46f04f8214b` | 1 | hs_code | `2727.68.74` | `2727.68 74` | separator_changed, merged_cells | accepted | True | None | 95.0 |
| `syn_b46f04f8214b` | 1 | hs_code | `8701.80.66` | `8701.80 66` | separator_changed, merged_cells | accepted | True | None | 96.0 |
| `syn_b46f04f8214b` | 1 | hs_code | `1772.87.55` | `1772.87 55` | separator_changed, merged_cells | accepted | True | None | 96.0 |
| `syn_666ca70babfb` | 1 | hs_code | `1397.85.62` | `1397 .85 62` | separator_changed, merged_cells, incorrect_bbox | needs_review | False | None | 84.0 |
| `syn_666ca70babfb` | 1 | hs_code | `1410.82.55` | `1410 .82 55` | separator_changed, merged_cells, incorrect_bbox | needs_review | False | None | 35.0 |
| `syn_666ca70babfb` | 1 | unit_price | `75.12` | `5012` | missing_decimal_point, missing_characters, incorrect_character, merged_cells, incorrect_bbox | needs_review | True | None | 35.0 |
| `syn_666ca70babfb` | 1 | amount | `593,973.84` | `593, 973.84` | whitespace | rejected | True | None | 9.0 |
| `syn_666ca70babfb` | 1 | hs_code | `2727.68.74` | `2727 .68 74` | separator_changed, merged_cells | needs_review | False | None | 88.0 |
| `syn_666ca70babfb` | 1 | hs_code | `8701.80.66` | `8701 .80 66` | separator_changed, merged_cells | needs_review | False | None | 86.0 |
| `syn_666ca70babfb` | 1 | hs_code | `1772.87.55` | `1772 .87 55` | separator_changed, merged_cells | needs_review | False | None | 90.0 |
| `syn_2c1f1f6cc74f` | 1 | hs_code | `1397.85.62` | `1397.85 62` | separator_changed, merged_cells, incorrect_bbox | accepted | True | None | 89.0 |
| `syn_2c1f1f6cc74f` | 1 | hs_code | `1410.82.55` | `1410.82 55` | separator_changed, merged_cells, incorrect_bbox | accepted | True | None | 89.0 |
| `syn_2c1f1f6cc74f` | 1 | hs_code | `2727.68.74` | `2727.68 74` | separator_changed, merged_cells | accepted | True | None | 95.0 |
| `syn_2c1f1f6cc74f` | 1 | hs_code | `8701.80.66` | `8701.80 66` | separator_changed, merged_cells | accepted | True | None | 95.0 |
| `syn_2c1f1f6cc74f` | 1 | hs_code | `1772.87.55` | `1772.87 55` | separator_changed, merged_cells | accepted | True | None | 93.0 |
| `syn_62e1f075bf85` | 1 | hs_code | `1397.85.62` | `1397.85 62` | separator_changed, merged_cells, incorrect_bbox | accepted | True | None | 89.0 |
| `syn_62e1f075bf85` | 1 | hs_code | `1410.82.55` | `1410.82 55` | separator_changed, merged_cells, incorrect_bbox | accepted | True | None | 89.0 |
| `syn_62e1f075bf85` | 1 | hs_code | `2727.68.74` | `2727.68 74` | separator_changed, merged_cells | accepted | True | None | 95.0 |
| `syn_62e1f075bf85` | 1 | hs_code | `8701.80.66` | `8701.80 66` | separator_changed, merged_cells | accepted | True | None | 95.0 |
| `syn_62e1f075bf85` | 1 | hs_code | `1772.87.55` | `1772.87 55` | separator_changed, merged_cells | accepted | True | None | 93.0 |
| `syn_ba327d9596d1` | 1 | amount | `81,104.70` | `81,104.76` | incorrect_digit | needs_review | True | None | 59.0 |
| `syn_ba327d9596d1` | 1 | hs_code | `8701.80.66` | `8761.80.66` | incorrect_digit, merged_cells | needs_review | False | None | 67.0 |
| `syn_5fb2edfeb08d` | 1 | amount | `97,240.04` | `97, 240.04` | whitespace | rejected | True | None | 29.0 |
| `syn_5fb2edfeb08d` | 1 | total_value | `USD 481,735.90` | `USD 481, 735.90` | whitespace | rejected | True | None | 59.0 |
| `syn_d45aea06ad1e` | 1 | currency | `USD` | `uso` | incorrect_currency, separator_changed | rejected | True | None | 89.0 |
| `syn_d45aea06ad1e` | 1 | amount | `315,508.68` | `315, 508.68` | whitespace | rejected | True | None | 52.0 |
| `syn_d45aea06ad1e` | 1 | total_value | `USD 481,735.90` | `USO 481,735.90` | incorrect_currency, separator_changed | rejected | True | None | 89.0 |
| `syn_b89c15504007` | 1 | total_value | `USD 481,735.90` | `USD 481, 735.90` | whitespace | needs_review | True | None | 85.0 |
| `syn_0224ac2d4748` | 1 | amount | `97,240.04` | `97, 240.04` | whitespace | rejected | True | None | 29.0 |
| `syn_0224ac2d4748` | 1 | total_value | `USD 481,735.90` | `USD 481, 735.90` | whitespace | rejected | True | None | 59.0 |
| `syn_ac36d0b4d9c8` | 1 | amount | `97,240.04` | `97, 240.04` | whitespace | rejected | True | None | 29.0 |
| `syn_ac36d0b4d9c8` | 1 | total_value | `USD 481,735.90` | `USD 481, 735.90` | whitespace | rejected | True | None | 59.0 |
| `syn_6cbf94376ca3` | 1 | amount | `315,508.68` | `315, 508.68` | whitespace | rejected | True | None | 65.0 |
| `syn_b16c567408c7` | 1 | amount | `97,240.04` | `97, 240.04` | whitespace | rejected | True | None | 74.0 |
| `syn_b16c567408c7` | 1 | total_value | `USD 481,735.90` | `USD 481, 735.90` | whitespace | rejected | True | None | 57.0 |
| `syn_fa0d6cf882c1` | 1 | amount | `315,508.68` | `315, 508.68` | whitespace | needs_review | True | None | 89.0 |
| `syn_fa0d6cf882c1` | 1 | total_value | `USD 481,735.90` | `USD 481, 735.90` | whitespace | needs_review | True | None | 88.0 |
| `syn_436f8a7d7067` | 1 | total_value | `USD 481,735.90` | `USD 481, 735.90` | whitespace | rejected | True | None | 59.0 |
| `syn_648ca655b292` | 1 | invoice_number | `INV-2025-3266` | `INV-2025- 3266` | whitespace | needs_review | True | None | 76.0 |
| `syn_648ca655b292` | 1 | quantity | `617` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_648ca655b292` | 1 | amount | `38,272.51` | `382725]` | missing_decimal_point, incorrect_character | rejected | True | None | 69.0 |
| `syn_648ca655b292` | 1 | quantity | `132` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_648ca655b292` | 1 | unit_price | `88.11` | `san` | missing_decimal_point, missing_characters, incorrect_character | rejected | True | None | 50.0 |
| `syn_648ca655b292` | 1 | amount | `11,630.52` | `1163052` | missing_decimal_point | needs_review | False | None | 47.0 |
| `syn_648ca655b292` | 1 | quantity | `5,172` | `None` | missing_value | missing | False | None | None |
| `syn_648ca655b292` | 1 | quantity | `61` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_648ca655b292` | 1 | unit_price | `8.22` | `822` | missing_decimal_point | needs_review | False | None | 92.0 |
| `syn_648ca655b292` | 1 | amount | `501.42` | `SOLA2` | missing_decimal_point, missing_characters, incorrect_character | rejected | True | None | 87.0 |
| `syn_648ca655b292` | 1 | unit_price | `3.31` | `11` | missing_decimal_point, missing_characters, incorrect_digit | needs_review | True | None | 15.0 |
| `syn_648ca655b292` | 1 | amount | `25,635.95` | `23659` | missing_decimal_point, missing_characters, incorrect_character | needs_review | True | None | 58.0 |
| `syn_4fa763e69936` | 1 | quantity | `None` | `5,172` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_4fa763e69936` | 1 | quantity | `None` | `7,745` | text_where_annotator_could_not_read | needs_review | False | None | 88.0 |
| `syn_f7b348633f45` | 1 | amount | `38,272.51` | `3827251` | missing_decimal_point | needs_review | True | None | 59.0 |
| `syn_f7b348633f45` | 1 | quantity | `132` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_f7b348633f45` | 1 | unit_price | `8.22` | `822` | missing_decimal_point | needs_review | True | None | 84.0 |
| `syn_f7b348633f45` | 1 | unit_price | `3.31` | `331` | missing_decimal_point | needs_review | True | None | 88.0 |
| `syn_8fd0161afd99` | 1 | invoice_number | `INV-2025-2028` | `INV-2025 2028` | separator_changed | rejected | True | None | 88.0 |
| `syn_8fd0161afd99` | 1 | currency | `USD` | `None` | missing_value | missing | False | None | None |
| `syn_8fd0161afd99` | 1 | quantity | `191` | `m` | missing_characters, incorrect_character, merged_cells, incorrect_bbox | rejected | True | None | 70.0 |
| `syn_8fd0161afd99` | 1 | unit_price | `36.12` | `%2` | missing_decimal_point, missing_characters, incorrect_character | rejected | True | None | 39.0 |
| `syn_8fd0161afd99` | 1 | amount | `6,898.92` | `687872` | missing_decimal_point, incorrect_digit | needs_review | False | None | 28.0 |
| `syn_8fd0161afd99` | 1 | quantity | `309` | `39` | missing_characters, merged_cells, incorrect_bbox | needs_review | False | None | 65.0 |
| `syn_8fd0161afd99` | 1 | unit_price | `54.16` | `SA` | missing_decimal_point, missing_characters, incorrect_character | rejected | True | None | 52.0 |
| `syn_8fd0161afd99` | 1 | amount | `77,522.04` | `7152204` | missing_decimal_point, missing_characters, incorrect_character | needs_review | True | None | 75.0 |
| `syn_06cd82c1545b` | 1 | quantity | `309` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_1bd6fcdc27c8` | 1 | unit_price | `None` | `36.` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_1bd6fcdc27c8` | 1 | amount | `None` | `6,898.92` | text_where_annotator_could_not_read | needs_review | False | None | 91.0 |
| `syn_1bd6fcdc27c8` | 1 | unit_price | `None` | `54.1` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_1bd6fcdc27c8` | 1 | amount | `None` | `REGEIVED` | text_where_annotator_could_not_read | rejected | True | None | 85.0 |
| `syn_1bd6fcdc27c8` | 1 | unit_price | `None` | `86.04` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_1bd6fcdc27c8` | 1 | amount | `None` | `77,522.04` | text_where_annotator_could_not_read | needs_review | False | None | 92.0 |
| `syn_90fb8c813129` | 1 | invoice_number | `INV-2026-8896` | `INV 2026 88%` | incorrect_character, missing_characters | rejected | True | None | 34.0 |
| `syn_90fb8c813129` | 1 | currency | `AED` | `None` | missing_value | missing | False | None | None |
| `syn_90fb8c813129` | 1 | quantity | `997` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_90fb8c813129` | 1 | unit_price | `67.50` | `6750` | missing_decimal_point | needs_review | False | None | 92.0 |
| `syn_90fb8c813129` | 1 | amount | `67,297.50` | `67297750` | missing_decimal_point, incorrect_character | needs_review | False | None | 69.0 |
| `syn_90fb8c813129` | 1 | quantity | `926` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_90fb8c813129` | 1 | unit_price | `74.44` | `7444` | missing_decimal_point | needs_review | False | None | 90.0 |
| `syn_90fb8c813129` | 1 | amount | `68,931.44` | `68,93L44` | missing_characters, incorrect_character | rejected | True | None | 43.0 |
| `syn_90fb8c813129` | 1 | unit_price | `80.33` | `8033` | missing_decimal_point | needs_review | True | None | 86.0 |
| `syn_90fb8c813129` | 1 | quantity | `9,387` | `9387` | missing_decimal_point | needs_review | False | None | 82.0 |
| `syn_90fb8c813129` | 1 | unit_price | `69.38` | `6938` | missing_decimal_point | needs_review | False | None | 71.0 |
| `syn_90fb8c813129` | 1 | amount | `651,270.06` | `65127006` | missing_decimal_point | needs_review | False | None | 91.0 |
| `syn_90fb8c813129` | 1 | quantity | `131` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_90fb8c813129` | 1 | unit_price | `74.50` | `7450` | missing_decimal_point | needs_review | False | None | 95.0 |
| `syn_90fb8c813129` | 1 | unit_price | `4.10` | `410` | missing_decimal_point | needs_review | False | None | 77.0 |
| `syn_90fb8c813129` | 1 | amount | `2,259.10` | `225910` | missing_decimal_point | needs_review | False | None | 92.0 |
| `syn_2ed8ac2b7b9d` | 1 | amount | `651,270.06` | `651270.06` | separator_changed | needs_review | False | None | 91.0 |
| `syn_48ae6f08639e` | 1 | amount | `68,931.44` | `68,93144` | separator_changed | rejected | True | None | 88.0 |
| `syn_674189bcbc7a` | 1 | unit_price | `None` | `67.5` | text_where_annotator_could_not_read | needs_review | True | None | 89.0 |
| `syn_674189bcbc7a` | 1 | amount | `None` | `67,297.50` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_674189bcbc7a` | 1 | unit_price | `None` | `74.` | text_where_annotator_could_not_read | rejected | True | None | 93.0 |
| `syn_674189bcbc7a` | 1 | unit_price | `None` | `80.` | text_where_annotator_could_not_read | rejected | True | None | 96.0 |
| `syn_674189bcbc7a` | 1 | amount | `None` | `59,765.52` | text_where_annotator_could_not_read | needs_review | False | None | 92.0 |
| `syn_674189bcbc7a` | 1 | unit_price | `None` | `69.38` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_674189bcbc7a` | 1 | amount | `None` | `651,270.06` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_d8271b4d2d91` | 1 | invoice_number | `INV-2026-8896` | `INV-2026-88%` | missing_characters, incorrect_character | needs_review | False | None | 47.0 |
| `syn_d8271b4d2d91` | 1 | quantity | `997` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_d8271b4d2d91` | 1 | unit_price | `74.44` | `7444` | missing_decimal_point | needs_review | False | None | 91.0 |
| `syn_d8271b4d2d91` | 1 | amount | `68,931.44` | `68,93L44` | missing_characters, incorrect_character | rejected | True | None | 83.0 |
| `syn_d8271b4d2d91` | 1 | unit_price | `80.33` | `8033` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_d8271b4d2d91` | 1 | unit_price | `74.50` | `7450` | missing_decimal_point | needs_review | True | None | 91.0 |
| `syn_d4ecbd8a382b` | 1 | quantity | `3,908` | `3908` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | False | None | 93.0 |
| `syn_d4ecbd8a382b` | 1 | net_weight | `7,281.76` | `728176` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_d4ecbd8a382b` | 1 | gross_weight | `7,864.30` | `786A 350` | missing_decimal_point, incorrect_character, extra_characters | rejected | True | None | 44.0 |
| `syn_d4ecbd8a382b` | 1 | cbm | `9.95` | `39` | missing_decimal_point, missing_characters, incorrect_character | needs_review | True | None | 56.0 |
| `syn_d4ecbd8a382b` | 1 | net_weight | `3,853.85` | `385385` | missing_decimal_point, merged_cells | needs_review | True | None | 85.0 |
| `syn_d4ecbd8a382b` | 1 | gross_weight | `4,162.16` | `416216` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 84.0 |
| `syn_d4ecbd8a382b` | 1 | quantity | `4,786` | `4786` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | False | None | 86.0 |
| `syn_d4ecbd8a382b` | 1 | gross_weight | `94,970.50` | `497050` | missing_decimal_point, missing_characters, merged_cells, incorrect_bbox | needs_review | True | None | 33.0 |
| `syn_d4ecbd8a382b` | 1 | cbm | `14.66` | `Méé` | missing_decimal_point, missing_characters, incorrect_character, merged_cells, incorrect_bbox | rejected | True | None | 33.0 |
| `syn_c4cfc0a39ca5` | 1 | quantity | `None` | `421` | text_where_annotator_could_not_read | needs_review | False | None | 95.0 |
| `syn_215499e40524` | 1 | net_weight | `7,281.76` | `728176` | missing_decimal_point | needs_review | True | None | 80.0 |
| `syn_215499e40524` | 1 | gross_weight | `7,864.30` | `7864.30` | separator_changed | needs_review | False | None | 85.0 |
| `syn_215499e40524` | 1 | net_weight | `87,935.65` | `8793565` | missing_decimal_point | needs_review | True | None | 87.0 |
| `syn_3367a085e78a` | 1 | net_weight | `1,599.18` | `1599.18` | separator_changed | accepted | True | None | 94.0 |
| `syn_3367a085e78a` | 1 | gross_weight | `1,727.11` | `1727.11` | separator_changed | accepted | True | None | 95.0 |
| `syn_d9f9b73a06d3` | 1 | quantity | `137` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_d9f9b73a06d3` | 1 | net_weight | `1,732.03` | `1732.03` | separator_changed | needs_review | False | None | 86.0 |
| `syn_d9f9b73a06d3` | 1 | gross_weight | `1,870.59` | `None` | missing_value | missing | False | None | None |
| `syn_d9f9b73a06d3` | 1 | cbm | `13.25` | `None` | missing_value | missing | False | None | None |
| `syn_d9f9b73a06d3` | 1 | quantity | `6,811` | `None` | missing_value | missing | False | None | None |
| `syn_d9f9b73a06d3` | 1 | net_weight | `104,184.80` | `(104,184.80` | separator_changed, merged_cells, incorrect_bbox | rejected | True | None | 37.0 |
| `syn_d9f9b73a06d3` | 1 | cbm | `15.92` | `572` | missing_decimal_point, missing_characters, incorrect_digit, merged_cells, incorrect_bbox | needs_review | True | None | 37.0 |
| `syn_d9f9b73a06d3` | 1 | quantity | `716` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_d9f9b73a06d3` | 1 | net_weight | `1,599.18` | `1599.18` | separator_changed | needs_review | False | None | 79.0 |
| `syn_d9f9b73a06d3` | 1 | gross_weight | `1,727.11` | `1727.11` | separator_changed | needs_review | False | None | 71.0 |
| `syn_d9f9b73a06d3` | 1 | cbm | `3.36` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_d9f9b73a06d3` | 1 | quantity | `1,428` | `1428` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | False | None | 66.0 |
| `syn_d9f9b73a06d3` | 1 | net_weight | `8,834.06` | `= 4.06` | missing_characters, incorrect_character, merged_cells, incorrect_bbox | rejected | True | None | 24.0 |
| `syn_d9f9b73a06d3` | 1 | gross_weight | `9,540.78` | `954078` | missing_decimal_point | needs_review | True | None | 90.0 |
| `syn_d9f9b73a06d3` | 1 | cbm | `8.38` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_d9f9b73a06d3` | 1 | quantity | `864` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_d9f9b73a06d3` | 1 | net_weight | `15,592.50` | `1559250` | missing_decimal_point | needs_review | True | None | 76.0 |
| `syn_d9f9b73a06d3` | 1 | gross_weight | `16,839.90` | `16,539.90` | incorrect_digit | needs_review | False | None | 89.0 |
| `syn_d9f9b73a06d3` | 1 | cbm | `5.12` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_d9f9b73a06d3` | 1 | quantity | `62` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_d9f9b73a06d3` | 1 | gross_weight | `194.13` | `None` | missing_value | missing | False | None | None |
| `syn_d9f9b73a06d3` | 1 | cbm | `11.16` | `None` | missing_value | missing | False | None | None |
| `syn_45c103d8fbcc` | 1 | gross_weight | `1,727.11` | `1727.11` | separator_changed | needs_review | False | None | 88.0 |
| `syn_324718599b9b` | 1 | gross_weight | `1,727.11` | `1727.11` | separator_changed | needs_review | False | None | 94.0 |
| `syn_16d94f4685de` | 1 | net_weight | `1,599.18` | `1599.18` | separator_changed | accepted | True | None | 94.0 |
| `syn_16d94f4685de` | 1 | gross_weight | `1,727.11` | `1727.11` | separator_changed | accepted | True | None | 95.0 |
| `syn_896131c404b8` | 1 | net_weight | `1,599.18` | `1599.18` | separator_changed | accepted | True | None | 94.0 |
| `syn_896131c404b8` | 1 | gross_weight | `1,727.11` | `1727.11` | separator_changed | accepted | True | None | 95.0 |
| `syn_27c43af45a02` | 1 | gross_weight | `1,870.59` | `1870.59` | separator_changed | needs_review | False | None | 95.0 |
| `syn_27c43af45a02` | 1 | net_weight | `1,599.18` | `1599.18` | separator_changed | accepted | True | None | 95.0 |
| `syn_27c43af45a02` | 1 | gross_weight | `1,727.11` | `1727.11` | separator_changed | accepted | True | None | 92.0 |
| `syn_27c43af45a02` | 1 | cbm | `11.16` | `1116` | missing_decimal_point | needs_review | True | None | 94.0 |
| `syn_8744a2288c2c` | 1 | net_weight | `1,599.18` | `1599.18` | separator_changed | accepted | True | None | 95.0 |
| `syn_8744a2288c2c` | 1 | gross_weight | `1,727.11` | `1727.11` | separator_changed | accepted | True | None | 96.0 |
| `syn_c4c57c18eb4f` | 1 | net_weight | `None` | `1599.18` | text_where_annotator_could_not_read | needs_review | False | None | 92.0 |
| `syn_c4c57c18eb4f` | 1 | net_weight | `None` | `4.06` | text_where_annotator_could_not_read | needs_review | False | None | 93.0 |
| `syn_c4c57c18eb4f` | 1 | net_weight | `None` | `9.75` | text_where_annotator_could_not_read | needs_review | False | None | 95.0 |
| `syn_b3d267d19813` | 1 | gross_weight | `None` | `1870.59` | text_where_annotator_could_not_read | accepted | True | None | 84.0 |
| `syn_b3d267d19813` | 1 | gross_weight | `None` | `112,519.58` | text_where_annotator_could_not_read | accepted | True | None | 93.0 |
| `syn_b3d267d19813` | 1 | net_weight | `1,599.18` | `1599.18` | separator_changed | accepted | True | None | 94.0 |
| `syn_b3d267d19813` | 1 | gross_weight | `None` | `1,727.0` | text_where_annotator_could_not_read | needs_review | True | None | 84.0 |
| `syn_b3d267d19813` | 1 | gross_weight | `None` | `9,540.78` | text_where_annotator_could_not_read | needs_review | False | None | 69.0 |
| `syn_b3d267d19813` | 1 | gross_weight | `None` | `16,839.90` | text_where_annotator_could_not_read | needs_review | False | None | 49.0 |
| `syn_b3d267d19813` | 1 | gross_weight | `None` | `194.1:` | text_where_annotator_could_not_read | rejected | True | None | 89.0 |
| `syn_896d2b7a3493` | 1 | quantity | `137` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_896d2b7a3493` | 1 | net_weight | `1,732.03` | `173203` | missing_decimal_point | needs_review | True | None | 92.0 |
| `syn_896d2b7a3493` | 1 | gross_weight | `1,870.59` | `1870.59` | separator_changed | needs_review | False | None | 88.0 |
| `syn_896d2b7a3493` | 1 | cbm | `13.25` | `None` | missing_value | missing | False | None | None |
| `syn_896d2b7a3493` | 1 | quantity | `6,811` | `6811` | missing_decimal_point | needs_review | False | None | 68.0 |
| `syn_896d2b7a3493` | 1 | net_weight | `1,599.18` | `1599.18` | separator_changed | needs_review | False | None | 96.0 |
| `syn_896d2b7a3493` | 1 | gross_weight | `1,727.11` | `1727.11` | separator_changed | needs_review | False | None | 94.0 |
| `syn_896d2b7a3493` | 1 | cbm | `3.36` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_896d2b7a3493` | 1 | gross_weight | `9,540.78` | `9540.78` | separator_changed | needs_review | False | None | 95.0 |
| `syn_896d2b7a3493` | 1 | cbm | `8.38` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_896d2b7a3493` | 1 | quantity | `864` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_896d2b7a3493` | 1 | net_weight | `15,592.50` | `1559250` | missing_decimal_point | needs_review | True | None | 57.0 |
| `syn_896d2b7a3493` | 1 | quantity | `62` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_32995ce62544` | 1 | quantity | `322` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_32995ce62544` | 1 | net_weight | `1,387.45` | `1387.45` | separator_changed | needs_review | False | None | 78.0 |
| `syn_32995ce62544` | 1 | gross_weight | `1,498.45` | `LA9BAS` | missing_decimal_point, missing_characters, incorrect_character, confused_characters | rejected | True | None | 40.0 |
| `syn_32995ce62544` | 1 | cbm | `11.93` | `193` | missing_decimal_point, missing_characters | needs_review | True | None | 87.0 |
| `syn_32995ce62544` | 1 | quantity | `459` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_32995ce62544` | 1 | gross_weight | `7,699.02` | `7699.02` | separator_changed | needs_review | True | None | 44.0 |
| `syn_32995ce62544` | 1 | cbm | `4.52` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_32995ce62544` | 1 | quantity | `278` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_32995ce62544` | 1 | net_weight | `2,575.87` | `2575.87` | separator_changed | needs_review | False | None | 91.0 |
| `syn_32995ce62544` | 1 | gross_weight | `2,781.94` | `2781%` | missing_decimal_point, missing_characters, incorrect_character | rejected | True | None | 58.0 |
| `syn_32995ce62544` | 1 | cbm | `15.52` | `None` | missing_value | missing | False | None | None |
| `syn_32995ce62544` | 1 | quantity | `7,361` | `7361` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | False | None | 76.0 |
| `syn_32995ce62544` | 1 | net_weight | `59,729.45` | `59,72945` | separator_changed, merged_cells | rejected | True | None | 60.0 |
| `syn_32995ce62544` | 1 | gross_weight | `64,507.81` | `64,507 Bl` | incorrect_character, confused_characters | rejected | True | None | 77.0 |
| `syn_32995ce62544` | 1 | cbm | `18.50` | `None` | missing_value | missing | False | None | None |
| `syn_32995ce62544` | 1 | quantity | `721` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_32995ce62544` | 1 | net_weight | `7,158.84` | `7158.84` | separator_changed | needs_review | False | None | 64.0 |
| `syn_32995ce62544` | 1 | gross_weight | `7,731.55` | `773155` | missing_decimal_point | needs_review | True | None | 91.0 |
| `syn_32995ce62544` | 1 | cbm | `22.82` | `None` | missing_value | missing | False | None | None |
| `syn_32995ce62544` | 1 | quantity | `60` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_32995ce62544` | 1 | gross_weight | `264.38` | `2438` | missing_decimal_point, missing_characters, merged_cells, incorrect_bbox | needs_review | True | None | 67.0 |
| `syn_32995ce62544` | 1 | cbm | `1.28` | `138` | missing_decimal_point, incorrect_digit, merged_cells, incorrect_bbox | needs_review | True | None | 67.0 |
| `syn_5b10989b6818` | 1 | cbm | `1.28` | `128` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_bc7b66784a6a` | 1 | net_weight | `1,387.45` | `1387.45` | separator_changed | needs_review | False | None | 95.0 |
| `syn_bc7b66784a6a` | 1 | net_weight | `2,575.87` | `2,975.87` | incorrect_digit | accepted | True | None | 92.0 |
| `syn_bc7b66784a6a` | 1 | cbm | `1.28` | `128` | missing_decimal_point | needs_review | True | None | 90.0 |
| `syn_564727ead56b` | 1 | net_weight | `1,387.45` | `1387.45` | separator_changed | accepted | True | None | 90.0 |
| `syn_564727ead56b` | 1 | cbm | `11.93` | `1193` | missing_decimal_point | needs_review | True | None | 89.0 |
| `syn_4783b9e7b2d7` | 1 | net_weight | `1,387.45` | `1387.45` | separator_changed | accepted | True | None | 94.0 |
| `syn_36e9491ffabf` | 1 | quantity | `None` | `322` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_36e9491ffabf` | 1 | quantity | `None` | `459` | text_where_annotator_could_not_read | needs_review | False | None | 84.0 |
| `syn_36e9491ffabf` | 1 | quantity | `None` | `7,361` | text_where_annotator_could_not_read | needs_review | False | None | 91.0 |
| `syn_36e9491ffabf` | 1 | quantity | `None` | `721` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_38b492e2656d` | 1 | gross_weight | `None` | `1,498.4` | text_where_annotator_could_not_read | needs_review | False | None | 76.0 |
| `syn_38b492e2656d` | 1 | gross_weight | `None` | `7,699.0` | text_where_annotator_could_not_read | accepted | True | None | 95.0 |
| `syn_38b492e2656d` | 1 | gross_weight | `None` | `2,781.9` | text_where_annotator_could_not_read | accepted | True | None | 92.0 |
| `syn_38b492e2656d` | 1 | gross_weight | `None` | `64,507.` | text_where_annotator_could_not_read | rejected | True | None | 24.0 |
| `syn_38b492e2656d` | 1 | gross_weight | `None` | `7,731L5` | text_where_annotator_could_not_read | rejected | True | None | 52.0 |
| `syn_38b492e2656d` | 1 | gross_weight | `None` | `264.3` | text_where_annotator_could_not_read | accepted | True | None | 95.0 |
| `syn_d9c1325f922a` | 1 | quantity | `322` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_d9c1325f922a` | 1 | net_weight | `1,387.45` | `1387.45` | separator_changed | needs_review | False | None | 89.0 |
| `syn_d9c1325f922a` | 1 | gross_weight | `1,498.45` | `1498.45` | separator_changed | needs_review | False | None | 85.0 |
| `syn_d9c1325f922a` | 1 | cbm | `11.93` | `193` | missing_decimal_point, missing_characters | needs_review | False | None | 85.0 |
| `syn_d9c1325f922a` | 1 | quantity | `459` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_d9c1325f922a` | 1 | cbm | `4.52` | `452` | missing_decimal_point | needs_review | False | None | 96.0 |
| `syn_d9c1325f922a` | 1 | quantity | `278` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_d9c1325f922a` | 1 | gross_weight | `2,781.94` | `2,78L94` | missing_characters, incorrect_character | rejected | True | None | 69.0 |
| `syn_d9c1325f922a` | 1 | cbm | `15.52` | `None` | missing_value | missing | False | None | None |
| `syn_d9c1325f922a` | 1 | quantity | `7,361` | `7361` | missing_decimal_point | needs_review | False | None | 87.0 |
| `syn_d9c1325f922a` | 1 | gross_weight | `64,507.81` | `6450781` | missing_decimal_point | needs_review | True | None | 79.0 |
| `syn_d9c1325f922a` | 1 | cbm | `18.50` | `None` | missing_value | missing | False | None | None |
| `syn_d9c1325f922a` | 1 | gross_weight | `7,731.55` | `7,73155` | separator_changed | rejected | True | None | 68.0 |
| `syn_d9c1325f922a` | 1 | cbm | `22.82` | `None` | missing_value | missing | False | None | None |
| `syn_d9c1325f922a` | 1 | quantity | `60` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_d9c1325f922a` | 1 | gross_weight | `264.38` | `26438` | missing_decimal_point | needs_review | True | None | 89.0 |
| `syn_d9c1325f922a` | 1 | cbm | `1.28` | `128` | missing_decimal_point | needs_review | False | None | 91.0 |
| `syn_881174406c3c` | 1 | gross_weight | `1,133.68` | `1133.68` | separator_changed | needs_review | False | None | 95.0 |
| `syn_881174406c3c` | 1 | gross_weight | `2,555.17` | `2,595.17` | incorrect_digit | needs_review | False | None | 77.0 |
| `syn_7c5855cbe324` | 1 | container_number | `OOLU1470639` | `OOLUM70639` | missing_characters, incorrect_character | rejected | True | None | 64.0 |
| `syn_7c5855cbe324` | 1 | gross_weight | `1,133.68` | `None` | missing_value | missing | False | None | None |
| `syn_7c5855cbe324` | 1 | cbm | `17.86` | `1786` | missing_decimal_point | needs_review | False | None | 92.0 |
| `syn_7c5855cbe324` | 1 | gross_weight | `2,555.17` | `None` | missing_value | missing | False | None | None |
| `syn_7c5855cbe324` | 1 | cbm | `17.34` | `734` | missing_decimal_point, missing_characters | needs_review | False | None | 79.0 |
| `syn_7c5855cbe324` | 1 | gross_weight | `703.30` | `None` | missing_value | missing | False | None | None |
| `syn_7c5855cbe324` | 1 | cbm | `16.34` | `None` | missing_value | missing | False | None | None |
| `syn_7c5855cbe324` | 1 | gross_weight | `71,635.10` | `None` | missing_value | missing | False | None | None |
| `syn_7c5855cbe324` | 1 | cbm | `21.64` | `None` | missing_value | missing | False | None | None |
| `syn_7c5855cbe324` | 1 | gross_weight | `3,792.57` | `379257` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 80.0 |
| `syn_7c5855cbe324` | 1 | cbm | `24.60` | `2460` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | False | None | 80.0 |
| `syn_7c5855cbe324` | 1 | cbm | `6.28` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_2847e5b9ec26` | 1 | gross_weight | `1,133.68` | `1133.68` | separator_changed | needs_review | False | None | 95.0 |
| `syn_2847e5b9ec26` | 1 | gross_weight | `2,555.17` | `2,595.17` | incorrect_digit | needs_review | False | None | 77.0 |
| `syn_08f0db6d1ccb` | 1 | gross_weight | `1,133.68` | `1133.68` | separator_changed | needs_review | False | None | 95.0 |
| `syn_08f0db6d1ccb` | 1 | gross_weight | `2,555.17` | `2,595.17` | incorrect_digit | needs_review | False | None | 77.0 |
| `syn_2f01528ccfc7` | 1 | gross_weight | `1,133.68` | `1133.68` | separator_changed | needs_review | False | None | 94.0 |
| `syn_0fa6883f0e72` | 1 | gross_weight | `1,133.68` | `1133.68` | separator_changed | needs_review | False | None | 95.0 |
| `syn_0fa6883f0e72` | 1 | gross_weight | `None` | `2,595.17` | text_where_annotator_could_not_read | needs_review | False | None | 65.0 |
| `syn_0fa6883f0e72` | 1 | cbm | `None` | `16.34` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_0fa6883f0e72` | 1 | gross_weight | `None` | `3,79` | text_where_annotator_could_not_read | rejected | True | None | 93.0 |
| `syn_0fa6883f0e72` | 1 | cbm | `None` | `24.60` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_0fa6883f0e72` | 1 | gross_weight | `None` | `3,409.9` | text_where_annotator_could_not_read | needs_review | True | None | 95.0 |
| `syn_5974b1c61e5a` | 1 | gross_weight | `1,133.68` | `1133.68` | separator_changed | needs_review | False | None | 95.0 |
| `syn_5974b1c61e5a` | 1 | gross_weight | `2,555.17` | `2,595.17` | incorrect_digit | needs_review | False | None | 77.0 |
| `syn_2665a2c0795e` | 1 | gross_weight | `1,133.68` | `L133.68` | missing_characters, incorrect_character | rejected | True | None | 89.0 |
| `syn_2665a2c0795e` | 1 | cbm | `16.34` | `1634` | missing_decimal_point | needs_review | True | None | 92.0 |
| `syn_2665a2c0795e` | 1 | cbm | `21.64` | `2164` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_2665a2c0795e` | 1 | cbm | `6.28` | `628` | missing_decimal_point | needs_review | True | None | 94.0 |
| `syn_ea2aaf81b089` | 1 | cbm | `11.36` | `1136` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_1cf16e933a9a` | 1 | container_number | `CSQU3653144` | `None` | missing_value | missing | False | None | None |
| `syn_1cf16e933a9a` | 1 | gross_weight | `146,134.99` | `M6,14.99` | missing_characters, incorrect_character | rejected | True | None | 29.0 |
| `syn_1cf16e933a9a` | 1 | cbm | `15.09` | `None` | missing_value | missing | False | None | None |
| `syn_1cf16e933a9a` | 1 | gross_weight | `5,283.58` | `None` | missing_value | missing | False | None | None |
| `syn_1cf16e933a9a` | 1 | cbm | `15.08` | `None` | missing_value | missing | False | None | None |
| `syn_1cf16e933a9a` | 1 | gross_weight | `12,112.08` | `None` | missing_value | missing | False | None | None |
| `syn_1cf16e933a9a` | 1 | cbm | `11.36` | `None` | missing_value | missing | False | None | None |
| `syn_1cf16e933a9a` | 1 | gross_weight | `11,475.03` | `1147509` | missing_decimal_point, incorrect_digit | needs_review | True | None | 53.0 |
| `syn_1cf16e933a9a` | 1 | cbm | `4.25` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_1cf16e933a9a` | 1 | cbm | `6.51` | `651` | missing_decimal_point | needs_review | True | None | 83.0 |
| `syn_1cf16e933a9a` | 1 | gross_weight | `7,587.41` | `7587 Al` | missing_decimal_point, incorrect_character, confused_characters, merged_cells, incorrect_bbox | rejected | True | None | 49.0 |
| `syn_1cf16e933a9a` | 1 | cbm | `17.62` | `1742` | missing_decimal_point, incorrect_digit, merged_cells, incorrect_bbox | needs_review | True | None | 49.0 |
| `syn_2d5c79e60299` | 1 | cbm | `11.36` | `1136` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_da3189ffa7d9` | 1 | cbm | `11.36` | `1136` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_da3189ffa7d9` | 1 | gross_weight | `7,587.41` | `7,987.41` | incorrect_digit | needs_review | False | None | 95.0 |
| `syn_e8202f346f48` | 1 | cbm | `11.36` | `1136` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_cf7df17ec339` | 1 | cbm | `11.36` | `1136` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_866dd4957160` | 1 | gross_weight | `7,587.41` | `7,987.41` | incorrect_digit | needs_review | False | None | 95.0 |
| `syn_dbd00854a7f2` | 1 | gross_weight | `None` | `5,283.5` | text_where_annotator_could_not_read | needs_review | False | None | 91.0 |
| `syn_dbd00854a7f2` | 1 | cbm | `None` | `11.36` | text_where_annotator_could_not_read | needs_review | False | None | 95.0 |
| `syn_dbd00854a7f2` | 1 | gross_weight | `None` | `11,4` | text_where_annotator_could_not_read | needs_review | True | None | 95.0 |
| `syn_dbd00854a7f2` | 1 | gross_weight | `None` | `6,48` | text_where_annotator_could_not_read | rejected | True | None | 95.0 |
| `syn_dbd00854a7f2` | 1 | cbm | `None` | `6.51` | text_where_annotator_could_not_read | needs_review | False | None | 96.0 |
| `syn_dbd00854a7f2` | 1 | gross_weight | `None` | `7,987.4` | text_where_annotator_could_not_read | needs_review | False | None | 94.0 |
| `syn_dbd00854a7f2` | 1 | cbm | `None` | `7.62` | text_where_annotator_could_not_read | needs_review | False | None | 95.0 |
| `syn_a66d04f34878` | 1 | cbm | `11.36` | `1136` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_4c1701886f93` | 1 | cbm | `11.36` | `1136` | missing_decimal_point | needs_review | True | None | 94.0 |
| `syn_4c1701886f93` | 1 | cbm | `4.25` | `425` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_4c1701886f93` | 1 | cbm | `6.51` | `651` | missing_decimal_point | needs_review | True | None | 87.0 |
| `syn_4c1701886f93` | 1 | gross_weight | `7,587.41` | `7587.41` | separator_changed | needs_review | False | None | 75.0 |
| `syn_ddf56bdf5d07` | 1 | container_number | `HLXU4990011` | `None` | missing_value | missing | False | None | None |
| `syn_ddf56bdf5d07` | 1 | invoice_number | `INV-2026-7992` | `INV 2026-7972` | incorrect_character, incorrect_digit | rejected | True | None | 30.0 |
| `syn_ddf56bdf5d07` | 1 | gross_weight | `3,611.26` | `361126` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_ddf56bdf5d07` | 1 | cbm | `24.30` | `2430` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 90.0 |
| `syn_ddf56bdf5d07` | 1 | gross_weight | `21,277.56` | `21.277 Sb` | incorrect_character, confused_characters | rejected | True | None | 39.0 |
| `syn_ddf56bdf5d07` | 1 | cbm | `5.58` | `558` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_ddf56bdf5d07` | 1 | cbm | `12.28` | `None` | missing_value | missing | False | None | None |
| `syn_ddf56bdf5d07` | 1 | gross_weight | `104,265.84 kg` | `104,265.54 kg` | incorrect_digit | needs_review | False | None | 29.0 |
| `syn_1ad8b694d097` | 1 | gross_weight | `3,611.26` | `3,61126` | separator_changed | rejected | True | None | 91.0 |
| `syn_1ad8b694d097` | 1 | gross_weight | `21,277.56` | `21277.56` | separator_changed | needs_review | False | None | 89.0 |
| `syn_1152b586ce53` | 1 | gross_weight | `21,277.56` | `2127756` | missing_decimal_point | needs_review | True | None | 74.0 |
| `syn_1152b586ce53` | 1 | cbm | `12.28` | `None` | missing_value | missing | False | None | None |
| `syn_0226546ff1e2` | 1 | currency | `EUR` | `None` | missing_value | missing | False | None | None |
| `syn_0226546ff1e2` | 1 | hs_code | `9416.43.15` | `MI6A4IIS` | missing_characters, incorrect_character, confused_characters | rejected | True | None | 38.0 |
| `syn_0226546ff1e2` | 1 | quantity | `18` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_0226546ff1e2` | 1 | unit_price | `81.25` | `8125` | missing_decimal_point | needs_review | False | None | 91.0 |
| `syn_0226546ff1e2` | 1 | amount | `1,462.50` | `146250` | missing_decimal_point | needs_review | False | None | 94.0 |
| `syn_0226546ff1e2` | 1 | hs_code | `3341.46.17` | `TAL4617` | missing_characters, incorrect_character | rejected | True | None | 52.0 |
| `syn_0226546ff1e2` | 1 | quantity | `558` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_0226546ff1e2` | 1 | unit_price | `60.20` | `None` | missing_value | missing | False | None | None |
| `syn_0226546ff1e2` | 1 | amount | `33,591.60` | `None` | missing_value | missing | False | None | None |
| `syn_0226546ff1e2` | 1 | hs_code | `7034.63.54` | `7094.63.54` | incorrect_digit | needs_review | False | None | 63.0 |
| `syn_0226546ff1e2` | 1 | quantity | `934` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_0226546ff1e2` | 1 | unit_price | `30.11` | `None` | missing_value | missing | False | None | None |
| `syn_0226546ff1e2` | 1 | amount | `28,122.74` | `2812274` | missing_decimal_point | needs_review | False | None | 75.0 |
| `syn_0226546ff1e2` | 1 | hs_code | `6588.56.30` | `None` | missing_value | missing | False | None | None |
| `syn_0226546ff1e2` | 1 | quantity | `1,064` | `None` | missing_value | missing | False | None | None |
| `syn_0226546ff1e2` | 1 | unit_price | `3.95` | `395` | missing_decimal_point | needs_review | False | None | 73.0 |
| `syn_0226546ff1e2` | 1 | amount | `4,202.80` | `None` | missing_value | missing | False | None | None |
| `syn_0226546ff1e2` | 1 | hs_code | `9503.10.32` | `None` | missing_value | missing | False | None | None |
| `syn_0226546ff1e2` | 1 | quantity | `383` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_0226546ff1e2` | 1 | unit_price | `34.02` | `None` | missing_value | missing | False | None | None |
| `syn_0226546ff1e2` | 1 | amount | `13,029.66` | `13,029 66` | separator_changed | rejected | True | None | 70.0 |
| `syn_a42c46c56178` | 1 | quantity | `18` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_a42c46c56178` | 1 | unit_price | `81.25` | `8125` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_a42c46c56178` | 1 | amount | `1,462.50` | `1462.50` | separator_changed | needs_review | False | None | 95.0 |
| `syn_a42c46c56178` | 1 | quantity | `383` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_16a2a853a4e8` | 1 | amount | `1,462.50` | `1462.50` | separator_changed | accepted | True | None | 94.0 |
| `syn_9a046bb4fb9e` | 1 | quantity | `18` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_9a046bb4fb9e` | 1 | unit_price | `81.25` | `8125` | missing_decimal_point | needs_review | True | None | 90.0 |
| `syn_9a046bb4fb9e` | 1 | hs_code | `3341.46.17` | `BAL46.17` | missing_characters, incorrect_character | rejected | True | None | 19.0 |
| `syn_9a046bb4fb9e` | 1 | quantity | `558` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_9a046bb4fb9e` | 1 | unit_price | `60.20` | `None` | missing_value | missing | False | None | None |
| `syn_9a046bb4fb9e` | 1 | amount | `33,591.60` | `33,59L60` | missing_characters, incorrect_character | rejected | True | None | 88.0 |
| `syn_9a046bb4fb9e` | 1 | quantity | `934` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_9a046bb4fb9e` | 1 | hs_code | `6588.56.30` | `None` | missing_value | missing | False | None | None |
| `syn_9a046bb4fb9e` | 1 | amount | `4,202.80` | `4,20280` | separator_changed | rejected | True | None | 91.0 |
| `syn_9a046bb4fb9e` | 1 | quantity | `383` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_0523fddfab2a` | 1 | currency | `GBP` | `None` | missing_value | missing | False | None | None |
| `syn_0523fddfab2a` | 1 | hs_code | `2355.74.42` | `23557442` | separator_changed | needs_review | False | None | 56.0 |
| `syn_0523fddfab2a` | 1 | unit_price | `36.57` | `None` | missing_value | missing | False | None | None |
| `syn_0523fddfab2a` | 1 | hs_code | `8174.47.85` | `81744785` | separator_changed | needs_review | False | None | 92.0 |
| `syn_0523fddfab2a` | 1 | quantity | `892` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_0523fddfab2a` | 1 | unit_price | `41.62` | `4162` | missing_decimal_point | needs_review | False | None | 66.0 |
| `syn_0523fddfab2a` | 1 | hs_code | `4037.18.89` | `4037 18.89` | separator_changed | needs_review | False | None | 86.0 |
| `syn_0523fddfab2a` | 1 | quantity | `981` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_0523fddfab2a` | 1 | amount | `58,134.06` | `58,14 06` | missing_characters, incorrect_character | rejected | True | None | 71.0 |
| `syn_0523fddfab2a` | 1 | quantity | `277` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_0523fddfab2a` | 1 | unit_price | `85.69` | `None` | missing_value | missing | False | None | None |
| `syn_0523fddfab2a` | 1 | amount | `23,736.13` | `27841` | missing_decimal_point, missing_characters, incorrect_digit, incorrect_character | needs_review | True | None | 52.0 |
| `syn_0523fddfab2a` | 1 | hs_code | `7764.21.60` | `None` | missing_value | missing | False | None | None |
| `syn_0523fddfab2a` | 1 | quantity | `6,343` | `None` | missing_value | missing | False | None | None |
| `syn_0523fddfab2a` | 1 | unit_price | `12.49` | `1249` | missing_decimal_point | needs_review | False | None | 95.0 |
| `syn_0523fddfab2a` | 1 | amount | `79,224.07` | `TPIDAOT` | missing_decimal_point, missing_characters, incorrect_character, confused_characters | rejected | True | None | 30.0 |
| `syn_0523fddfab2a` | 1 | hs_code | `3030.74.29` | `3090.74.29` | incorrect_digit | needs_review | False | None | 79.0 |
| `syn_0523fddfab2a` | 1 | quantity | `239` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_0523fddfab2a` | 1 | unit_price | `34.22` | `U2` | missing_decimal_point, missing_characters, incorrect_character | rejected | True | None | 65.0 |
| `syn_0523fddfab2a` | 1 | amount | `8,178.58` | `None` | missing_value | missing | False | None | None |
| `syn_0da5e776c29f` | 1 | unit_price | `41.62` | `4162` | missing_decimal_point | needs_review | True | None | 96.0 |
| `syn_cff04d9cc682` | 1 | unit_price | `None` | `36.5` | text_where_annotator_could_not_read | accepted | True | None | 95.0 |
| `syn_cff04d9cc682` | 1 | unit_price | `None` | `41.6` | text_where_annotator_could_not_read | accepted | True | None | 92.0 |
| `syn_cff04d9cc682` | 1 | unit_price | `None` | `59.2` | text_where_annotator_could_not_read | accepted | True | None | 95.0 |
| `syn_cff04d9cc682` | 1 | unit_price | `None` | `85.6` | text_where_annotator_could_not_read | accepted | True | None | 96.0 |
| `syn_cff04d9cc682` | 1 | unit_price | `None` | `12.4` | text_where_annotator_could_not_read | accepted | True | None | 93.0 |
| `syn_cff04d9cc682` | 1 | unit_price | `None` | `34.2` | text_where_annotator_could_not_read | accepted | True | None | 94.0 |
| `syn_a5eea73ab356` | 1 | unit_price | `36.57` | `None` | missing_value | missing | False | None | None |
| `syn_a5eea73ab356` | 1 | unit_price | `41.62` | `4162` | missing_decimal_point | needs_review | True | None | 93.0 |
| `syn_a5eea73ab356` | 1 | quantity | `277` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_a5eea73ab356` | 1 | hs_code | `7764.21.60` | `T76A2L00` | incorrect_character, missing_characters, incorrect_digit | rejected | True | None | 48.0 |
| `syn_a5eea73ab356` | 1 | quantity | `6,343` | `None` | missing_value | missing | False | None | None |
| `syn_a5eea73ab356` | 1 | unit_price | `12.49` | `1249` | missing_decimal_point | needs_review | False | None | 96.0 |
| `syn_a5eea73ab356` | 1 | quantity | `239` | `None` | missing_short_numeric | missing | False | None | None |
| `syn_a5eea73ab356` | 1 | unit_price | `34.22` | `U2` | missing_decimal_point, missing_characters, incorrect_character | rejected | True | None | 66.0 |
| `syn_250a5248bacb` | 1 | currency | `AED` | `None` | missing_value | missing | False | None | None |
| `syn_250a5248bacb` | 1 | hs_code | `4436.54.42` | `4436.54 42` | separator_changed | needs_review | False | None | 45.0 |
| `syn_250a5248bacb` | 1 | unit_price | `44.83` | `Ms` | missing_decimal_point, missing_characters, incorrect_character | rejected | True | None | 48.0 |
| `syn_250a5248bacb` | 1 | quantity | `320` | `m0` | missing_characters, incorrect_character, merged_cells, incorrect_bbox | rejected | True | None | 89.0 |
| `syn_250a5248bacb` | 1 | unit_price | `59.21` | `5921` | missing_decimal_point | needs_review | False | None | 92.0 |
| `syn_250a5248bacb` | 1 | hs_code | `3909.97.89` | `3909.97 89` | separator_changed | needs_review | False | None | 81.0 |
| `syn_250a5248bacb` | 1 | quantity | `1,246` | `12%` | missing_decimal_point, missing_characters, incorrect_character, merged_cells, incorrect_bbox | rejected | True | None | 91.0 |
| `syn_250a5248bacb` | 1 | unit_price | `42.60` | `4260` | missing_decimal_point | needs_review | False | None | 92.0 |
| `syn_250a5248bacb` | 1 | amount | `53,079.60` | `5307940` | missing_decimal_point, incorrect_digit | needs_review | True | None | 63.0 |
| `syn_9601868bd451` | 1 | amount | `None` | `46.16` | text_where_annotator_could_not_read | needs_review | False | None | 95.0 |
| `syn_9601868bd451` | 1 | unit_price | `None` | `59.21` | text_where_annotator_could_not_read | needs_review | True | None | 95.0 |
| `syn_9601868bd451` | 1 | amount | `None` | `47.20` | text_where_annotator_could_not_read | needs_review | True | None | 94.0 |
| `syn_9601868bd451` | 1 | quantity | `1,246` | `1246` | missing_decimal_point | needs_review | True | None | 95.0 |
| `syn_9601868bd451` | 1 | unit_price | `None` | `42.60` | text_where_annotator_could_not_read | needs_review | True | None | 96.0 |
| `syn_9601868bd451` | 1 | amount | `None` | `3,079.60` | text_where_annotator_could_not_read | needs_review | True | None | 81.0 |
| `syn_9439f169cefc` | 1 | unit_price | `None` | `44.8` | text_where_annotator_could_not_read | needs_review | False | None | 94.0 |
| `syn_9439f169cefc` | 1 | unit_price | `None` | `59.2` | text_where_annotator_could_not_read | accepted | True | None | 92.0 |
| `syn_9439f169cefc` | 1 | unit_price | `None` | `42.6(` | text_where_annotator_could_not_read | rejected | True | None | 90.0 |
| `syn_bd6b0773284f` | 1 | unit_price | `44.83` | `4483` | missing_decimal_point | needs_review | True | None | 93.0 |
| `syn_bd6b0773284f` | 1 | unit_price | `59.21` | `5921` | missing_decimal_point | needs_review | True | None | 86.0 |
| `syn_bd6b0773284f` | 1 | hs_code | `3909.97.89` | `3909.97 89` | separator_changed | needs_review | False | None | 89.0 |
| `syn_bd6b0773284f` | 1 | quantity | `1,246` | `1246` | missing_decimal_point, merged_cells, incorrect_bbox | needs_review | True | None | 92.0 |
| `syn_bd6b0773284f` | 1 | unit_price | `42.60` | `4260` | missing_decimal_point | needs_review | True | None | 92.0 |
