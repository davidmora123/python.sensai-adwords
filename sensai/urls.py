"""
    Sensai URL Configuration
"""
from django.urls import path, include
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("auth/", include("sensai.apps.sensaiauth.urls")),
    path("admin/", admin.site.urls),
    path("", include("sensai.apps.base.urls")),
    path("adwords/", include("sensai.apps.adwords.urls")),
    # URLs comentadas - no necesarias para adwords
    # path("", include("sensai.apps.register.urls")),
    # path("", include("sensai.apps.payment.urls")),
    # path("", include("sensai.apps.clv.urls")),
    # path("", include("sensai.apps.klaviyo.urls")),
    # path("", include("sensai.apps.integrations.urls")),
    # path("shopify/", include("sensai.apps.shopify.urls")),
    # path("woocommerce/", include("sensai.apps.woocommerce.urls")),
    # path("stats/", include("sensai.apps.stats.urls")),
    # path("insights/", include("sensai.apps.insights.urls")),
    # path("mails/", include("sensai.apps.mails.urls")),
    # path("", include("sensai.apps.tracker.urls")),
    # path("", include("sensai.apps.summary.urls")),
    # path("hubspot/", include("sensai.apps.hubspot.urls")),
    # path("facebook/", include("sensai.apps.facebook.urls")),
    # path("mailchimp/", include("sensai.apps.mailchimp.urls")),
    # path("analytics/", include("sensai.apps.analytics.urls")),
    # path("analyticsV4/", include("sensai.apps.analyticsV4.urls")),
    # path("", include("sensai.apps.marketing.urls")),
    # path("customer_journey/", include("sensai.apps.customer_journey.urls")),
    # path("budget-allocation/", include("sensai.apps.budget_allocation.urls")),
    # path("qa/", include("sensai.apps.qa.urls")),
    # path("customer_dashboar/", include("sensai.apps.custom_dashboard.urls")),
    # path("shop/", include("sensai.apps.api.urls")),
    # path("clv_restructuring/", include("sensai.apps.clv.urls")),
    # path("categories/", include("sensai.apps.categories.urls")),
    # path("management/", include("sensai.apps.management.urls")),
    # path("vtex/", include("sensai.apps.vtex_ops.urls")),
    # path("payments/", include("sensai.apps.payments_methods.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
