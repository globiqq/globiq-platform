# Core backend — proposed domain-modular application

The backend is the authoritative home for domain state, policy enforcement, organization/tenant isolation, approved business rules, and human decision workflow.

`src/globiq/platform/` holds bounded shared platform concerns; `src/globiq/capabilities/` separates sourcing and trade execution.

Keep domain operations behind explicit application interfaces. Internal modules are not individually deployed services by default. Database ownership and integration contracts are **design decisions pending review**.

**Status:** directory architecture only; no API server or production DB exists here yet.
