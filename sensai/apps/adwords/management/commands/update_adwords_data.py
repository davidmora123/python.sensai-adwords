"""
Command to retrieve all Adwords data for a company
"""
from django.core.management.base import BaseCommand
from sensai.apps.adwords.reports import AdwordsData
from sensai.apps.base.models import Company

class Command(BaseCommand):
    help = 'Command to retrieve all Adwords data for a company'

    def add_arguments(self, parser):
        parser.add_argument('collection', type=str)

    def handle(self, *args, **options):
        company_collection = options['collection']
        company = Company.objects.get(collection=company_collection)

        try:
            data_retrieval = AdwordsData(company=company)
            process_id = data_retrieval.update_data()

            self.stdout.write(
                self.style.SUCCESS('Adwords data updated, process: "%i"' % process_id)
                )
        except Exception as error:
            self.stdout.write(self.style.ERROR('Error: "%s"' % str(error)))
