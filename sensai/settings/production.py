"""
Settings file for production environment
"""
import datetime
from .base import *


JWT_AUTH["JWT_EXPIRATION_DELTA"] = datetime.timedelta(hours=2)

SHOPIFY_TEST_CHARGE = False

CRONTAB_COMMAND_PREFIX = ". $HOME/env.sh;"
CRONTAB_COMMAND_SUFFIX = "2>&1"

# Logger extra configuration

DAILY_ERROR_REPORT_PATH = "/var/log/uwsgi/daily_report.log"

DAILY_ERROR_REPORT_RECIPIENTS = [
    "dani@sensaimetrics.io",
    "salo@sensaimetrics.io",
    "jess@sensaimetrics.io",
    "hello@sensaimetrics.io",
    "nestor@sensaimetrics.io",
]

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

# Cronjobs - Comentados porque los módulos cron fueron eliminados
# Solo se mantiene adwords, por lo que los cronjobs no son necesarios

CRONJOBS = []

SHOPIFY_API_SCOPE = [
    "read_products",
    "read_orders",
    "read_product_listings",
    "read_orders",
    "read_all_orders",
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
