# Document processor — candidate worker boundary

Candidate sequential pipeline: permitted intake reference → preprocessing / OCR → document-type classification → extraction → normalization → source/evidence links → candidate result.

The worker provides **candidate fields with provenance, uncertainty, unknown and failure states**. Domain comparison policies, cross-tenant access rules, case disposition and human approvals stay authoritative in the backend.

Target document families include commercial/financial, transport, origin, inspection, health/agricultural, and applicable customs documents as directed on 2026-11-02. Inclusion does **not** mean per-type rules, OCR accuracy or compliance decisions have been validated.

Provider adapters and process isolation are replaceable options. **No worker implementation or provider choice is committed yet.**
