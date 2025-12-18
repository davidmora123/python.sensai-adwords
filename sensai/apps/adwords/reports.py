""" Adwords data retrieve module """
import logging
import re
import json
import datetime

from django.db.models import Q
from django.conf import settings

from pymongo import MongoClient, InsertOne, UpdateOne
import pandas as pd

from google.ads.googleads.client import GoogleAdsClient
from google.protobuf.json_format import MessageToDict
from google.ads.googleads.errors import GoogleAdsException

from sensai.apps.base.integrations import Data
from sensai.apps.utils.utils import MongoConnectionSM
from sensai.apps.utils.dates_utils import timedelta_str, convert_date

from sensai.apps.utils.mongo_utils import MakeConsultSM

from sensai.apps.base.models import Integration as integration
from sensai.apps.utils.currency_source_converter import SourceCurrencyConverter
from sensai.apps.adwords.queries import QUERIES

LOGGER = logging.getLogger("sensai")

MONGO_HOST = settings.MONGO_DB["HOST"]
MONGO_USER = settings.MONGO_DB["USER"]
MONGO_PORT = settings.MONGO_DB["PORT"]
MONGO_PASSWORD = settings.MONGO_DB["PASS"]


class GetReportsAd:

    data_mapping = {
        "spend": "metrics.costMicros",
        "clicks": "metrics.clicks",
        "impressions": "metrics.impressions",
        "publisher_platform": "segments.adNetworkType",
        "currency": "customer.currencyCode",
        "conversion_number": "metrics.conversions",
        "conversion_type": "segments.conversionActionName",
        "conversion_value": "metrics.conversionsValue",
        "date": "segments.date",
        "channel": "campaign.advertisingChannelType",
        "campaign": "campaign.name",
        "status": "campaign.status",
        "campaign_id": "campaign.id",
        "device": "segments.device",
        "shopping": "segments.productItemId",
        "ad": "adGroupAd.ad.id",
        "brand": "segments.productBrand",
        "merchant_id": "segments.productMerchantId",
        "product_title": "Product Title",
        "product_group": "Product Group",
        "audience": "user_list.name",
        "criterion_id": "adGroupCriterion.criterionId",
        "product_partition": "adGroupCriterion.criterionId",
        "is_negative": "adGroupCriterion.negative",
        "adgroup_id": "adGroup.id",
        "channel_subtype": "campaign.advertisingChannelSubType",
        "Ad group": "adGroup.name",
        "Ad group state": "adGroup.status",
        "ad_status": "adGroupAd.status",
    }

    dict_map = {
        "SEARCH": "search",
        "SEARCH_PARTNERS": "search_network",
        "MIXED": "cross-network",
        "YOUTUBE_WATCH": "youtube_videos",
        "YOUTUBE_SEARCH": "youtube",
        "CONTENT": "display_network",
    }

    channel_dict = {
        "SEARCH": "Search",
        "DISPLAY": "Display",
        "SHOPPING": "Shopping",
        "VIDEO": "Video",
        "MULTI_CHANNEL": "cross-network",
    }

    columns_to_int = ["spend", "clicks", "impressions"]

    def __init__(self, company):
        self.company = company
        self.__company_id = company.id
        self.__collection = company.collection
        self.__customer_id = None
        self.__credentials = self.__get_credentials()
        self.__queries = QUERIES

    def get_all_customer_ids(self):
        client = self.__make_client()
        customer_service = client.get_service("CustomerService")
        googleads_service = client.get_service("GoogleAdsService")

        customers = customer_service.list_accessible_customers().resource_names
        query = """SELECT customer_client.id, customer_client.level, customer_client.descriptive_name,
              customer_client.manager, customer_client.hidden, customer_client.test_account
              FROM customer_client"""
        customer_ids = []
        for customer in customers:
            customer_id = googleads_service.parse_customer_path(customer)["customer_id"]
            try:
                account_info = googleads_service.search(
                    customer_id=customer_id, query=query
                ).results
                for x in account_info:
                    if (not x.customer_client.hidden) & (
                        not x.customer_client.test_account
                    ):
                        customer_ids.append(
                            {
                                "name": x.customer_client.descriptive_name,
                                "value": x.customer_client.id,
                            }
                        )
            except GoogleAdsException:
                pass

        customer_ids = pd.DataFrame.from_dict(customer_ids)
        customer_ids = customer_ids.drop_duplicates().to_dict("records")
        return customer_ids

    def __get_credentials(self):
        data_adwords = integration.objects.get(
            Q(company_id=self.__company_id), Q(name="adwords")
        )
        data_credentials = json.loads(data_adwords.credentials)

        if "customer_id" in data_credentials:
            self.__customer_id = data_credentials["customer_id"]
        return data_credentials

    def get_customer_id(self, customer_id_client, credentials):
        client = GoogleAdsClient.load_from_dict(credentials)
        customer_service = client.get_service("CustomerService")
        googleads_service = client.get_service("GoogleAdsService")

        customers = customer_service.list_accessible_customers().resource_names
        query = """SELECT customer_client.id, customer_client.level, customer_client.descriptive_name,
              customer_client.manager, customer_client.hidden, customer_client.test_account
              FROM customer_client"""
        possible_login_id = None
        for customer in customers:
            customer_id = googleads_service.parse_customer_path(customer)["customer_id"]
            try:
                account_info = googleads_service.search(
                    customer_id=customer_id, query=query
                ).results
                customer_ids = []
                for x in account_info:
                    if x.customer_client.manager:
                        possible_login_id = x.customer_client.id
                    if (not x.customer_client.hidden) & (
                        not x.customer_client.test_account
                    ):
                        customer_ids.append(x.customer_client.id)
                if customer_id_client in customer_ids and possible_login_id:
                    return str(possible_login_id)
            except GoogleAdsException:
                pass

        return str(customer_id_client)

    @staticmethod
    def extract_account_name(account):
        name = None
        if "name" in account:
            name = account["name"]
        elif "descriptiveName" in account:
            name = account["descriptiveName"]
        if name:
            return name
        else:
            return "Unnamed account - %i" % account["customerId"]

    def transform_spend(self, spend):
        return spend / 1000000

    def __make_client(self, customer_id=None):
        """
        Se crea el cliente de conexión
        Entradas:
            · customer_id / int / BACK
        """
        credentials = {
            "client_id": self.__credentials["client_id"],
            "client_secret": self.__credentials["client_secret"],
            "refresh_token": self.__credentials["refresh_token"],
            "developer_token": settings.DEV_TOKEN_ADWORDS,
            "use_proto_plus": True,
        }
        if customer_id:
            credentials["login_customer_id"] = self.get_customer_id(
                customer_id, credentials
            )
        client = GoogleAdsClient.load_from_dict(credentials)
        return client

    def __make_reports(self, customer_id, start_date, end_date):
        """
        Return reports as a dictionary with default
        adwords format
        """
        googleads_client = self.__make_client(customer_id)
        ga_service = googleads_client.get_service("GoogleAdsService")
        total_response = 0
        for d_query in self.__queries:
            total_response += self.get_report_data(
                customer_id, ga_service, d_query, start_date, end_date
            )
            if "children" in d_query:
                for child_query in d_query["children"]:
                    total_response += self.get_report_data(
                        customer_id, ga_service, child_query, start_date, end_date
                    )
        return total_response

    def get_report_data(self, customer_id, ga_service, query, start_date, end_date):
        """
        Return a dataframe with the adwords report
        given an adwords query
        """
        dimension = query["dimension"]
        ad_query = f"{query['query']} WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'"

        response = ga_service.search(customer_id=str(customer_id), query=ad_query)

        if not response.results:
            return 0

        dictobj = MessageToDict(response._pb)
        df = pd.json_normalize(dictobj, record_path=["results"])
        df.drop(
            columns=[
                "customer.resourceName",
                "campaign.resourceName",
                "adGroup.resourceName",
                "adGroupAd.resourceName",
                "adGroupAd.ad.resourceName",
                "shoppingPerformanceView.resourceName",
                "adGroupCriterion.resourceName",
                "productGroupView.resourceName",
            ],
            inplace=True,
            errors="ignore",
        )

        df.index = df.index.map(str)

        data_mapping_ = {v: k for k, v in self.data_mapping.items()}
        df.rename(data_mapping_, axis=1, errors="ignore", inplace=True)
        columns_to_int = list(set(self.columns_to_int).intersection(df.columns))
        df[columns_to_int] = df[columns_to_int].astype(int)

        if "grouped_by" in query:
            df = self.group_by_field(df, query["grouped_by"])
        child_id = query["child_id"] if "child_id" in query else None
        int_response = self.format_and_store(df, query["origin"], dimension, child_id)
        return int_response

    def group_by_field(self, df, field):
        """
        Group a dataframe by date and a given field.

        Default behavior is to sum row values and not numeric sums
        are setted as 'totals'
        """
        never_group_columns = ["date", "currency"]

        grouped = df.groupby([field, *never_group_columns], as_index=False)
        df = grouped.sum()
        return df

    def make_insert_requests(self, record):

        return InsertOne(record)

    def make_update_request(self, record, child_id):

        filter_sm = {
            "dimension": record["dimension"],
            "dimension_value": record["dimension_value"],
            "date": record["date"],
        }

        del record["dimension"]
        del record["dimension_value"]
        del record["date"]

        return UpdateOne(filter_sm, {"$push": {child_id: record}})

    def format_and_store(self, reports, origin, dimension, child_id):
        """
        Format a dataframe and store it in databases
        """
        if reports.empty:
            return 0

        reports.loc[:, "dimension"] = dimension

        reports.dimension = reports.dimension.apply(lambda dim: [dim])

        try:
            reports.loc[:, "publisher_platform"] = reports["publisher_platform"].map(
                self.dict_map
            )
        except KeyError:
            pass

        try:
            reports.loc[:, "spend"] = reports["spend"].apply(self.transform_spend)
        except KeyError:
            pass

        try:
            reports.loc[:, "channel"] = reports["channel"].map(self.channel_dict)
        except KeyError:
            pass

        try:
            reports.loc[:, "status"] = reports["status"].apply(lambda row: row.lower())
        except KeyError:
            pass

        try:
            reports.loc[:, "device"] = reports["device"].apply(lambda row: row.lower())
        except KeyError:
            pass

        if dimension == "totals":

            reports.loc[:, "dimension_value"] = dimension

        else:

            reports.loc[:, "dimension_value"] = reports[dimension]

        reports.dimension_value = reports.dimension_value.apply(lambda dv: [dv])

        records = reports.to_dict("records")

        conn = MakeConsultSM(self.company)

        if not child_id:

            requests = [self.make_insert_requests(record) for record in records]

        else:

            requests = [
                self.make_update_request(record, child_id) for record in records
            ]

        conn.bulk_write(requests, db_reference=f"adwords_{origin}")

        return 1

    def get_reports(self, start_date, end_date):
        total_response = self.__make_reports(self.__customer_id, start_date, end_date)

        return total_response


