from . import views
from django.conf.urls import url, include
from .api import CompanyViewSet, UserViewSet, PaidSourceViewSet
from .models import CompanyConfig, User
from .views import CompanyConfigViewSet, UserFilterCompany, CompanyDetailsViewSet, CurrencyConversionView
from rest_framework.routers import DefaultRouter

# Create a router and register our viewsets with it.
router = DefaultRouter()
router.register(r'companies', CompanyViewSet)
router.register(r'users', UserViewSet)
router.register(r'paid_sources', PaidSourceViewSet)
router.register(r'company-details', CompanyDetailsViewSet, basename="company-details")
router.register(r'shop-config', CompanyConfigViewSet, basename='shop-config')

urlpatterns = [
    url(r'^api/', include(router.urls)),
    url(r'^user/$', views.UserDetail.as_view()),
    url(r'^check-status/$', views.ProcessStatusView.as_view()),
    url(r'^check-integration-status/$', views.IntegrationStatusView.as_view()),
    url(r'^remove-integration/$', views.RemoveIntegrationsAndDataView.as_view()),
    # url(r'^check-summaries-status/$', views.SummariesStatusView.as_view()),  # Comentado - no disponible
    url(r'^integrations-ready/$', views.IntegrationsReadyView.as_view()),
    url(r'^remove-company/$', views.CompanyRemovalView.as_view()),
    url(r'^remove-account/$', views.AccountRemovalView.as_view()),
    # url(r'^delete-dup-orders/$', views.DuplicateOrdersView.as_view()),  # Comentado - no disponible
    url(r'^company_users/$', views.UserFilterCompany.as_view()),
    url(r'^convert-currency/$', views.CurrencyConversionView.as_view()),
]
