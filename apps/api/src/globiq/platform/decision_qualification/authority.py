"""The live O35 trust boundary. Qualified human evidence is not commissioned."""


def qualified_facts(scope, now):
    """Return only independently qualified facts for this locked exact scope.

    No authority source is commissioned in this slice. Persisted technical
    facts cannot cross this boundary. A future integration needs its own
    qualified trust source and commissioning decision.
    """
    return ()
