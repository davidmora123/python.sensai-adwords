""" Adwords related views """
import json
import logging
from PIL import Image

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from google.ads.googleads.errors import GoogleAdsException
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from django.conf import settings

from oauth2client.client import OAuth2WebServerFlow

from sensai.apps.base.models import Integration as integration
from sensai.apps.adwords.reports import GetReportsAd
from sensai.apps.adwords.reports import AdwordsData
from sensai.apps.adwords.conversion_type import AdwordsSM
from sensai.apps.base.models import User

from .adwords_client import AdwordsClient
from .budget import Budget
from .asset import Asset
from .user_list import UserList
from .campaign import Campaign
from .media_service import MediaService
from .campaign_builder import CampaignBuilder
from .managed_customer import ManagedCustomer
from .adgroup import AdGroup
from .conversion_tracker import ConversionTracker
from .adgroup_ad import AdGroupAd
from .ad import Ad
from .adgroup_criterion import AdGroupCriterion
from .adgroup_bid_modifier import AdGroupBidModifier
from .constant_data import ConstantData
from .customer import Customer
from .product_partition_builder import ProductPartitionBuilder

from .serializers import LocationSerializer
from .models import Location
from .report_data import ReportData

import os
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile

from sensai.apps.base.company_user_permissions import CompanyAdminPermission

LOGGER = logging.getLogger("sensai")


def update_adwords_credentials(company, key, value):
    adwords_integration = integration.objects.get(company_id=company.id, name="adwords")
    credentials = json.loads(adwords_integration.credentials)
    credentials[key] = value
    adwords_integration.credentials = json.dumps(credentials)
    adwords_integration.save()
    return adwords_integration


class InstallAdwordsView(APIView):
    permission_classes = (permissions.IsAuthenticated, CompanyAdminPermission)

    def post(self, request):
        """
        Gets adwords' oauth url
        """
        flow = OAuth2WebServerFlow(
            client_id=settings.ADWORDS_CLIENT_ID,
            client_secret=settings.ADWORDS_CLIENT_SECRET,
            scope=settings.ADWORDS_SCOPES + settings.MERCHANT_SCOPES,
            redirect_uri=settings.ADWORDS_REDIRECT_URI,
            access_type="offline",
            prompt="consent",
        )
        auth_uri = flow.step1_get_authorize_url()
        return Response(auth_uri)


class OAuthAdwordsView(APIView):

    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        """
        Retrieve and save adwords credentias
        """
        try:
            code = request.data["code"]
            flow = OAuth2WebServerFlow(
                client_id=settings.ADWORDS_CLIENT_ID,
                client_secret=settings.ADWORDS_CLIENT_SECRET,
                scope=settings.ADWORDS_SCOPES + settings.MERCHANT_SCOPES,
                redirect_uri=settings.ADWORDS_REDIRECT_URI,
                access_type="offline",
                include_granted_scopes="true",
            )
            credentials = flow.step2_exchange(code)

            company = request.user.company
            if integration.objects.filter(
                company_id=company.id, name="adwords"
            ).exists():
                adwords_integration = integration.objects.get(
                    company_id=company.id, name="adwords"
                )
                adwords_integration.credentials = credentials.to_json()
                adwords_integration.save()
            else:
                i = integration(
                    company=company,
                    name="adwords",
                    kind="P",
                    credentials=credentials.to_json(),
                )
                i.save()

            data_retrieval = GetReportsAd(company)
            return Response(data_retrieval.get_all_customer_ids())
        except Exception as error:
            return Response(error.args, status.HTTP_500_INTERNAL_SERVER_ERROR)


class GetAdwordsDataView(APIView):
    """ Adwords data retrieval from integrations page """

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        """ Get all data and store it at MongoDB"""
        try:
            user = request.user
            data_retrieval = AdwordsData(company=user.company, user_id=user.id)
            process_id = data_retrieval.get_all_data()

            return Response({"process_id": process_id})
        except Exception as error:
            return Response(error.args, status.HTTP_400_BAD_REQUEST)


