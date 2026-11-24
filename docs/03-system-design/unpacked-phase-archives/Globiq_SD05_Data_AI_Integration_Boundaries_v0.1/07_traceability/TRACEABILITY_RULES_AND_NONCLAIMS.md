# Mapping is not validation

All 80 Requirement IDs and original BA status/build authorization fields are inherited from SD04 crosswalk. All 52 IR, 14 DS, 10 AO and 24 NT retain their *source candidate* states and original text from BA06 registers in their dedicated extracts. All 26 IC and DOM maps derive from SD04. All 12 HC are carried from BA09, preserving origin and blockers.

**Crosswalk semantics:** a mapping shows the probable engineering topic or candidate owner. It **does not** prove an actual application implements a requirement, that a right-holder consented, or that a qualified subject matter expert validated it. Some mapping rows are coarse and should be refined during SD06 after an actual scope is approved.

IR potential source classes use compressed expressions such as `DS-01/02/03/04`; crosswalk preserves the original expression **and** expands unambiguous slash/range shorthand into separate `DS-xx` identifiers. The expansion is syntactic, not evidence of rights or fit. Ambiguous/unrecognized expressions are flagged `MANUAL_REVIEW`, not silently invented.

To upgrade a trace to `verified`, require: named decision + selected journey/scope + original BA source + actual data entitlement + reviewer/oracle + method + evidence artifact + outcome + responsible approval. Architecture fitness checks are *planned checks*, not 14 successful experiments.
