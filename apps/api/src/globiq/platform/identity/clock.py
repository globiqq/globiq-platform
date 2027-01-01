"""The database clock. Every session decision uses it, never the clock of one application server."""
from django.db import connections
from django.db.models import DateTimeField, Func


class ClockTimestamp(Func):
    """The time now, unlike CURRENT_TIMESTAMP, which stays at the start of the transaction."""

    template = "clock_timestamp()"
    output_field = DateTimeField()


def database_now(using="default"):
    """Sample after the decisive locks: a wait for a lock can cross a deadline."""
    with connections[using].cursor() as cursor:
        cursor.execute("SELECT clock_timestamp()")
        return cursor.fetchone()[0]