class UpdateAdwordsDataView(APIView):
    """ Adwords data retrieval from integrations page """

    permission_classes = (permissions.AllowAny,)

    def get(self, request):
        """ Get all data and store it at MongoDB"""
        try:
            user = User.objects.get(id=1881)
            data_retrieval = AdwordsData(company=user.company, user_id=user.id)
            process_id = data_retrieval.update_data()

            return Response({"process_id": process_id})
        except Exception as error:
            return Response(error.args, status.HTTP_400_BAD_REQUEST)


class MccInviteView(APIView):
    def get(self, request):
        # TODO: Check directly with Google Ads if the account is
        # is being managed by Sensai's MCC
        company = request.user.company
        adwords_integration = integration.objects.get(
            company_id=company.id, name="adwords"
        )
        credentials = json.loads(adwords_integration.credentials)
        if "managed" in credentials:
            return Response({"managed": credentials["managed"]})
        return Response({"managed": False})

    def post(self, request):
        company = request.user.company
        self.accept_manage_invitation(company)

        return Response(status=status.HTTP_204_NO_CONTENT)

    @staticmethod
    def accept_manage_invitation(company):
        adwords_client = AdwordsClient(company.collection, True)
        try:
            manager_managed_customer = ManagedCustomer(
                adwords_client.manager_managed_customer_service,
                adwords_client.credentials["customer_id"],
            )
            manager_managed_customer.extend_invitation()

            client_managed_customer = ManagedCustomer(
                adwords_client.client_managed_customer_service,
                adwords_client.credentials["customer_id"],
            )
            client_managed_customer.accept_invitation()
            update_adwords_credentials(company, "managed", True)
        except GoogleAdsException as error:
            if any(e.reason == "ALREADY_MANAGED_BY_THIS_MANAGER" for e in error.errors):
                update_adwords_credentials(company, "managed", True)


class CustomersView(APIView):
    """
    Allows user to select a Google Analytics specific account
    """

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        try:
            company = request.user.company
            data_retrieval = GetReportsAd(company)
            return Response(data_retrieval.get_all_customer_ids())
        except Exception as error:
            return Response(error.args, status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self, request):
        """
        Save user view id selection
        """
        try:
            company = request.user.company
            adwords_integration = update_adwords_credentials(
                company, "customer_id", request.data["customer_id"]
            )
            try:
                MccInviteView().accept_manage_invitation(company)
            except Exception as error:
                LOGGER.error("Accept manage invitarion error: %s", str(error))

            return Response(
                {
                    "message": "Integration updated",
                    "integration_id": adwords_integration.id,
                }
            )
        except Exception as error:
            return Response(
                {"message": str(error), "integration_id": adwords_integration.id},
                status.HTTP_400_BAD_REQUEST,
            )


class ConversionTypes(APIView):
    """
    Return all conversion types from adwords data
    """

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        try:
            company = request.user.company
            conversion_types = AdwordsSM(company).conversion_types
            return Response(conversion_types)
        except Exception as error:
            return Response(error.args, status.HTTP_500_INTERNAL_SERVER_ERROR)


class CurrentConversionType(APIView):
    """
    Return current conversion types from adwords data
    """

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        try:
            company = request.user.company
            current_conversion_type = AdwordsSM(company).current_conversion_type
            return Response(current_conversion_type)
        except Exception as error:
            return Response(error.args, status.HTTP_500_INTERNAL_SERVER_ERROR)


class SendConversionType(APIView):
    """
    Send conversion type to company data
    """

    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        try:
            company = request.user.company
            conversion_type = request.data["conversion_type"]
            AdwordsSM(company).send_conversion_type(conversion_type)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Exception as error:
            return Response(error.args, status.HTTP_500_INTERNAL_SERVER_ERROR)


class AutoConversionType(APIView):
    """
    Send conversion type to company data
    """

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):

        try:
            company = request.user.company

            AdwordsSM(company).auto_select_conversion_type()

            return Response()

        except Exception as error:

            return Response(error, status.HTTP_500_INTERNAL_SERVER_ERROR)


class BudgetView(APIView):
    def get(self, request):
        company = request.user.company
        budget_service = AdwordsClient(company, True).budget_service
        budgets = Budget(budget_service).get_budgets()
        return Response({"budgets": budgets})

    def post(self, request):
        company = request.user.company
        data = request.data
        budget_service = AdwordsClient(company, True).budget_service
        budget = Budget(budget_service).create_budget(data)
        return Response(budget)


