"""
Django base settings for sensai project.

"""

import os
import sys

# Build paths inside the project like this: os.path.join(BASE_DIR, ...)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_PATH = os.path.abspath(os.path.dirname(__name__))

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "t7ra!(u2*f!40*t2u0kedt1966k4qi%suz^so#)jl)5v%-g!r4"

HOST = os.environ.get("HOST")
ALLOWED_HOSTS = ["*"]

AUTH_USER_MODEL = "base.User"

# Application definition

INSTALLED_APPS = [
    "ddtrace.contrib.django",
    "django.contrib.auth",
    "django.contrib.admin",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",
    # Sensai Apps - Solo lo mínimo para adwords
    "sensai.apps.sensaiauth",
    "sensai.apps.base",
    "sensai.apps.adwords",
    "sensai.apps.utils",
    # Apps comentadas - no necesarias para adwords
    # "sensai.apps.register",
    # "sensai.apps.payment",
    # "sensai.apps.clv",
    # "sensai.apps.woocommerce",
    # "sensai.apps.tracker",
    # "sensai.apps.facebook",
    # "sensai.apps.analytics",
    # "sensai.apps.marketing",
    # "sensai.apps.customer_journey",
    # "sensai.apps.insights",
    # "sensai.apps.budget_allocation",
    # "sensai.apps.shopify",
    # "sensai.apps.summary",
    # "sensai.apps.management",
    # Auth dependencies
    "rest_framework",
    "rest_auth",
    "rest_framework.authtoken",
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "rest_auth.registration",
    "django_countries",
    "corsheaders",
    "django_filters",
    "django_mysql",
    # Cron - comentado porque no se usa
    # "django_crontab",
    # Social - comentado porque no se usa
    # "social_django",
    "anymail",
]

""" CRON - Comentado porque no se usa para adwords """

# CRON_CLASSES = ["sensai.cron.cronjobs"]
# CRONJOBS = []

import pymysql
pymysql.install_as_MySQLdb()

""" Auth settings """
# Site id for django registration
SITE_ID = 1

# Make JWT Auth the default authentication mechanism for Django
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_jwt.authentication.JSONWebTokenAuthentication",
        # 'rest_framework.authentication.SessionAuthentication',
    ),
    "DEFAULT_THROTTLE_RATES": {"anon": "6/minute"},
}

# Enables django-rest-auth to use JWT tokens instead of regular tokens.
REST_USE_JWT = True
JWT_AUTH = {
    "JWT_PAYLOAD_HANDLER": "sensai.apps.sensaiauth.utils.jwt_custom_payload_handler",
    "JWT_ALLOW_REFRESH": True,
}

# Customize allauth
ACCOUNT_ADAPTER = "sensai.apps.sensaiauth.account.adapter.CustomAccountAdapter"
SOCIALACCOUNT_ADAPTER = (
    "sensai.apps.sensaiauth.socialaccount.adapter.CustomSocialAccountAdapter"
)
ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_USERNAME_REQUIRED = False
ACCOUNT_AUTHENTICATION_METHOD = "email"
ACCOUNT_EMAIL_VERIFICATION = True
ACCOUNT_CONFIRM_EMAIL_ON_GET = True
# The redirect URL is managed by React
ACCOUNT_EMAIL_CONFIRMATION_ANONYMOUS_REDIRECT_URL = "/auth/confirmed"
ACCOUNT_EMAIL_SUBJECT_PREFIX = "[Sensai Metrics] "
AUTHENTICATION_BACKENDS = (
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
    # "social_core.backends.facebook.FacebookOAuth2",  # Comentado - no necesario para adwords
    # "django.contrib.auth.backends.ModelBackend",
)

# Extend restauth serializer
REST_AUTH_SERIALIZERS = {
    "USER_DETAILS_SERIALIZER": "sensai.apps.base.serializers.UserDetailsSerializer",
}
""" /Auth settings """

CORS_ORIGIN_ALLOW_ALL = True

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    # 'django.middleware.csrf.CsrfViewMiddleware',
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    # "social_django.middleware.SocialAuthExceptionMiddleware",  # Comentado - no necesario para adwords
    "sensai.apps.base.middleware.DeleteUnusedCookies",
    "sensai.apps.sensaiauth.middleware.CompanySelectionMiddleware",
]

SESSION_SERIALIZER = "django.contrib.sessions.serializers.PickleSerializer"

ROOT_URLCONF = "sensai.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": ["templates", "templates/transaction/email"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                # "social_django.context_processors.backends",  # Comentado - no necesario para adwords
                # "social_django.context_processors.login_redirect",  # Comentado - no necesario para adwords
            ],
        },
    },
]

