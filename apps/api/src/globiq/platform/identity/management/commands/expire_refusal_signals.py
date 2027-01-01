"""Delete the refusal signals that are older than 30 days. For a maintenance role, never for the application."""
from datetime import timedelta

from django.core.management.base import BaseCommand

from ....audit.evidence_models import RefusalSignal
from ...clock import database_now

RETENTION = timedelta(days=30)


class Command(BaseCommand):
    help = "Delete the refusal signals that are older than 30 days."

    def handle(self, *args, **options):
        count, _ = RefusalSignal.objects.filter(recorded_at__lt=database_now() - RETENTION).delete()
        self.stdout.write(f"Refusal signals deleted: {count}")