class MerchantCenterView(APIView):
    def get(self, request):
        company = request.user.company
        merchant_ids = AdwordsClient(company, True).get_merchant_ids()
        return Response({"merchant_ids": merchant_ids})


class UserListView(APIView):
    def get(self, request):
        company = request.user.company
        user_list_service = AdwordsClient(company, True).user_list_service
        user_lists = UserList(user_list_service).get_user_lists()
        return Response({"user_lists": user_lists})

    def post(self, request):
        company = request.user.company
        adwords_client = AdwordsClient(company, True)
        user_list_service = adwords_client.user_list_service
        conversion_tracker_service = adwords_client.conversion_tracker_service
        conversion_types = ConversionTracker(
            conversion_tracker_service
        ).get_conversion_types()
        new_user_lists = UserList(user_list_service).create_user_list(conversion_types)
        return Response(new_user_lists)


class CampaignConfigView(APIView):
    def get(self, request):
        campaign_type = (request.GET.get("campaign_type", ""),)
        company = request.user.company
        client = AdwordsClient(company, True)
        campaign_service = client.campaign_service
        budget_service = client.budget_service
        campaign = Campaign(campaign_service, campaign_type[0], budget_service)
        return Response(
            {
                "campaign_status": campaign.get_status_options(),
                "campaign_bidding": campaign.get_bidding_options(),
                "product_dimensions": campaign.get_product_dimensions(),
                "bid_adjustment_criterions": campaign.get_platform_bid_criterions(),
                "bidding_scheme_options": campaign.get_bidding_scheme_options(),
                "budget_delivery_method": campaign.get_budget_delivery_method(),
                "edition_fields": campaign.get_edition_fields(),
                "product_dimensions_options": campaign.get_product_dimensions_options(),
                "product_dimensions_by_campaign": campaign.get_product_dimensions_by_campaign_type(),
            }
        )


class AssetView(APIView):
    def get(self, request):
        company = request.user.company
        asset_service = AdwordsClient(company, True).asset_service
        asset = Asset(asset_service)
        return Response({"assets": asset.get_assets()})


class CampaignBuilderView(APIView):
    def post(self, request):
        data = request.data
        company = request.user.company
        client = AdwordsClient(company, True)
        try:
            campaign = CampaignBuilder(
                data["campaign_type"], client, company
            ).build_campaign(data)
        except GoogleAdsException as error:
            errors = error.errors
            error = [
                {"message": error.errorString, "trigger": error.trigger}
                for error in errors
            ]
            return Response(error[0], status=400)
        return Response(campaign)


class UploadAdImageView(APIView):
    def post(self, request):

        is_asset = request.data["is_asset"]

        image = request.FILES["image"]

        path = default_storage.save(image.name, ContentFile(image.read()))
        full_path = os.path.join(settings.MEDIA_ROOT, path)
        company = request.user.company.company
        with open(full_path, "rb") as f:
            contents = f.read()
        if is_asset:
            service = AdwordsClient(company, True).asset_service
            asset = Asset(service).upload_image(contents)
        else:
            service = AdwordsClient(request.user.company, True).media_service
            asset = MediaService(service).upload_image(contents)

        return Response({"assetId": asset})


class ImageDimensionsView(APIView):
    def post(self, request):

        image = request.FILES["image"]
        path = default_storage.save(image.name, ContentFile(image.read()))
        full_path = os.path.join(settings.MEDIA_ROOT, path)
        with Image.open(full_path) as img:
            width, height = img.size

        return Response({"width": width, "height": height})


class LocationViewSet(viewsets.ModelViewSet):

    queryset = Location.objects.all()
    serializer_class = LocationSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["target_type", "name"]


class CampaignView(APIView):
    def get(self, request):
        company = request.user.company
        client = AdwordsClient(company, True)
        campaign_service = client.campaign_service
        budget_service = client.budget_service
        campaigns = Campaign(campaign_service, None, budget_service).get_campaigns()
        return Response(campaigns)

    def post(self, request):
        data = request.data
        company = request.user.company
        client = AdwordsClient(company, True).campaign_service
        campaign = Campaign(client, data["campaign_type"], None)
        budget_id = None
        if "budget" in data["data"]:
            bugdet_service = AdwordsClient(company, True).budget_service
            budget = Budget(bugdet_service)
            budget_id = getattr(budget, f'edit_{data["campaign_type"]}_budget')(
                data["data"]["budget"]
            )["budgetId"]
        res = getattr(campaign, f"edit_{data['campaign_type']}_campaign")(
            data["data"], budget_id
        )
        return Response({"campaign": res, "budget_id": budget_id})


