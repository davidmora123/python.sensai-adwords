""" General views """
import json
import logging

from django.http import Http404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet, mixins
from rest_framework import viewsets, permissions, status

from sensai.apps.base.models import (
    User,
    Integration,
    CompanyConfig,
    UserCompany,
    Company,
)
from sensai.apps.base.serializers import (
    UserDetailsSerializer,
    ProcessStatusSerializer,
    CompanyDetailsSerializer,
    CompanyConfigSerializer,
    UserDetailsCompanySerializer,
    UserCompaniesSerializer,
    CompanySerializer,
)

from .company_user_permissions import CompanyAdminPermission
from sensai.apps.base.models import Process
from sensai.apps.utils.mongo_utils import MakeConsultSM
from sensai.apps.adwords.reports import AdwordsData
from sensai.apps.utils.currency_source_converter import SourceCurrencyConverter
from django.core.mail import send_mail
from django.conf import settings

LOGGER = logging.getLogger("sensai")

PROCESS_NAMES = {
    "adwords": "get_adwords_data",
}

DATA_CLASSES = {
    "adwords": AdwordsData,
}


class UserDetail(APIView):
    """
    Retrieve user and company details
    """

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        try:
            user = request.user
            serializer = UserDetailsSerializer(user)
            return Response(serializer.data)
        except User.DoesNotExist:
            raise Http404


class IntegrationStatusView(APIView):
    """
    Retrieve processes with "in_process" status for company
    """

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        """ Called each time integrations view loads """

        process_names = PROCESS_NAMES

        try:
            company = request.user.company
            company_details = CompanyDetailsSerializer(company)
            integrations = company_details.data["integrations"]

            data_integrations = list(set(integrations) & set(process_names.keys()))

            integration_status = list()
            for integration in data_integrations:
                process_name = process_names[integration]
                if self.integration_has_process(company, process_name):
                    integration_status.append(
                        {
                            "integration": integration,
                            "status": self.get_last_process_status(
                                company, process_name
                            ),
                        }
                    )
                else:
                    integration_status.append(
                        {"integration": integration, "status": "pending"}
                    )
            return Response(integration_status)
        except Exception as error:
            return Response(str(error), status.HTTP_500_INTERNAL_SERVER_ERROR)

    @staticmethod
    def integration_has_process(company, process_name):
        """ Check if integration has process in process table """
        return Process.objects.filter(name=process_name, company_id=company.id).exists()

    @staticmethod
    def get_last_process_status(company, process_name):
        """ Return last status name """
        last_process = Process.objects.filter(
            name=process_name, company_id=company.id
        ).latest("updated_at")
        return last_process.status.status


class ProcessStatusView(APIView):
    """
    Retrieve user and company details
    """

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        try:
            company = request.user.company
            serializer = ProcessStatusSerializer(company)
            return Response(serializer.data)
        except User.DoesNotExist:
            content = "Can't get company status data"
            return Response(content, status.HTTP_400_BAD_REQUEST)


# class SummariesStatusView(APIView):  # Comentado - depende de SummaryTrigger que requiere otros módulos
#     """
#     Retrieve user and company details
#     """
#
#     permission_classes = (permissions.IsAuthenticated,)
#
#     def get(self, request):
#         try:
#             company = request.user.company
#             if SummaryTrigger(company, "").has_completed_processes():
#                 return Response({"status": "completed"})
#             return Response({"status": "pending"})
#         except Exception as error:
#             return Response(error.args, status.HTTP_400_BAD_REQUEST)


class IntegrationsReadyView(APIView):
    """
    Retrieve user and company details
    """

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        company = request.user.company
        if not company.process_set.filter(
            name="make_all_summaries", status_id=3
        ).exists():
            company.process_status = "waiting_data"
            company.save()

        return Response(status=status.HTTP_204_NO_CONTENT)


