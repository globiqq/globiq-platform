# Requirement-to-delivery traceability

Traceability answers: **which decision authorized this behavior, where is it implemented, how is it verified, and what remains unresolved?**

Suggested linking chain:

```text
Source + version → finding / requirement → approval status → domain capability
→ architecture decision → interface/contract → implementation PR → test evidence → release gate
```

IDs should reuse the original Discovery/BA/SD/AI source identifiers. Do not renumber historical requirements or convert conditional artifacts into confirmed implementation specs. Store sensitive evidence only by approved reference, not as raw customer files in Git.

Start with the [traceability template](traceability-template.md); populate rows only after source import/verification. Blank or unknown fields are normal and must remain explicit.
