from django.core.management.base import BaseCommand
from credit_app.tasks import ingest_initial_data

class Command(BaseCommand):
    help = 'Enqueue ingestion task to load initial data from Excel files'

    def handle(self, *args, **options):
        result = ingest_initial_data.delay()
        self.stdout.write(self.style.SUCCESS(f'Ingestion task enqueued: {result.id}'))