class RemoveIntegrationsAndDataView(APIView):
    """Manage integrations deletion
    Gets integrations name and removes them from db
    Extends:
        APIView
    """

    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        """ Remove data from mongo and credentials"""

        integration = request.data["integration"]

        delete_data = request.data["delete_data"]

        # if integration == "tracker":  # Comentado - tracker no disponible
        #     tracker_instance = Tracker(user=request.user)
        #     tracker_instance.uninstall()
        #
        # else:

        credentials = request.user.company.credentials

        # self.remove_data(integration, request.user.company)
        self.remove_processes(integration, request.user.company)

        if credentials is not None and credentials != "":
            credentials = json.loads(request.user.company.credentials)
            shop_integrations = [
                "magento2",
                "magento",
                "vtex",
                "shopify",
                "woocommerce",
                "api",
            ]
            # if integration in shop_integrations:  # Comentado - tracker no disponible
            #     tracker_instance = Tracker(user=request.user)
            #     if tracker_instance.has_tracker():
            #         tracker_instance.uninstall()
            #
            #     request.user.company.credentials = ""
            #     request.user.company.platform = None
            #     request.user.company.database = None
            #     request.user.company.save()
            #
            #     if integration in ["magento2", "magento", "vtex"]:  # Comentado - Connector no disponible
            #         Connector(
            #             collection=request.user.company.collection
            #         ).remove_integration()

            if Integration.objects.filter(
                company=request.user.company, name=integration
            ).exists():
                Integration.objects.filter(
                    company=request.user.company, name=integration
                ).delete()

        company_details = CompanyDetailsSerializer(request.user.company)
        integrations = company_details.data["integrations"]

        collection = request.user.company.collection

        conn = MakeConsultSM(request.user.company)

        # Delete summary data
        # if "analytics" in integration and delete_data:  # Comentado - analytics no disponible
        #
        #     version = "universal_analytics" if integration == "analytics" else "analytics_v4"
        #
        #     analytics_remove = {"source": version}
        #
        #     conn.remove(analytics_remove, db_reference="analytics")
        #     conn.remove(analytics_remove, db_reference="analytics_funnel")
        #
        #     summary_remove = {"database_source": "analytics"}
        #     conn.remove(summary_remove, db_reference="summary_tracker")
        #
        #     if UtilsAnalyticsV4.verify_property_id_exists(request.user.company) or UtilsAnalyticsV4.univeral_version_exists(request.user.company):
        #         msg = {"id": request.user.company.id, "action": "make_summary_analytics_full"}
        #         send_messages_sqs(json.dumps(msg))
        #
        # elif (integration in shop_integrations) and delete_data:  # Comentado - shop integrations no disponibles
        #
        #     filter_sm = {"database_source": "orders"}
        #
        #     conn.remove(filter_sm, db_reference="summary_tracker")
        #
        #     conn.drop_database(db_reference=f"{integration}_orders")
        #     conn.drop_database(db_reference=f"{integration}_products")
        #
        # elif integration == "facebook" and delete_data:  # Comentado - facebook no disponible
        #
        #     conn.drop_database(db_reference="facebook")
        #     conn.drop_database(db_reference="facebook_ad_account")
        #     conn.drop_database(db_reference="facebook_adset")
        #     conn.drop_database(db_reference="facebook_audience")

        if integration == "adwords" and delete_data:
            conn.drop_database(db_reference="adwords_account")
            # Restart company data - Comentado porque MakeCompanyData no está disponible
            # MakeCompanyData(request.user.company).make_company_data()

        # Send email
        content = (
            f"RemoveIntegration :  company {collection} integration: {integration}"
        )

        send_mail(
            "[Sensai Metrics] Remove Integration",
            content,
            settings.DEFAULT_FROM_EMAIL,
            settings.DAILY_ERROR_REPORT_RECIPIENTS,
            fail_silently=True,
        )

        return Response({"integrations": integrations})

    @staticmethod
    def remove_data(integration, company):
        """
        Removes all related integration data
        """
        try:
            if integration in DATA_CLASSES.keys():
                data_instance = DATA_CLASSES[integration](company=company)
                data_instance.remove_mongo_data()
        except Exception as error:
            LOGGER.error(
                "Error deleting mongo data for company_id: %i, error: %s",
                company.id,
                str(error),
            )

    @staticmethod
    def remove_processes(integration, company):
        """ Remove all processes related to that integration """
        try:
            if integration in PROCESS_NAMES.keys():
                process_name = PROCESS_NAMES[integration]
                Process.objects.filter(
                    name=process_name, company_id=company.id
                ).delete()
        except Exception as error:
            LOGGER.error(
                "Error deleting processes for company_id: %i, error: %s",
                company.id,
                str(error),
            )