class AdGroupView(APIView):
    def get(self, request):
        company = request.user.company
        client = AdwordsClient(company, True).adgroup_service
        adgroups = AdGroup(client).get_adgroups()
        return Response(adgroups)

    def post(self, request):
        data = request.data
        client = AdwordsClient(request.user.company, True).adgroup_service
        adgroup_service = AdGroup(client)
        res = getattr(adgroup_service, f"create_{data['campaign_type']}_adgroup")(
            data["campaign_id"], data["adgroup"]
        )
        return Response(res)


class AdGroupAdView(APIView):
    def get(self, request):
        client = AdwordsClient(request.user.company, True).adgroupad_service
        asset_service = AdwordsClient(request.user.company, True).asset_service
        ads = AdGroupAd(client, asset_service, request.user.company).get_ads()
        return Response("ok")

    def post(self, request):
        data = request.data
        client = AdwordsClient(request.user.company, True).adgroupad_service
        asset_service = AdwordsClient(request.user.company, True).asset_service
        ad_service = AdGroupAd(client, asset_service, request.user.company)
        res = getattr(ad_service, f"create_{data['campaign_type']}_ad")(
            data["adgroup_id"], data["ad"]
        )
        return Response(res)


class AdView(APIView):
    def get(self, request):
        client = AdwordsClient(request.user.company, True).ad_service
        ads = Ad(client).get_ads()
        return Response("ok")


class AdGroupCriterionView(APIView):
    def get(self, request):
        client = AdwordsClient(request.user.company, True).adgroup_criterion_service
        criterions = AdGroupCriterion(client).get_criterions()
        return Response(criterions)


class AdGroupBidModifierView(APIView):
    def get(self, request):
        client = AdwordsClient(request.user.company, True).adgroup_criterion_service
        # adgroup_bid_modifiers = AdGroupBidModifier(client).map()
        adgroup_bid_modifiers = AdGroupBidModifier(client).get_adgroup_bid_modifiers()
        return Response(adgroup_bid_modifiers)


class ConstantDataView(APIView):
    def get(self, request):
        criterion = request.GET.get("criterion", "")
        client = AdwordsClient(request.user.company, True).constant_data_service
        constant_data = ConstantData(client, criterion).get_constant_data()
        return Response(constant_data)


class ReportsView(APIView):
    def get(self, request):
        report = request.GET.get("report", "")
        start_date = request.GET.get("start_date", "")
        end_date = request.GET.get("end_date", "")
        company = request.user.company

        report_data = ReportData(company, start_date, end_date)
        data = getattr(report_data, f"get_{report}_data")()

        return Response(data)


class ConversionTrackerView(APIView):
    def get(self, request):
        client = AdwordsClient(request.user.company, True).conversion_tracker_service
        conversion_types = ConversionTracker(client).get_conversion_types()
        return Response(conversion_types)


class CustomerDetailsView(APIView):
    def get(self, request):
        client = AdwordsClient(request.user.company, True)
        customer_service = client.customer_service
        customers = Customer(customer_service).get_customers()
        return Response(customers)

    def post(self, request):
        data = request.data
        client = AdwordsClient(request.user.company, True)
        customer_id = client.credentials["customer_id"]
        customer_service = client.customer_service
        customer = Customer(customer_service).edit_customer(customer_id, data)
        return Response(customer)


class ProductPartitionBuilderView(APIView):
    def post(self, request):
        data = request.data
        client = AdwordsClient(request.user.company, True)
        adgroup_criterion_service = client.adgroup_criterion_service
        product_partition_builder = ProductPartitionBuilder(
            adgroup_criterion_service, -1, [], data["adgroup_id"]
        )

        partition_tree = product_partition_builder.send_tree(data["partition"])
        return Response(partition_tree)