DAILY_ERROR_REPORT_RECIPIENTS = []

WSGI_APPLICATION = "sensai.wsgi.application"

# Database
# https://docs.djangoproject.com/en/2.1/ref/settings/#databases

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": os.environ.get("BD_SQL"),
        "USER": os.environ.get("USER_SQL"),
        "PASSWORD": os.environ.get("PASSWORD_SQL"),
        "HOST": os.environ.get("HOST_SQL"),
        "PORT": os.environ.get("PORT_SQL"),
        "CONN_MAX_AGE": 3600,
        "OPTIONS": {"init_command": "SET sql_mode='STRICT_TRANS_TABLES'"},
    }
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

SILENCED_SYSTEM_CHECKS = [
    "django_mysql.W003",
]

MONGO_DB = {
    "HOST": os.environ.get("MONGO_HOST_SM"),
    "USER": os.environ.get("MONGO_USER_SM"),
    "PORT": os.environ.get("MONGO_PORT_SM", ""),
    "PASS": os.environ.get("MONGO_PASS_SM"),
}

MONGO_URI = f"mongodb+srv://{MONGO_DB['USER']}:{MONGO_DB['PASS']}@{MONGO_DB['HOST']}/?retryWrites=true&w=majority"

TESTING = 'test' in sys.argv or 'pytest' in sys.modules
if TESTING:
    from testcontainers.core.container import DockerContainer

    mongo_username = "testing"
    mongo_password = "pass123"

    mongo_container = DockerContainer("mongo:latest") \
    .with_env("MONGO_INITDB_ROOT_USERNAME", mongo_username) \
    .with_env("MONGO_INITDB_ROOT_PASSWORD", mongo_password) \
    .with_exposed_ports(27017) \
    .with_bind_ports(27017, 27017)

    mongo_container.start()

    mongo_host = mongo_container.get_container_host_ip()
        
    MONGO_DB = {
            "HOST": mongo_host,
            "PORT": 27017,
            "USER": mongo_username,
            "PASS": mongo_password
        }

    MONGO_URI = f"mongodb://{MONGO_DB['USER']}:{MONGO_DB['PASS']}@{MONGO_DB['HOST']}:{MONGO_DB['PORT']}/?retryWrites=true&w=majority"

# Password validation
# https://docs.djangoproject.com/en/2.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# Internationalization
# https://docs.djangoproject.com/en/2.1/topics/i18n/

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_L10N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/2.1/howto/static-files/

STATIC_URL = "/static/"

MEDIA_URL = "/media/"

MEDIA_ROOT = os.path.join(BASE_DIR, "media")

# CHARGEBEE

CB_KEY = os.environ.get("CB_KEY")
CB_SITE = os.environ.get("CB_SITE")

# CUSTOMER LIFETIME VALUE

CLV_HOST = os.environ.get("CLV_HOST")

# MAILING

EMAIL_HOST = os.environ.get("EMAIL_HOST")
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD")
EMAIL_PORT = os.environ.get("EMAIL_PORT")
EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS")
DEFAULT_FROM_EMAIL = os.environ.get("FROM_EMAIL")
EMAIL_BACKEND = "anymail.backends.mandrill.EmailBackend"
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'

ANYMAIL = {
    "MANDRILL_API_KEY": os.environ.get("EMAIL_HOST_PASSWORD"),
}
# Woocommerce

WOOCOMMERCE_HOST = os.environ.get("WOOCOMMERCE_HOST")

# ----------------------------------------------------------------- #
# ADWORDS
# ----------------------------------------------------------------- #

TMP_PATH_ADWORDS = os.environ.get("TMP_PATH_ADWORDS")
DEV_TOKEN_ADWORDS = os.environ.get("DEV_TOKEN_ADWORDS")
VERSION_GA_ADWORDS = os.environ.get("VERSION_GA_ADWORDS")


# ----------------------------------------------------------------- #
# ANALYTICS
# ----------------------------------------------------------------- #
ANALYTICS_CLIENT_ID = os.environ.get("ANALYTICS_CLIENT_ID_SM")
ANALYTICS_CLIENT_SECRET = os.environ.get("ANALYTICS_SECRET_SM")
ANALYTICS_REDIRECT_URI = os.environ.get("ANALYTICS_REDIRECT_URI")
ANALYTICS_SCOPES = ["https://www.googleapis.com/auth/analytics"]