class RemoveIntegrationsView(APIView):
    """Manage integrations deletion
    Gets integrations name and removes them from db
    Extends:
        APIView
    """

    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        """ Remove data from mongo and credentials"""

        integration = request.data["integration"]

        shop = request.user.company.database

        # if integration == "tracker":  # Comentado - Tracker no disponible
        #     tracker_instance = Tracker(user=request.user)
        #     tracker_instance.uninstall()
        #
        # else:

        credentials = request.user.company.credentials

        self.remove_data(integration, request.user.company)
        self.remove_processes(integration, request.user.company)

        if credentials is not None and credentials != "":
            credentials = json.loads(request.user.company.credentials)
            shop_integrations = [
                "magento2",
                "magento",
                "vtex",
                "shopify",
                "woocommerce",
                "api",
            ]
            if integration in shop_integrations:
                request.user.company.credentials = ""
                request.user.company.platform = None
                request.user.company.database = None
                request.user.company.save()

                # While these are platforms integrations we also remove tracker
                # tracker_instance = Tracker(user=request.user)  # Comentado - Tracker no disponible
                # if tracker_instance.has_tracker():
                #     tracker_instance.uninstall()
            if Integration.objects.filter(
                company=request.user.company, name=integration
            ).exists():
                Integration.objects.filter(
                    company=request.user.company, name=integration
                ).delete()

        company_details = CompanyDetailsSerializer(request.user.company)
        integrations = company_details.data["integrations"]

        collection = request.user.company.collection

        integrations_advertising = ["facebook", "adwords"]

        # Delete summary data
        if integration == "analytics":

            conn = MakeConsultSM(collection)

            filter_sm = {"database_source": "analytics"}

            conn.remove(filter_sm, db_reference="summary_tracker")

        elif (
            (integration == "shopify")
            | (integration == "shop")
            | (integration == "woocommerce")
        ):

            conn = MakeConsultSM(collection)

            filter_sm = {"database_source": "orders"}

            conn.remove(filter_sm, db_reference="summary_tracker")
        elif integration in integrations_advertising:
            # Restart company data - Comentado porque MakeCompanyData no está disponible
            # MakeCompanyData(collection, shop).make_company_data()
            pass

        # Send email
        content = (
            f"RemoveIntegration :  company {collection} integration: {integration}"
        )

        send_mail(
            "[Sensai Metrics] Remove Integration",
            content,
            settings.DEFAULT_FROM_EMAIL,
            settings.DAILY_ERROR_REPORT_RECIPIENTS,
            fail_silently=True,
        )

        return Response({"integrations": integrations})

    @staticmethod
    def remove_data(integration, company):
        """
        Removes all related integration data
        """
        try:
            if integration in DATA_CLASSES.keys():
                data_instance = DATA_CLASSES[integration](company=company)
                data_instance.remove_mongo_data()
        except Exception as error:
            LOGGER.error(
                "Error deleting mongo data for company_id: %i, error: %s",
                company.id,
                str(error),
            )

    @staticmethod
    def remove_processes(integration, company):
        """ Remove all processes related to that integration """
        try:
            if integration in PROCESS_NAMES.keys():
                process_name = PROCESS_NAMES[integration]
                Process.objects.filter(
                    name=process_name, company_id=company.id
                ).delete()
        except Exception as error:
            LOGGER.error(
                "Error deleting processes for company_id: %i, error: %s",
                company.id,
                str(error),
            )


class CompanyRemovalView(APIView):

    permission_classes = (
        permissions.IsAuthenticated,
        CompanyAdminPermission,
    )

    def delete(self, request):
        company = request.user.company
        company_id = company.id
        collection = company.collection
        User.objects.filter(company=company).update(company=None)
        company, objects = company.delete()
        return Response(
            {"company_id": company_id, "collection": collection, "removed": objects}
        )


class AccountRemovalView(APIView):

    permission_classes = (permissions.IsAuthenticated,)

    def delete(self, request):
        companies = request.user.company_set.all()
        for company in companies:
            user_company_role = UserCompany.objects.get(
                user=request.user, company=request.user.company
            ).role
            if user_company_role == "admin":
                User.objects.filter(company=company).update(company=None)
                company, objects = company.delete()
                request.user.delete()

        return Response(
            "Your user and all the accounts on which your role was admin have been removed."
        )


# class DuplicateOrdersView(APIView):  # Comentado - depende de remove_duplicate_orders que no está disponible
#
#     permission_classes = (permissions.IsAuthenticated,)
#
#     def post(self, request):
#         company = request.user.company
#         try:
#             remove_duplicate_orders(company)
#         except Exception as e:
#             return Response({"error": repr(e)}, status=500)
#         return Response(f"{company.collection} - Duplicated Orders Deleted")


class UserFilterCompany(APIView):

    permission_classes = (permissions.IsAuthenticated, CompanyAdminPermission)

    def get(self, request):
        try:
            user = request.user
            queryset = UserCompany.objects.filter(
                company=user.company, user__is_staff=False
            )
            serializer = UserCompaniesSerializer(queryset, many=True)
            return Response(serializer.data)
        except UserCompany.DoesNotExist:
            raise Http404

    def delete(self, request):
        user_id = self.request.data["user"]
        company = request.user.company
        user = User.objects.get(pk=user_id)
        user_company = UserCompany.objects.get(user=user, company=company)
        user_company.delete()
        if not UserCompany.objects.filter(user=user).exists():
            user.delete()
        return Response("Company user deleted", status=200)


class CompanyDetailsViewSet(viewsets.ModelViewSet):

    permission_classes = (permissions.IsAuthenticated, CompanyAdminPermission)
    serializer_class = CompanySerializer

    def get_queryset(self):
        return Company.objects.filter(pk=self.request.user.company.id)


class CompanyConfigViewSet(ModelViewSet):

    serializer_class = CompanyConfigSerializer

    def get_queryset(self):
        return CompanyConfig.objects.filter(company=self.request.user.company)


class CurrencyConversionView(APIView):

    permission_classes = (permissions.IsAuthenticated, CompanyAdminPermission)

    def post(self, request):
        data = request.data
        source = data["source"]
        company = request.user.company
        SourceCurrencyConverter(company, source).update_source()
        return Response({"msg": f"Company {source} currency converted"})
