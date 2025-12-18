"""
Settings file for production environment
"""
import datetime
from .base import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

JWT_AUTH["JWT_EXPIRATION_DELTA"] = datetime.timedelta(hours=4)

CRONTAB_COMMAND_PREFIX = ". $HOME/env.sh;"
CRONTAB_COMMAND_SUFFIX = "2>&1"

CRONJOBS = [
    # (   "10 6 * * *",
    #     "sensai.cron.integrations_summary.update_integrations_summaries_data",
    #     [],
    #     {"days": 8},
    #     ">> /var/log/uwsgi/integrations_summary.log",
    # ),
    # (
    #     "10 6 20 * *",
    #     "sensai.cron.integrations_summary.update_integrations_summaries_data",
    #     [],
    #     {"days": 30},
    #     ">> /var/log/uwsgi/integrations_summary.log",
    # ),
    (
        "10 6 * * *",
        "sensai.cron.integrations.update_integrations_data",
        ">> /var/log/uwsgi/integrations.log",
    ),
    # (
    #     "0 */5 * * *",
    #     "sensai.cron.integrations.update_orders",
    #     [],
    #     {"days": 8},
    #     ">> /var/log/uwsgi/update_orders.log",
    # ),
    # (
    #     "0 */11 * * *",
    #     "sensai.cron.product_mapper.set_product_map",
    #     ">> /var/log/uwsgi/product_map.log",
    # ),
    # (
    #     "0 8 * * *",
    #     "sensai.cron.budget_allocation.calculate_all",
    #     ">> /var/log/uwsgi/budget_allocation.log",
    # ),
    # ("30 8 * * *", "sensai.cron.clv.recalculate_all_clvs", ">> /var/log/uwsgi/clv.log"),
    # (
    #     "0 */12 * * *",
    #     "sensai.cron.summary.update_companies_summary",
    #     ">> /var/log/uwsgi/summary.log",
    # ),
    (
        "50 */8 * * *",
        "sensai.cron.spend_revenue.update_companies_spend_revenue",
        ">> /var/log/uwsgi/summary_spend.log",
    ),
    # (
    #     "0 */11 * * *",
    #     "sensai.cron.integrations.update_analytics",
    #     ">> /var/log/uwsgi/analytics.log",
    # ),
    # ('0 10 * * *', 'sensai.cron.qa.get_qa', '>> /var/log/uwsgi/qa.log'),
    (
        "0 9 * * *",
        "sensai.cron.custom_insights.set_custom_insights",
        ">> /var/log/uwsgi/custom_insights_create.log",
    ),
    (
        "0 8 * * 6",
        "sensai.cron.company_stats.set_company_stats",
        ">> /var/log/uwsgi/company_stats.log",
    ),
    # ('0 9 * * 6', 'sensai.cron.mailchimp_list_update.update_mailchimp_lists', '>> /var/log/uwsgi/mailchimp_lists.log'),
    (
        "0 */6 * * *",
        "sensai.cron.mailchimp.update_all_company_tags",
        ">> /var/log/uwsgi/mailchimp_tag_update.log",
    ),
    (
        "0 */6 * * *",
        "sensai.cron.mailchimp.update_all_custom_company_tags",
        ">> /var/log/uwsgi/mailchimp_custom_tag_update.log",
    ),
    # (
    #     "0 */6 * * *",
    #     "sensai.cron.api_conversion.convert_api_currency",
    #     ">> /var/log/uwsgi/api_conversion.log",
    # ),
    # (
    #     "0 */2 * * *",
    #     "sensai.cron.tracker_classification.get_tracker_classification",
    #     ">> /var/log/uwsgi/tracker_classification.log",
    # ),
    (
        "0 */2 * * *",
        "sensai/apps/shopify/views.updateAbandonedCheckoutsViewCron",
        ">> /var/log/uwsgi/checkouts.log",
    ),
]

SHOPIFY_API_SCOPE = [
    "read_products",
    "read_product_listings",
    "read_orders",
    "read_draft_orders",
    "read_inventory",
    "read_locations",
    "read_shipping",
    "read_checkouts",
    "read_price_rules",
    "read_themes",
    "write_themes",
    "read_payment_terms",
    "read_shopify_payments_payouts",
]
