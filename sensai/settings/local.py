"""
Settings file for local development
"""
import datetime
from django.conf import settings
from .base import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True
TIMEOUT = None

ALLOWED_HOSTS += ("localhost", "*")

INSTALLED_APPS += ("django_extensions",)

SOCIALACCOUNT_PROVIDERS = {
    "shopify": {"AUTH_PARAMS": {"grant_options[]": "per-user"}, "IS_EMBEDDED": True}
}

JWT_AUTH["JWT_EXPIRATION_DELTA"] = datetime.timedelta(hours=8)

NOTEBOOK_ARGUMENTS = [
    "--ip",
    "127.0.0.1",
    "--port",
    "8888",
]

IPYTHON_ARGUMENTS = [
    "--ext",
    "django_extensions.management.notebook_extension",
    "--ext",
    "sensaiweb.notebook_extension",
    "--debug",
]
#  CRON TESTS
# Configuration for local environments

AUTO_SIGNUP = True

CRONTAB_COMMAND_PREFIX = "cd %s && cd .. && $(command -v pipenv) run" % (
    settings.BASE_DIR
)
CRONTAB_COMMAND_SUFFIX = "2>&1"

# CRONJOBS - Comentados porque los módulos cron fueron eliminados
CRONJOBS = [
    # (
    #     "10 6 * * *",
    #     "sensai.cron.integrations.update_integrations_data",
    #     ">> /var/log/uwsgi/integrations.log",
    # ),
    # (
    #     "0 */5 * * *",
    #     "sensai.cron.integrations.update_orders",
    #     [],
    #     {"days": 30},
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
    # (
    #     "50 */8 * * *",
    #     "sensai.cron.spend_revenue.update_companies_spend_revenue",
    #     ">> /var/log/uwsgi/summary_spend.log",
    # ),
    # (
    #     "0 */11 * * *",
    #     "sensai.cron.integrations.update_analytics",
    #     ">> /var/log/uwsgi/analytics.log",
    # ),
    # ("0 10 * * *", "sensai.cron.qa.get_qa", ">> /var/log/uwsgi/qa.log"),
    # (
    #     "0 9 * * *",
    #     "sensai.cron.custom_insights.set_custom_insights",
    #     ">> /var/log/uwsgi/custom_insights_create.log",
    # ),
    # (
    #     "0 8 * * 6",
    #     "sensai.cron.company_stats.set_company_stats",
    #     ">> /var/log/uwsgi/company_stats.log",
    # ),
    # (
    #     "0 9 * * 6",
    #     "sensai.cron.mailchimp_list_update.update_mailchimp_lists",
    #     ">> /var/log/uwsgi/mailchimp_lists.log",
    # ),
    # (
    #     "0 */6 * * *",
    #     "sensai.cron.mailchimp.update_all_company_tags",
    #     ">> /var/log/uwsgi/mailchimp_tag_update.log",
    # ),
    # (
    #     "0 */6 * * *",
    #     "sensai.cron.mailchimp.update_all_custom_company_tags",
    #     ">> /var/log/uwsgi/mailchimp_custom_tag_update.log",
    # ),
    # (
    #    "0 */2 * * *",
    #    "sensai.cron.tracker_classification.get_tracker_classification",
    #    ">> /var/log/uwsgi/tracker_classification.log",
    # ),
]

DAILY_ERROR_REPORT_PATH = PROJECT_PATH + "/daily_report.log"

SHOPIFY_WEBHOOK_EMAIL_PATH = PROJECT_PATH + "/webhook.txt"

LOGGING["handlers"]["daily_report"] = {
    "class": "logging.FileHandler",
    "formatter": "precise",
    "filename": DAILY_ERROR_REPORT_PATH,
}

LOGGING["loggers"]["daily_report"] = {
    "handlers": ["daily_report"],
    "level": "ERROR",
    "propagate": True,
}

MONGO_URI = f"mongodb://{MONGO_DB['USER']}:{MONGO_DB['PASS']}@{MONGO_DB['HOST']}:{MONGO_DB['PORT']}"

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
]
