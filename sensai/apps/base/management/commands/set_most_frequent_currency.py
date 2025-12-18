from django.core.management.base import BaseCommand
from sensai.apps.base.models import Company
from sensai.apps.utils.mongo_utils import MakeConsultSM
from django.db.models.signals import pre_save
from sensai.apps.base.signals import update_currency


def get_major_currency(company):
    """Calculate highest frequency currency."""

    pipeline = [{"$match": {"currency": {"$exists": True}}},
                {"$group": {"_id": "$currency",
                            "count": {"$sum": 1}}},
                {"$sort": {"count": -1}},
                {"$limit": 1}]
    try:
        orders_current_currency = MakeConsultSM(company).aggregate(pipeline=pipeline,
                                                                   db_reference=f'{company.database}_orders',
                                                                   output_format='list')
        currency = orders_current_currency[0]["_id"]
    except:
        currency = 'USD'
    return currency

class Command(BaseCommand):
    help = 'Command to convert adwords, facebook and orders dbs currencies'

    def add_arguments(self, parser):
        parser.add_argument('collection', type=str)

    def handle(self, *args, **options):
        collection = options['collection']
        pre_save.disconnect(update_currency, sender=Company)
        if collection == 'all':
            companies = Company.objects.all()
        else:
            companies = Company.objects.filter(collection=collection)
        for company in companies:
            try:
                currency = get_major_currency(company)
                company.currency = currency
                company.save()
                self.stdout.write(
                    self.style.SUCCESS(
                        f'{currency} successfully set for collection: {collection}'
                    )
                )
            except Exception as error:
                self.stdout.write(self.style.ERROR(f"Couldn't set currency for {collection}, error: {str(error)}"))


