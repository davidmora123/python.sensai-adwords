from django.core.management.base import BaseCommand
from sensai.apps.base.models import Company
from sensai.apps.utils.currency_source_converter import SourceCurrencyConverter


class Command(BaseCommand):
    help = 'Command to convert adwords, facebook and orders dbs currencies'

    def add_arguments(self, parser):
        parser.add_argument('collection', type=str)
        parser.add_argument('source', type=str)
        parser.add_argument('bulk_size', type=int)

    def handle(self, *args, **options):
        collection = options['collection']
        source = options['source']
        bulk_size = options['bulk_size']
        if collection == 'all':
            companies = Company.objects.all()
        else:
            companies = Company.objects.filter(collection=collection)
        for company in companies:
            try:
                SourceCurrencyConverter(company, source, bulk_size).update_source()
                self.stdout.write(
                    self.style.SUCCESS(
                        f'{source.upper()} successfully converted for collection: {collection}'
                    )
                )
            except Exception as error:
                self.stdout.write(self.style.ERROR(f"{source} error: {str(error)}"))