# ----------------------------------------------------------------- #
# ADWORDS
# ----------------------------------------------------------------- #
ADWORDS_CLIENT_ID = os.environ.get("ADWORDS_CLIENT_ID_SM")
ADWORDS_CLIENT_SECRET = os.environ.get("ADWORDS_SECRET_SM")
ADWORDS_REDIRECT_URI = os.environ.get("ADWORDS_REDIRECT_URI")
ADWORDS_REFRESH_TOKEN = os.environ.get("ADWORDS_REFRESH_TOKEN")
ADWORDS_CUSTOMER_ID = os.environ.get("ADWORDS_CUSTOMER_ID")
ADWORDS_SCOPES = ["https://www.googleapis.com/auth/adwords"]
MERCHANT_SCOPES = ["https://www.googleapis.com/auth/content"]

# ----------------------------------------------------------------- #
# FACEBOOK
# ----------------------------------------------------------------- #

HOST_FACEBOOK_AUDIENCE = os.environ.get("HOST_FACEBOOK_AUDIENCE")

FACEBOOK_APP_ID = os.environ.get("FACEBOOK_APP_ID")
FACEBOOK_APP_SECRET = os.environ.get("FACEBOOK_APP_SECRET")
FACEBOOK_URI_CALLBACK = os.environ.get("FACEBOOK_URI_CALLBACK")
FACEBOOK_SCOPES = "ads_read,ads_management"
FACEBOOK_STATE = "{st=statesensai,ds=dmetricss}"

# ----------------------------------------------------------------- #
# MAILCHIMP
# ----------------------------------------------------------------- #

MAILCHIMP_APP_K = os.environ.get("MAILCHIMP_APP_K")
MAILCHIMP_APP_S = os.environ.get("MAILCHIMP_APP_S")
MAILCHIMP_URI_CALLBACK = os.environ.get("MAILCHIMP_URI_CALLBACK")


# ----------------------------------------------------------------- #
# HUBSPOT
# ----------------------------------------------------------------- #

HUBSPOT_CLIENT_ID = os.environ.get("HUBSPOT_CLIENT_ID")
HUBSPOT_REDIRECT_URL = os.environ.get("HUBSPOT_REDIRECT_URL")
HUBSPOT_CLIENT_SECRET = os.environ.get("HUBSPOT_CLIENT_SECRET")
HUBSPOT_SCOPES = os.environ.get("HUBSPOT_SCOPES", "contacts+content+automation+oauth")


# ----------------------------------------------------------------- #
# SHOPIFY
# ----------------------------------------------------------------- #

SF_APP_K = os.environ.get("SF_APP_K")
SF_APP_S = os.environ.get("SF_APP_S")
SF_API_VERSION = os.environ.get("SF_API_VERSION")
SF_CALLBACK_URL = os.environ.get("SF_CALLBACK_URL")
SF_CHARGE_CALLBACK = os.environ.get("SF_CHARGE_CALLBACK")
SHOPIFY_TEST_CHARGE = True

# ----------------------------------------------------------------- #
# TRACKER
# ----------------------------------------------------------------- #

TRACKER_HOST = os.environ.get("TRACKER_HOST")

TRACKER_HOST_MGMT = os.environ.get("TRACKER_HOST_MGMT")

CUSTOMER_JOURNEY_HOST = os.environ.get("CUSTOMER_JOURNEY_HOST")

BUDGET_ALLOCATION_HOST = os.environ.get("BUDGET_ALLOCATION_HOST")

# ----------------------------------------------------------------- #
# SENSAI API
# ----------------------------------------------------------------- #

SENSAI_API_HOST = os.environ.get("SENSAI_API_HOST")
SENSAI_API_SU_TOKEN = os.environ.get("SENSAI_API_SU_TOKEN")

# MAGENTO

MAGENTO_CALLBACK_URL = os.environ.get("MAGENTO_CALLBACK_URL")

CLV_REFACT_HOST = os.environ.get("CLV_REFACT_HOST")
CLV_CALCULATE_HOST = os.environ.get("CLV_CALCULATE_HOST")
CUSTOM_LIST_HOST = os.environ.get("CUSTOM_LIST_HOST")

# FRONTEND SETTINGS
FRONT_HOST = os.environ.get("FRONT_HOST")

# CURRENCY UTILS
CURRENCY_API_KEY = os.environ.get("CURRENCY_API_KEY")

# SQS TRIGGER URL
SQS_TRIGGER_URL = os.environ.get("SQS_TRIGGER_URL")


import boto3

AWS_REGION_NAME = os.environ.get("AWS_REGION_NAME")

boto3_logs_client = boto3.client("logs", region_name=AWS_REGION_NAME)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': True,
    "formatters": {
        "precise": {
            "format": "[%(levelname)s %(asctime)s] {%(pathname)s:%(lineno)d} - %(message)s"
        }
    },
    'root': {
        'level': 'INFO',
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'django': {
            'level': 'INFO',
            'handlers': ['console'],
            'propagate': True
        }
    }
}