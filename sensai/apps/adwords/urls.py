""" Adwords url endpoints """
from django.conf.urls import url, include
from rest_framework.routers import DefaultRouter
from .views import (InstallAdwordsView, 
                    OAuthAdwordsView, 
                    GetAdwordsDataView, 
                    CustomersView,
                    CurrentConversionType,
                    ConversionTypes,
                    SendConversionType, 
                    AutoConversionType,
                    UpdateAdwordsDataView,
                    BudgetView,
                    MerchantCenterView,
                    UserListView,
                    CampaignConfigView,
                    AssetView,
                    CampaignBuilderView,
                    UploadAdImageView,
                    MccInviteView,
                    LocationViewSet,
                    CampaignView,
                    ReportsView,
                    ConversionTrackerView,
                    AdGroupView,
                    AdGroupAdView,
                    AdView,
                    AdGroupCriterionView,
                    AdGroupBidModifierView,
                    ConstantDataView,
                    ImageDimensionsView,
                    CustomerDetailsView,
                    ProductPartitionBuilderView)



# Create a router and register our viewsets with it.
router = DefaultRouter()
router.register(r'locations', LocationViewSet)

urlpatterns = [
    url(r'', include(router.urls)),
    url(r'install', InstallAdwordsView.as_view()),
    url(r'callback', OAuthAdwordsView.as_view()),
    url(r'get-data', GetAdwordsDataView.as_view()),
    url(r'update-data', UpdateAdwordsDataView.as_view()),
    url(r'customers', CustomersView.as_view()),
    url(r'conversion-types', ConversionTypes.as_view()),
    url(r'current-conversion-type', CurrentConversionType.as_view()),
    url(r'send-conversion-type', SendConversionType.as_view()),
    url(r'auto-conversion-type', AutoConversionType.as_view()),
    url(r'get-budgets', BudgetView.as_view()),
    url(r'get-assets', AssetView.as_view()),
    url(r'get-merchant-ids', MerchantCenterView.as_view()),
    url(r'get-user-lists', UserListView.as_view()),
    url(r'get-campaign-options', CampaignConfigView.as_view()),
    url(r'build-campaign', CampaignBuilderView.as_view()),
    url(r'upload-ad-image', UploadAdImageView.as_view()),
    url(r'get-image-dimensions', ImageDimensionsView.as_view()),
    url(r'mcc-invite', MccInviteView.as_view()),
    url(r'get-campaigns', CampaignView.as_view()),
    url(r'get-adgroups', AdGroupView.as_view()),
    url(r'get-adgroup-ads', AdGroupAdView.as_view()),
    url(r'get-ads', AdView.as_view()),
    url(r'get-adgroup-criterions', AdGroupCriterionView.as_view()),
    url(r'get-adgroup-bid-modifiers', AdGroupBidModifierView.as_view()),
    url(r'get-constant-data', ConstantDataView.as_view()),
    url(r'get-reports', ReportsView.as_view()),
    url(r'product-partition', ProductPartitionBuilderView.as_view()),
    url(r'get-customer-details', CustomerDetailsView.as_view()),
    url(r'conversion-tracker', ConversionTrackerView.as_view()),

]
