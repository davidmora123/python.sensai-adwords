from django.core.management.base import BaseCommand
from sensai.apps.base.models import Company
from sensai.apps.utils.mongo_utils import MakeConsultSM



DB_REFERENCES_INDEXES = {
    # ANALYTICS
    "analytics": [],
    "adwords_account": [[("date", 1), ("new_currency", 1)],],
    "analytics_funnel": [[("start_time", 1), ("dimension", 1)],],
    # BUDGET
    "budget_allocation": [],
    # CLV
    "clv": [],
    # COMPANY_DATA
    "company_data": [],
    # FACEBOOK
    "facebook": [],
    "facebook_ad_account": [],
    "facebook_adset": [],
    "facebook_audience": [],
    # SHOPIFY
    "shopify_orders": [[("source_name", 1)],[("processed_at", 1), ("new_currency", 1)],],
    "shopify_view": [],
    "shopify_products": [],
    "shopify_summary": [],
    "shopify_collect": [],
    "shopify_customerCollect": [],
    # SHOP
    "shop_orders": [[("source_name", 1)],[("processed_at", 1), ("new_currency", 1)],],
    "shop_products": [],
    "shop_summary": [],
    # WOOCOMMERCE
    "woocommerce_orders": [[("source_name", 1)],[("date_created", 1), ("new_currency", 1)],],
    "woocommerce_products": [],
    "woocommerce_summary": [],
    # TRACKER
    "tracker_session": [],
    "tracker_page_view": [],
    # SUMMARY TRACKER
    "summary_tracker": []
}


class Command(BaseCommand):
    help = 'Command to add indexes to mongodb collections'

    def add_arguments(self, parser):
        parser.add_argument('collection', type=str)
        parser.add_argument('db_reference', type=str)

    def handle(self, *args, **options):
        collection = options['collection']
        db_reference = options['db_reference']
        if collection == 'all':
            companies = Company.objects.all()
        else:
            companies = Company.objects.filter(collection=collection)
        for company in companies:
            try:
                conn = MakeConsultSM(company)
                for ind in DB_REFERENCES_INDEXES[db_reference]:
                    conn.create_index(
                        index=ind, db_reference=db_reference
                    )
            except Exception as error:
                self.stdout.write(self.style.ERROR(f"Indexes could not be created for collection {collection} - {db_reference} error: {str(error)}"))


