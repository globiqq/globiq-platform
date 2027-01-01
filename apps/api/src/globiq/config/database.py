"""The connection pool of the application (owner decision D5): Django's native psycopg pool, inside each process."""

# Bounded on purpose. A server needs at most one connection for each thread that handles requests, and the sum over
# all processes must stay below the limit of PostgreSQL. A request that gets no connection in time is an outage.
POOL = {"min_size": 1, "max_size": 8, "timeout": 5}


def pooled(database):
    """The same PostgreSQL settings with the pool.

    Each request returns its connection at its end (Django refuses CONN_MAX_AGE with a pool). The pool rolls back what
    a borrower left open, and checks a connection before it hands it out. The company of a request never depends on
    that: its proof ends with its transaction (see `platform.identity.tenancy`). So the application must not keep
    anything in the database session: no SET without LOCAL, and no session advisory lock.
    """
    return {**database, "CONN_MAX_AGE": 0, "CONN_HEALTH_CHECKS": True,
            "OPTIONS": {**database.get("OPTIONS", {}), "pool": dict(POOL)}}
