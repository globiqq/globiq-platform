# Architecture fitness checks — planned

Potential checks:
- prohibit cyclic module dependencies and uncontrolled cross-boundary imports;
- prevent one module from directly changing another module's authoritative state;
- verify RJ-02 does not depend on completion of RJ-01;
- keep authorization checks server-side and decoupled from AI suggestions.

Actual checks must be implemented for the eventual codebase and run in CI before reporting results. **No tests implemented yet.**
