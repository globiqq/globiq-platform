# WP-M5-05 — First-party offline catalog validation

## Authorization and source pins

On 2026-12-06 (Africa/Cairo), the Founder approved read-only Phase A for D-01 through D-13, then approved scratch fixture preparation with AR-01 through AR-08. The Founder subsequently confirmed eligibility to approve the first-party fixture rights for Globiq and granted GQ-02 for exact bytes of `wp-m5-05-manual-release-v1` revision 1 for `WP-M5-05_FIRST_PARTY_OFFLINE_CATALOG_VALIDATION_TEST_ONLY`. The separate explicit Implementation GO activated D-01 through D-13 and AR-01 through AR-13, bounded deterministic variants, eight authorized paths, tests, CI and one Draft PR. No approval ledger mutation is authorized. The historical candidate inventory retains `PENDING` unchanged.

Baseline `8c96705981d87618ebf1f12a077dc56707570a87` passed [Backend Harness 47629665764](https://github.com/globiqq/globiq-platform/actions/runs/47629665764) 32/32 and [Docs Integrity 47629665762](https://github.com/globiqq/globiq-platform/actions/runs/47629665762). The D1, Stage 4–6, Stage 10–11 and Plan v1.0 manifest digests matched the [source pins](../../docs/10-backend-implementation/source-of-truth/SOURCE_PINS.csv). PR #83 has an additive workflow change in a separate job and no catalog overlap. A2 governs with applicable A1 controls and L-045/W-002 scope preserved.

The Founder identified `globiqq/Data_Project_graduation` as the current publisher repository locator. Earlier records retain their historical locator. This slice used no publisher repository or dataset and establishes no publisher compatibility.

## Qualified raw fixtures

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| manifest.json | 744 | `76bb06f07fdff98e561ca68b1b9ab87a94ac247b174d4770f9a4a72986a21e2d` |
| cards.json | 889 | `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` |
| fixture_inventory.json | 1749 | `d705553d1d22cbac6b50cfb7ddbf9801e40ca9a1293ed6916927e910f7d4758b` |

Original scratch files and copied worktree files matched raw lengths and hashes. The fixture-local Git attributes unset text conversion for all three files. Test setup repeats the checks on the actual test files, before any variant invocation. The manifest binds the artifact bytes. The inventory binds the manifest and artifact separately. The independent manifest pin and expected release identity come from the reviewed test harness.

## Component and ceiling

The BE-M11 component accepts raw manifest bytes, an explicit one-artifact bytes mapping, an independent manifest SHA-256 and expected release identity. Its internal integrity, structure and semantics dimensions use PASS, FAIL and NOT_ASSESSED. A stable rejection code identifies the targeted guard. Source rights, producer authority and publication eligibility always remain NOT_ASSESSED. The interface is pure and offline. It receives no paths, and there is no route, model, migration, product caller, audit receipt or stage transition.

Limits are 4,096 manifest bytes, 8,192 cards bytes, one exact `cards.json` identifier, nesting depth 8 including the root and up to 8 records per collection. Strict UTF-8 and a string/escape-aware depth check precede JSON decoding. The decoder rejects duplicate keys, nonstandard constants and all floating point forms, including overflowing exponents. It bounds integer tokens before conversion. Exact shapes, type checks, release binding, unique fictional IDs, associations, test-only labels and honest provenance/geography then determine the result. Fixture schema version 1 is independent of the publisher contract.

## Source-to-test trace

- AR-03/04/06 and AR-09/10 cover independent pins, artifact membership and bytes, structural parsing and exact limits. The exact-depth case reaches the independent unknown-field guard. Exact collection cases reach duplicate-identity guards.
- S4-I23 and S4-I24 cover honest fictional identities and claims, unknown origin and source/derivation separation. S6-T051 motivates rejection of a manual fixture claiming trade-derived provenance.
- The Stage 6 release contract, Stage 11 S11-OP-O37 and ADR-11 provide the operation boundary. This direct testing covers the offline validator component only. There is no O37 execution, private candidate, producer binding, O38 publication or O39/O40 disclosure. Mutations operate only in memory.

## Concrete negative and boundary variant register

All rows derive in memory from `wp-m5-05-manual-release-v1` revision 1. Sizes are raw bytes and hashes are SHA-256. The unchanged expected release is the package ID except where the transformation says otherwise. Variant pins are independently calculated in the harness before executing the component, then checked against this register. I/S/M means integrity/structure/semantics. The original authorized files remain untouched.

| ID | Transformation | Manifest bytes / SHA-256 | Supplied manifest pin | Artifact mapping bytes / SHA-256 | Expected (I/S/M; reason) | Basis |
| --- | --- | --- | --- | --- | --- | --- |
| I01 | zero expected manifest SHA-256 | 744 / `76bb06f07fdff98e561ca68b1b9ab87a94ac247b174d4770f9a4a72986a21e2d` | WRONG / `0000000000000000000000000000000000000000000000000000000000000000` | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | FAIL/NOT_ASSESSED/NOT_ASSESSED; `manifest_digest_mismatch` | AR-04 |
| I02 | manifest dataset_version v1 to v2 | 744 / `c027848b0a0cc04bbb1fabfe4b833bc8ef59c905ae9ce72798d40fecf166bf80` | ORIGINAL / `76bb06f07fdff98e561ca68b1b9ab87a94ac247b174d4770f9a4a72986a21e2d` | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | FAIL/NOT_ASSESSED/NOT_ASSESSED; `manifest_digest_mismatch` | AR-04 |
| I03 | cards Paper to Papor, same length | 744 / `76bb06f07fdff98e561ca68b1b9ab87a94ac247b174d4770f9a4a72986a21e2d` | ORIGINAL / `76bb06f07fdff98e561ca68b1b9ab87a94ac247b174d4770f9a4a72986a21e2d` | cards.json: 889 / `15efbaeab522e23e52cb82ca3105167011735be9ba2f74244630b3a76aabc814` | FAIL/NOT_ASSESSED/NOT_ASSESSED; `artifact_digest_mismatch` | AR-04 |
| I04 | cards Paper to Papor and rebind manifest | 744 / `ccda32f4503c29fcc0846f8cd3452412b482ce0e6670a120aaca6f3f8b469a93` | ORIGINAL / `76bb06f07fdff98e561ca68b1b9ab87a94ac247b174d4770f9a4a72986a21e2d` | cards.json: 889 / `15efbaeab522e23e52cb82ca3105167011735be9ba2f74244630b3a76aabc814` | FAIL/NOT_ASSESSED/NOT_ASSESSED; `manifest_digest_mismatch` | AR-04 |
| I05 | manifest artifacts.0.byte_count = 890 | 744 / `da3bb282cfb9239b96460629f9f1659a142fef9fdf0c99811ad9260cf4e67d96` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | FAIL/NOT_ASSESSED/NOT_ASSESSED; `artifact_size_mismatch` | AR-04 |
| I06 | remove cards.json | 744 / `76bb06f07fdff98e561ca68b1b9ab87a94ac247b174d4770f9a4a72986a21e2d` | ORIGINAL / `76bb06f07fdff98e561ca68b1b9ab87a94ac247b174d4770f9a4a72986a21e2d` | empty | FAIL/NOT_ASSESSED/NOT_ASSESSED; `artifact_membership` | AR-03 |
| I07 | add extra.json with exact cards bytes | 744 / `76bb06f07fdff98e561ca68b1b9ab87a94ac247b174d4770f9a4a72986a21e2d` | ORIGINAL / `76bb06f07fdff98e561ca68b1b9ab87a94ac247b174d4770f9a4a72986a21e2d` | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176`, extra.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | FAIL/NOT_ASSESSED/NOT_ASSESSED; `artifact_membership` | AR-03 |
| I08 | manifest artifacts.0.name = 'other.json' | 744 / `815ae18e504e894f395e9783fb2395aade8eb566be153c9bc898fdb645c63ba1` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `artifact_name` | AR-03 |
| I09 | manifest artifacts.0.name = '../cards.json' | 747 / `35205d4070ec87d46f90246ed6ae48cf7a82166db24ea61c74b717b8f2f31782` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `artifact_name` | AR-03 |
| I10 | replace supplied artifact identifier with ../cards.json | 744 / `76bb06f07fdff98e561ca68b1b9ab87a94ac247b174d4770f9a4a72986a21e2d` | ORIGINAL / `76bb06f07fdff98e561ca68b1b9ab87a94ac247b174d4770f9a4a72986a21e2d` | ../cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | FAIL/NOT_ASSESSED/NOT_ASSESSED; `artifact_membership` | AR-03 |
| P01 | replace manifest opening byte with FF | 744 / `bb17d9cc29a149ed5a77c0f7e7f04807dee83a10c10d8f2b23eb1e4b587df9ff` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `invalid_utf8` | AR-10 |
| P02 | prepend UTF-8 BOM to manifest | 747 / `1cd6401a37a49d6e79e5f1abccf8d53c07f2d273e2ff65e545dce902818ff544` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `bom` | AR-10 |
| P03 | remove final manifest closing brace | 743 / `69416357e94203e22e71cb2f4856c80cc539d20f9294f04e8c9fe06ee577859b` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `invalid_json` | AR-10 |
| P04 | insert duplicate root is_synthetic | 764 / `fec82bd4867c1cbb59875f67f1fe136cb7f9846cbe7168a0fb2651c6430a27f1` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `duplicate_key` | AR-10 |
| P05 | insert duplicate nested provenance origin | 791 / `07285221bf41465d511f5fb247e4426df8ea777c93a081cccfcfcdbd64699743` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `duplicate_key` | AR-10 |
| P06 | manifest byte_count token NaN | 744 / `1d038980b4ad24803a03aff77ffb2592a461a3940d736320eef3925ffed9f7d1` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `non_finite_number` | AR-10 |
| P07 | manifest byte_count token Infinity | 749 / `6264324a5d7c419a4551a91d46cb6091e6635b663a0e1f41811252b4960be395` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `non_finite_number` | AR-10 |
| P08 | manifest byte_count token -Infinity | 750 / `f67bdb3ee5e911fd40aba6e2df7ca8f4dd87c4e91493997746520722e01b310d` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `non_finite_number` | AR-10 |
| P09 | manifest byte_count token 1e999 | 746 / `ce708730ad32410f8c2de96ba7b169d716a09ca9db1577801c385e60d9de260e` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `unsupported_number` | AR-10 |
| P10 | manifest byte_count token 889.0 | 746 / `4792857731482b8f1bc9eba96c9f5df2803357f2dcfd7c30d487f64b303dc057` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `unsupported_number` | AR-10 |
| P11 | pad manifest with trailing ASCII spaces to 4096 bytes | 4096 / `31995db7be772a7f73cd7db57117ff1f99c36fa3b7730434d9f3955d966524d2` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | PASS/PASS/PASS | AR-10 |
| P12 | pad manifest with trailing ASCII spaces to 4097 bytes | 4097 / `fc662869d05a99f6016ee79181f5c6ea51340c8e9f1917ddb4867790ab923bc7` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | FAIL/NOT_ASSESSED/NOT_ASSESSED; `manifest_byte_limit` | AR-10 |
| P13 | pad cards with trailing ASCII spaces to 8192 bytes; rebind manifest | 745 / `6a4444b3415eb0b3ada553be246c7c3f091b317de5d11e7601ebfaae23041ef9` | VARIANT / same as raw manifest | cards.json: 8192 / `dfcd339593e1ef00528b02d819de61df3db65d9d106350a4c9d63618c5905f16` | PASS/PASS/PASS | AR-10 |
| P14 | pad cards with trailing ASCII spaces to 8193 bytes; rebind manifest | 745 / `00b96dfe963c4d22bf3aa3ad8e9cd69a968a6d8cb62d6685301f73b396534c29` | VARIANT / same as raw manifest | cards.json: 8193 / `f269176d2310bdfc09fa1ff19482e34f1b3d4a109d9d7f3820196455f0c1b151` | FAIL/NOT_ASSESSED/NOT_ASSESSED; `artifact_byte_limit` | AR-10 |
| P15 | insert manifest probe with 7 nested arrays (root included in depth) | 768 / `b443ed04ca54d6b183b3994a844cfe58a0cc807e801bf61d9ed91266faf5423e` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `object_fields` | AR-10 |
| P16 | insert manifest probe with 8 nested arrays (root included in depth) | 770 / `0bf47429077b896ff9589173a3797e6aeb559df7f320269edc9550887e00494c` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `nesting_limit` | AR-10 |
| P17 | cards products.0.product_name = 'Fictional "[[[[[[[[[[[[\\]]]]]]]]]]]]'; rebind manifest | 744 / `56ca4a4b56c429d62effc7b96d4fa354ce0b0dbb1f2673a2f5d90bf689fd4402` | VARIANT / same as raw manifest | cards.json: 901 / `467b102ed251626823b8f8f5cc1ae473524721c98351960d9592eddd174c2544` | PASS/PASS/PASS | AR-10 |
| P18 | repeat original suppliers entry to count 8; rebind manifest | 745 / `ec086fb980ab975ca25323af9c125d04ccb6c80f1983dd2aa7a93805e3b58578` | VARIANT / same as raw manifest | cards.json: 3178 / `75cb07b88fa3fb2774b3c840850dd60a652c248e6df467ccad6b3a7564eea74b` | PASS/PASS/FAIL; `duplicate_supplier` | AR-10 |
| P21 | repeat original suppliers entry to count 9; rebind manifest | 745 / `c8c3d947fb0a2b5e8040b23dd624c1c9caff514df9ef4423c95eab00a2a8df83` | VARIANT / same as raw manifest | cards.json: 3505 / `7d5bbdded628c4053a4044e33d131f36ab8745be39d2626bbd5a0f1b18a3bbf3` | PASS/FAIL/NOT_ASSESSED; `collection_limit` | AR-10 |
| P19 | repeat original products entry to count 8; rebind manifest | 745 / `0ab40a593941836720e144b961132cdc3c286409c72627e610f2a441fa8c33be` | VARIANT / same as raw manifest | cards.json: 2737 / `8ef4d65c5f2a0c783b0ec56250e129632597150f3a89d5332046c58679064c8e` | PASS/PASS/FAIL; `duplicate_product` | AR-10 |
| P22 | repeat original products entry to count 9; rebind manifest | 745 / `6539722e196dd7cccbe150bef3db29dc399ab895167b6a03de0aefe2ed4dc697` | VARIANT / same as raw manifest | cards.json: 3001 / `b899f412a195b1e61ac71bf1c749e11ceede13801874f8cc81252d4286dc5dfa` | PASS/FAIL/NOT_ASSESSED; `collection_limit` | AR-10 |
| P20 | repeat original associations entry to count 8; rebind manifest | 745 / `67a63e1814ec3449149c5d0f2a20299542441fb848c0ae3a399de3f355956c8e` | VARIANT / same as raw manifest | cards.json: 2121 / `410fe612de694e9853667e34ae139d88a29416fb712bb4a89e6e6d21f923f5db` | PASS/PASS/FAIL; `duplicate_association` | AR-10 |
| P23 | repeat original associations entry to count 9; rebind manifest | 745 / `483a0ac964cc480099bc671fa765987fdcf8e9e43a9d2edd4642000d7f56ef3f` | VARIANT / same as raw manifest | cards.json: 2297 / `f5527959480eca03a165b1e602f32b93517f93c4d4b3ed65fe130a8c7dc70e67` | PASS/FAIL/NOT_ASSESSED; `collection_limit` | AR-10 |
| S01 | manifest artifacts.0.byte_count = '889' | 746 / `b6d12c1ff17780bd734747df6525cafd6461852f0a97bf3dd51ffef656ba3b0b` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `field_type` | AR-10 |
| S02 | manifest artifacts.0.byte_count = True | 745 / `ab745e088eec9887fd72c091a3669eb06969c7a2d89f6ff458eba573efdc98bd` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `field_type` | AR-10 |
| S03 | manifest artifacts.0.byte_count = 0 | 742 / `17f1b93eda950f8e964239130632d2476a3daab70c7a30265cf45b9bd62a2804` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `declared_byte_count` | AR-10 |
| S04 | manifest artifacts.0.byte_count = -1 | 743 / `9fb1b540873b98364263345e9ca7cb181cf9632e1a239e67a001391be495745d` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `declared_byte_count` | AR-10 |
| S05 | delete manifest artifacts.0.byte_count | 719 / `026aa3c49b70b6521ab294b8688524f6bca9e8307e1610f4f825ee26a50fc2f6` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `object_fields` | AR-10 |
| S06 | manifest fixture_schema_version = '2' | 744 / `7720e841b2923b1057856c475804c9196e9338c2e5debf8578a4367f18e2a8c6` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `fixture_schema_version` | AR-11 |
| S07 | manifest unexpected = True | 766 / `278b8ce02e55c2f6022ac741776faa2684bc288e10b05572e5b49661f6cede27` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `object_fields` | AR-11 |
| S08 | cards suppliers.0.is_synthetic = 'true'; rebind manifest | 744 / `a8d0a3866b33557bcd70011b66baa557aa36812bcc112bf9a169f5e61eeb7a43` | VARIANT / same as raw manifest | cards.json: 891 / `e2e41d96fb01e740778d3d62891db32d06f8643eecd30e7b88ddf36a32408885` | PASS/FAIL/NOT_ASSESSED; `field_type` | AR-11 |
| R01 | change independently expected release identity to wp-m5-05-manual-release-v2 | 744 / `76bb06f07fdff98e561ca68b1b9ab87a94ac247b174d4770f9a4a72986a21e2d` | ORIGINAL / `76bb06f07fdff98e561ca68b1b9ab87a94ac247b174d4770f9a4a72986a21e2d` | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | PASS/PASS/FAIL; `manifest_release_identity` | AR-09 |
| R02 | cards catalog_release_id = 'wp-m5-05-manual-release-v2'; rebind manifest | 744 / `9f6c44b6fa24e7ce184436d82f77406ac424c1ba2bcc300618ce2d00cbb1a870` | VARIANT / same as raw manifest | cards.json: 889 / `baf733bdf056f5657aa7b1e6ec9faa72e03a92641aed082b54e31ebdb15ff71b` | PASS/PASS/FAIL; `artifact_release_identity` | AR-09 |
| R03 | cards associations.0.catalog_release_id = 'wp-m5-05-manual-release-v2'; rebind manifest | 744 / `61694c8cb1e8895d7b6f3f5ea9c7d61a37faf3e1541174eacf734d636b135cf3` | VARIANT / same as raw manifest | cards.json: 889 / `987281944320e526a289fdd6351ab125a18a37abc4eae5b53117e0afb8d3e3f7` | PASS/PASS/FAIL; `association_release_identity` | AR-09 |
| R04 | duplicate original suppliers entry; rebind manifest | 745 / `9ccb6e9c32bfce5b950877db5bf051a5dd278425010dd172191b5732fa907f52` | VARIANT / same as raw manifest | cards.json: 1216 / `874c6a854906a521efa22dec9a139442b14b1f49365a5f6cd9827b6e7b22d155` | PASS/PASS/FAIL; `duplicate_supplier` | AR-11 |
| R05 | duplicate original products entry; rebind manifest | 745 / `88de74edf9e1e907f0581ae3011e5f14264fcca8961499ee1e239a4dd8b513f5` | VARIANT / same as raw manifest | cards.json: 1153 / `2a123df84a15bd0c4b2d0ab708b7d645b7fd4c2f7f5ebf7f1849c852369d9a92` | PASS/PASS/FAIL; `duplicate_product` | AR-11 |
| R06 | cards associations.0.synthetic_supplier_id = 'syn-supplier-m505-missing'; rebind manifest | 744 / `484e223553972bad86483b5860eb8ffa8f47af05ed1cd79a23f02eed0dbb7bff` | VARIANT / same as raw manifest | cards.json: 895 / `62ceb4a0294a301345fd38a2a289599c09f66874755540b7035308dee227b04e` | PASS/PASS/FAIL; `supplier_reference` | AR-11 |
| R07 | cards associations.0.synthetic_product_id = 'syn-product-m505-missing'; rebind manifest | 744 / `882346c075a0626346e12e8e3bff12e7432a5e385281a011a286cc7d160721fb` | VARIANT / same as raw manifest | cards.json: 895 / `a8c04304fdf7af98abf7e8fd3beae1bedeb72ccba4157698404dff88660ce571` | PASS/PASS/FAIL; `product_reference` | AR-11 |
| F01 | delete cards suppliers.0.fictional_label; rebind manifest | 744 / `643f67a1b9e5ebf122a3f4f69465b73439ba6fa16914b9380fb6d980a8867c31` | VARIANT / same as raw manifest | cards.json: 844 / `b4b9cb047c02e7de88b170f0b0a0ed2d7a559afa06a04aab5ddccb34e50425c0` | PASS/FAIL/NOT_ASSESSED; `object_fields` | S4-I23 |
| F02 | cards suppliers.0.fictional_label = ''; rebind manifest | 744 / `fe33930c1ceb96790208766a1a4c6a96a0bbe8fa26379b6d01461a5347ad6eb9` | VARIANT / same as raw manifest | cards.json: 873 / `f407dece4b2d8257b4536a82d7986881e001dcb7203f8d6eab767f984f018159` | PASS/PASS/FAIL; `fictional_label` | S4-I23 |
| F03 | cards products.0.is_synthetic = False; rebind manifest | 744 / `0e6208c0f63c0ba48a9e343d49fe03c277546dc83314423f5c80b5e3cea0550e` | VARIANT / same as raw manifest | cards.json: 890 / `d4e60d26d43a830bbf2ae3ac096426f484b105a0ec218cd39ce9e63c8cd20569` | PASS/PASS/FAIL; `synthetic_flag` | S4-I23 |
| F04 | cards suppliers.0.verified_supplier = True; rebind manifest | 744 / `16efcaa71aebcb328a99156754715e9537ac3183e8acae650f00a1fc3c9ebffb` | VARIANT / same as raw manifest | cards.json: 888 / `ff9252080e7f48dd4a0c124175fc7d3fc165825dd437725953d0df54598bc6e2` | PASS/PASS/FAIL; `verified_supplier` | S4-I23 |
| F05 | cards suppliers.0.offer_price = 1; rebind manifest | 744 / `92e9c5f95cb53538362a63256b2467fb12f8f036e7e9afd788c179a7768d0ca2` | VARIANT / same as raw manifest | cards.json: 913 / `756c04c343eb2af1a51a161bbc881bafd9bf4701ed3a1d79e252611fa4dcff7a` | PASS/FAIL/NOT_ASSESSED; `object_fields` | S4-I23 |
| F06 | manifest provenance.external_trade_observations = True | 743 / `2c9c8ab3412ae4485e0608f70eb32b9833500f949eb6288a5926ed353e94b899` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | PASS/PASS/FAIL; `external_trade_observations` | S4-I24 |
| F07 | manifest provenance.publisher_records_used = True | 743 / `6beafe695fb4d69623db4e0dc97481aac42999c92dd574cb2006934a304efc65` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | PASS/PASS/FAIL; `publisher_records_used` | S4-I24 |
| F08 | manifest provenance.origin = 'EXTERNAL' | 717 / `62082e78a8510b947693cb6355182c96a609ff4650868f097c0884288c7414bd` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | PASS/PASS/FAIL; `provenance_origin` | S4-I24 |
| F09 | manifest provenance.trade_derivation_status = 'PERFORMED' | 740 / `a673fdcb0fa86a0db068d733b23b79b2e10353e6452b1ad1e436c7580e7f35bd` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | PASS/PASS/FAIL; `trade_derivation` | S6-T051 |
| F10 | manifest intended_use = 'PUBLICATION' | 719 / `394e1ac43ab51220ac21ca8b40db82bf11c37dc81eca738cee554d4e6cc7f140` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | PASS/PASS/FAIL; `intended_use` | AR-11 |
| F11 | cards products.0.goods_origin_country = 'NZ'; rebind manifest | 744 / `1f81913fdc3ab53c01a78544dc92c7aff2937a0ed99a30e60e5bd3f44a69f1b2` | VARIANT / same as raw manifest | cards.json: 889 / `9dccf9c41a7099c940da76f58e2cb7b414d667cef3c5856e19464369f20c1021` | PASS/PASS/FAIL; `goods_origin` | S4-I24 |
| F12 | cards suppliers.0.supplier_market = 'NZ'; rebind manifest | 744 / `a9f01239ee29570a4937234fa4d6309d898bb610b3ed540abf3a8ee8f966d5af` | VARIANT / same as raw manifest | cards.json: 874 / `c187d8b873487ef345bddc541e39cf0603f4edcf32b5c6cb58ad66f0be0a3c2d` | PASS/PASS/FAIL; `supplier_geography` | S4-I24 |
| F13 | manifest source_rights_status = 'QUALIFIED' | 783 / `38d3cfa96edeb3ca663343e92cefdd3974e8bf67f2f7e6b4a858f5db665302f0` | VARIANT / same as raw manifest | cards.json: 889 / `1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176` | NOT_ASSESSED/FAIL/NOT_ASSESSED; `object_fields` | AR-01 |

## Execution and limitations

Local Windows command: set `PYTHONPATH=apps/api/src`, then run `python -B -m unittest discover -s tests/harness -p test_catalog_validation.py -v`. Actual result: 7/7 test methods passed, covering 61 registered subtest variants. M01 bypassed only artifact digest comparison and was killed by I03. M02 bypassed association release binding and was killed by R03. M03 bypassed trade-derivation rejection and was killed by F09. Each temporarily bypassed guard yielded an otherwise valid parsed result, its exact negative assertion failed, and the original was restored and rerun. The baseline and restored positive package passed.

The purity test executed positive and tampered calls while file opens, directory listing, socket construction and connection, and SQLite connect were guarded. Django and psycopg imports were blocked during invocation. Source inspection additionally restricted imports to dataclasses, hashlib, json and re. This is targeted side-effect verification. Repeatability and immutable input checks provide no durable idempotency evidence.

All three fixture files report `text: unset` under Git attributes. Reading each staged blob with `git show :<path>` confirmed byte-for-byte equality with the separately verified raw worktree fixture. The unchanged local reference harness passed 191 reference checks with its expected contract XFAIL and Windows symlink skip. These carry no O37 evidence.

Hosted execution used the additive step in the existing locked Backend Harness job: `PYTHONPATH=apps/api/src "$RUNNER_TEMP/venv/bin/python" -m unittest discover -s tests/harness -p test_catalog_validation.py -v`. The [component log](https://github.com/globiqq/globiq-platform/actions/runs/47634269152/job/146033648164) binds implementation SHA `c95f7d09d88aa4b7b8593473eda977c9033e28c1` to tested merge `bfecca7382a0e5602846d7eac9c36e9315c253d6`. CPython 3.12.3 verified the actual checkout's three qualified raw fixtures and bindings before execution. The component passed 7/7 methods and 61 registered variants in 0.016 seconds with no failures, errors or skips. The log confirms the purity guards and all three targeted mutation kills and restorations. The local commit's three fixture blobs independently matched the approved raw pins.

[Backend Harness 47634269152](https://github.com/globiqq/globiq-platform/actions/runs/47634269152) passed 32/32 jobs and [Docs Integrity 47634269160](https://github.com/globiqq/globiq-platform/actions/runs/47634269160) passed on the implementation head. These are historical run identifiers for that exact head. Documentation-head CI is tracked separately on [Draft PR #84](https://github.com/globiqq/globiq-platform/pull/84/checks). The existing reference runner and PostgreSQL regressions retain their own evidence classifications.

Exactly eight authorized paths are in scope: the validator, its harness test, the three unchanged fixtures, their local Git attributes, the additive Backend Harness step and this record. Local execution is EXECUTED_PRODUCT for the offline validator component only. Producer authority is NOT_GRANTED, private staging NOT_IMPLEMENTED, actual data import NOT_AUTHORIZED, O37–O40 NOT_RUN, and publisher compatibility UNVERIFIED_BY_THIS_SLICE. Full WP-M5-05 and WP-M5-01 acceptance remain PENDING. L-019 stays NOT_QUALIFIED / BLOCKED_POLICY. ADR-11 stays RECOMMENDED_SCOPE_GATED. Independent human review is NOT_PERFORMED. Engineering human QA is NOT_PERFORMED and waived only within L-045/W-002. Publication, real suppliers or offers, external egress, transactions and deployment remain outside scope.

## Advisory evidence corrections

### F01 — Reviewed hosted checkpoint

The historical implementation run above remains a separate execution. The subsequent reviewed head `1d860d1152f94e4f48e3041c51372729217ffe0c` tested merge `3be896aeabb52411f443587cd87b88e158e136dd`. [Backend Harness 47644906387](https://github.com/globiqq/globiq-platform/actions/runs/47644906387) passed 32/32 and [Docs Integrity 47644906343](https://github.com/globiqq/globiq-platform/actions/runs/47644906343) passed. The [hosted component log](https://github.com/globiqq/globiq-platform/actions/runs/47644906387/job/146067484979) shows CPython 3.12.3 and four normal and three mutation unittest methods passed in 0.016 seconds, with zero failures, errors or skips. The 61 registered variant outcomes comprise 58 expected rejections and three successful boundary variants (P11, P13 and P17). All three raw fixture pins were verified in hosted test setup. The targeted purity guards passed, and all three mutants were killed and restored.

The advisory correction creates a separate documentation head. Its CI was pending when this record was written. See the [PR checks](https://github.com/globiqq/globiq-platform/pull/84/checks).

### F02 — Result contract and evaluation order

`validate_catalog` checks the following in order. The result columns are integrity, structure and semantics respectively. `reason` is an internal rejection code. The authority dimensions `source_rights`, `producer_authority`, and `publication_eligibility` are always `NOT_ASSESSED`.

| Stage | Failure result | Actual rejection codes from this stage |
| --- | --- | --- |
| 1. Check manifest byte limit, exact artifact membership and artifact byte limit | FAIL / NOT_ASSESSED / NOT_ASSESSED | `manifest_byte_limit`, `artifact_membership`, `artifact_byte_limit` |
| 2. Verify independent manifest digest and expected release identity format | FAIL / NOT_ASSESSED / NOT_ASSESSED | `manifest_digest_mismatch`, `expected_release_identity` |
| 3. Decode and structurally validate the manifest | NOT_ASSESSED / FAIL / NOT_ASSESSED | `bom`, `invalid_utf8`, `nesting_limit`, `invalid_json`, `duplicate_key`, `non_finite_number`, `unsupported_number`, `object_fields`, `field_type`, `fixture_schema_version`, `artifact_count`, `artifact_name`, `declared_byte_count`, `declared_artifact_digest` |
| 4. Verify declared artifact byte count and digest | FAIL / NOT_ASSESSED / NOT_ASSESSED | `artifact_size_mismatch`, `artifact_digest_mismatch` |
| 5. Decode and structurally validate cards | PASS / FAIL / NOT_ASSESSED | `bom`, `invalid_utf8`, `nesting_limit`, `invalid_json`, `duplicate_key`, `non_finite_number`, `unsupported_number`, `object_fields`, `field_type`, `collection_limit` |
| 6. Validate semantics and release binding | PASS / PASS / FAIL | `manifest_release_identity`, `artifact_release_identity`, `manual_fixture_version`, `synthetic_flag`, `intended_use`, `provenance_origin`, `external_trade_observations`, `publisher_records_used`, `trade_derivation`, `synthetic_identity`, `duplicate_supplier`, `duplicate_product`, `fictional_label`, `verified_supplier`, `supplier_geography`, `goods_origin`, `association_release_identity`, `supplier_reference`, `product_reference`, `duplicate_association` |

A passing result for all three has no rejection reason. Integrity represents the complete package. A malformed or structurally invalid manifest can produce `NOT_ASSESSED / FAIL / NOT_ASSESSED` after the trusted manifest digest has matched because the artifact binding is still unverified. These dimensions and reasons are component results and carry no canonical O37 state or authority.

### F03 — Geography and provenance

The supplier location check accepts a two-uppercase-letter format. The synthetic market check enforces identifier syntax and the `syn-market-` prefix. Neither runs a country or market registry check or establishes a geographical mapping. The fixture envelope requires goods origin to remain null with status `UNKNOWN`. The component checks the consistency of claims against that envelope. It does not establish the real-world truth of authorship, provenance, ownership or rights. Actual publisher schema compatibility and real-world geography qualification were outside execution.

### F04 — Test boundaries and mutations

P11 and P13 pass complete validation at the exact manifest and artifact byte limits. P17 passes with escaped string content containing brackets. P15 reaches the independent unknown-field guard at the exact depth limit and P16 reaches `nesting_limit` above it. P18–P20 reach duplicate supplier, product or association guards at the exact collection limit. P21–P23 reach `collection_limit` above it. These paths provide no fully valid multi-record suite.

F02 uses an empty label. A separate nonempty incorrect-label variant was not executed. F03 changes the product flag. The suite did not execute dedicated negative variants for every synthetic flag location. Inspection establishes which guards exist. Executed variants establish the tested cases. Property-based testing, fuzzing and production-scale benchmarks are `NOT_RUN`.

| Mutation | Patched function | Oracle and reason | Observed result |
| --- | --- | --- | --- |
| M01 | `_verify_artifact_digest` | I03, `artifact_digest_mismatch` | KILLED — RESTORED |
| M02 | `_verify_association_release` | R03, `association_release_identity` | KILLED — RESTORED |
| M03 | `_verify_derivation` | F09, `trade_derivation` | KILLED — RESTORED |

With each targeted guard temporarily bypassed, its selected invalid variant returned the complete positive outcome and the intended negative assertion failed. The original behavior and passing positive fixture were checked after each restoration. Comprehensive mutation coverage was `NOT_RUN`.

### F05 — Purity verification ceiling

The harness guards `builtins.open`, `io.open`, `os.open`, `os.listdir`, `socket.socket`, `socket.create_connection` and `sqlite3.connect`, with Django and psycopg imports blocked during invocation. It calls the actual validator on valid bytes and I03 tampered bytes. Static import inspection records `dataclasses`, `hashlib`, `json` and `re`. This is targeted side-effect verification. It does not establish process-level sandboxing, arbitrary code execution protection, coverage of every I/O mechanism or safety of future callers. Repeatability and unchanged input do not prove durable idempotency, transaction recovery or persistent reconciliation.

## Proposed residual register

These are coverage limits, open gates and integration requirements for separate Founder review. The advisory review demonstrated no product defect requiring product modification.

| ID | Proposed residual |
| --- | --- |
| RR-01 | Validation is limited to the reviewed first-party fixture envelope. |
| RR-02 | Complete ISO country and market registry qualification `NOT_VERIFIED`. |
| RR-03 | Exact collection limits were exercised with duplicates. Full valid multi-record qualification is unverified. |
| RR-04 | Dedicated semantic negatives do not cover every field location. |
| RR-05 | Three targeted mutants were executed. Comprehensive mutation coverage `NOT_RUN`. |
| RR-06 | Property-based tests, fuzzing and production-scale benchmarks `NOT_RUN`. |
| RR-07 | Targeted purity checks leave exhaustive process isolation unverified. |
| RR-08 | Durable idempotency and transaction recovery remain unverified. |
| RR-09 | AI/Data publisher schema compatibility `UNVERIFIED_BY_THIS_SLICE`. |
| RR-10 | Actual dataset provenance and source-rights qualification pending under L-019. |
| RR-11 | Producer authority `NOT_GRANTED`. GQ-15 and L2 remain applicable. |
| RR-12 | Private persistent staging `NOT_IMPLEMENTED`. O37–O40 `NOT_RUN`. |
| RR-13 | Independent human review `NOT_PERFORMED`. Human engineering QA is waived only within applicable L-045/W-002 scope. |
| RR-14 | Full WP-M5-05 acceptance `PENDING`. ADR-11 stays `RECOMMENDED_SCOPE_GATED`. |
| RR-15 | G10-11 remains open, WP-G-05 remains gated, and downstream qualification/publication remains unauthorized. |
| RR-16 | Operational and production qualification remain absent. PR #83's shared workflow changes require reassessment if merged. |