class AdwordsData(Data):
    """
    Class for handling Adwords data retrieval
    """

    def __init__(self, **kwargs):
        """
        :param user:User
        """
        super().__init__(**kwargs)
        self.database = "adwords"
        self.retrieve_process_name = "get_adwords_data"
        self.collection_suffixes = ["_account"]

    def get_all_data(self, delta=90, retry=0):
        """
        Get all available data from Adwords' API
        """
        process_id = self.start_process()
        conn = MakeConsultSM(self.company)
        conn.create_index(
            index=[("date", 1), ("new_currency", 1)], db_reference="adwords_account"
        )
        try:

            end_date = datetime.datetime.today().strftime("%Y-%m-%d")

            start_date = timedelta_str(end_date, 90, date_format="%Y-%m-%d")

            empty_periods = 0

            while True:
                reports = GetReportsAd(self.company)

                total_response = reports.get_reports(start_date, end_date)

                if total_response == 0:
                    empty_periods += 1

                if empty_periods == 2:
                    delta = 180

                if (total_response > 0) & (empty_periods != 0):
                    empty_periods = 0
                    delta = 90

                if empty_periods == 3:
                    break

                end_date = timedelta_str(end_date, delta + 1, date_format="%Y-%m-%d")
                start_date = timedelta_str(end_date, delta, date_format="%Y-%m-%d")

            SourceCurrencyConverter(self.company, "adwords", 3000).update_source()
            self.process.end_process_successfully()

            return process_id

        except Exception as error:
            LOGGER.error(error, exc_info=True)
            self.process.end_process_unsuccessfully(error=error, retry=retry)
            self.mongo_rollback()
            raise

    def update_data(self, days=7):
        """Update Adwords
        Returns:
            [type] -- [description]
        """
        self.retrieve_process_name = "update_adwords_data"
        process_id = self.start_process()
        try:
            current_date = datetime.datetime.today()
            current_date = current_date.replace(
                hour=0, microsecond=0, second=0, minute=0
            )
            start_date_ = convert_date(
                current_date - datetime.timedelta(days), date_format="%Y-%m-%d"
            )
            MongoConnectionSM("").conn.adwords["%s_account" % self.collection].remove(
                {"date": {"$gte": start_date_}}
            )
            end_date_ = convert_date(current_date, date_format="%Y-%m-%d")
            reports = GetReportsAd(self.company)
            reports.get_reports(start_date_, end_date_)
            SourceCurrencyConverter(self.company, "adwords", 3000).update_source()
            self.process.end_process_successfully()
            return process_id
        except Exception as error:
            LOGGER.error(error, exc_info=True)
            self.process.end_process_unsuccessfully(error=error)
            self.mongo_rollback()
            raise
