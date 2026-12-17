from django.core.management.base import BaseCommand

from core.threats import prune


class Command(BaseCommand):
    help = "Delete threat events past THREAT_RETENTION_DAYS and cap the table at THREAT_MAX_ROWS."

    def handle(self, *args, **options):
        self.stdout.write(f"Deleted {prune()} threat events.")
