"""
Delete a company and all related database records

NOTE: Use this command only if you know what you're doing
"""
from django.core.management.base import BaseCommand
from sensai.apps.base.models import Company

class Command(BaseCommand):
    help = 'Command to delete a company and all its related database records'

    def add_arguments(self, parser):
        parser.add_argument('collection', type=str)

    def handle(self, *args, **options):
        collection = options['collection']
        try:
            company = Company.objects.get(collection=collection)
            _, tables = company.delete()
            deleted_records = 'Deleted records: {}'.format(str(tables))
            self.stdout.write(self.style.SUCCESS(deleted_records))
        except Exception as error:
            self.stdout.write(self.style.ERROR('Error: "%s"' % str(error)))
