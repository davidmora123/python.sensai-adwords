"""
Manually trigger a process

NOTE: This is intended for development purposes, use this command
only if you know what you're doing

"""
from django.core.management.base import BaseCommand
from sensai.apps.base.models import Company, Process

class Command(BaseCommand):
    help = 'Command to start and end process manually for a specific company'

    def add_arguments(self, parser):
        parser.add_argument('collection', type=str)
        parser.add_argument('process_name', type=str)

    def handle(self, *args, **options):
        company_collection = options['collection']
        process_name = options['process_name']
        company = Company.objects.get(collection=company_collection)

        try:
            process_instance = Process()
            process_instance.start_process(process_name, company=company)
            process_instance.end_process_successfully()
        except Exception as error:
            self.stdout.write(self.style.ERROR('Error: "%s"' % str(error)))
