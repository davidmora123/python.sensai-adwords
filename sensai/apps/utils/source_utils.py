from re import compile, search

import pandas as pd

from typing import Any

from numpy import nan

from dataclasses import dataclass

from sensai.apps.utils.mongo_utils import MakeConsultSM

from sensai.apps.utils.tests import SourceGATest

from sensai.apps.utils.utils import PandasUtils

from .constants import DATABASE_PROPERTIES, BASE_SOURCES


"""
Miscellaneous
"""


def get_landing(url):
    """
    Obtain the landing page from any url
    """
    try:
        find = compile(r"http[s]*://([^/]*)")

        landing = search(find, url).group(1)

    except TypeError:
        landing = ""

    except AttributeError:
        landing = ""

    return landing


def get_utm_param(url, param):
    """
    Obtain the utm params according to param [utm_source, utm_param, utm_campaign]
    """
    try:
        find = compile(r"%s=([^&]*)" % param)

        campaign = search(find, url).group(1)

    except TypeError:
        campaign = ""

    except AttributeError:
        campaign = ""

    return campaign


def classification(utm):
    """"""
    utm = utm.lower()

    current_source = None

    for regex_source, source in BASE_SOURCES.items():
        find = compile(regex_source.lower())

        if search(find, utm):
            current_source = source
            return current_source

    if not current_source:
        return None


def source_classification(
    data, column="dimension_value", campaign_column="campaign_ga"
):
    """"""

    data.drop_duplicates(inplace=True)

    if "source" not in data.columns:
        data["source"] = None

    for regex_source, source in BASE_SOURCES.items():

        mask = (data[column].str.lower().str.contains(regex_source, regex=True)) & (
            pd.isnull(data.source)
        )

        data.loc[mask, "source"] = source

    mask = pd.isnull(data.source)

    data.loc[mask, "source"] = "referral"

    mask = (data[column].str.lower().str.contains("cpc")) & (
        data["source"].isin(["google", "bing", "yahoo"])
    )

    data.loc[mask, "source"] = data[mask].source.add("Paid")

    mask = data[column].str.endswith("referral")

    data.loc[
        (mask) & (data.source.isin(["google", "Search", "Display", "Shopping"])),
        "source",
    ] = "referral"

    if campaign_column in data.columns:
        data.loc[
            (data.source == "google")
            & (data[campaign_column] != "(not set)")
            & (data[campaign_column] != "")
            & (data[campaign_column] != "(organic)"),
            "source",
        ] = "googlePaid"

        # Reclasificación de campañas en referral & googlePaid
        mask = (
            (data.source.isin(["referral", "googlePaid"]))
            & (data[campaign_column] != "(not set)")
            & (data[campaign_column] != "(organic)")
        )
        data_subset = data.loc[mask]
        data_subset["source"] = data_subset[campaign_column].map(classification)
        data_subset.dropna(inplace=True)
        data.loc[data_subset.index, "source"] = data_subset.source

    return data


SOURCE_PRIORITIES = [
    "source_by_adwords",
    "source_by_campaign",
    "source_by_sourceMedium",
    "source_by_landing",
]


def get_source(data):
    """
    Assign the source with major priority different than NaN
    """
    priorities = [src for src in SOURCE_PRIORITIES if src in data.columns]

    data["source"] = None

    for source in priorities:
        data.loc[(~data[source].isna()) & (data.source.isna()), "source"] = data[source]

    data = source_classification(data, "sourceMedium", "utm_campaign")

    data.drop(columns=priorities, inplace=True)

    data.source.fillna("unclassified", inplace=True)

    return data


DROP_COLUMNS_FORMAT = set(["dimension", "dimension_value"])
CATEGORY_COLUMNS = ["campaign_ga", "sourceMedium_ga", "device"]
GROUP_COLUMNS = set(
    ["date_obtained", "campaign_ga", "sourceMedium_ga", "device", "pagePath"]
)


@dataclass
class SourceGA(MakeConsultSM, SourceGATest):

    company: object

    data: Any

    @property
    def collection(self):
        return self.company.collection

    def format_data(self):

        data_ = self.data.copy()

        self.format_data_test(data_)

        data_.loc[:, "campaign_ga"] = data_.dimension_value.str[2]

        data_.loc[:, "sourceMedium_ga"] = data_.dimension_value.str[0]

        data_.loc[:, "device"] = data_.dimension_value.str[1]

        data_.drop(
            DROP_COLUMNS_FORMAT.intersection(data_.columns), axis=1, inplace=True
        )

        group_columns = list(GROUP_COLUMNS.intersection(data_.columns))

        data_ = data_.groupby(group_columns).sum().reset_index()

        data_[CATEGORY_COLUMNS] = data_[CATEGORY_COLUMNS].astype("category")

        data_int = data_.select_dtypes(include=["int"])

        converted_int = data_int.apply(pd.to_numeric, downcast="unsigned")

        data_[converted_int.columns] = converted_int

        data_float = data_.select_dtypes(include=["int"])

        converted_float = data_float.apply(pd.to_numeric, downcast="unsigned")

        data_[converted_float.columns] = converted_float

        data_.date_obtained = pd.to_datetime(data_.date_obtained)

        data_.sort_values(by=group_columns, inplace=True)

        return data_

    @property
    def sources(self):

        filter_src = {"dimension": "sm:source"}

        project = {}

        response = self.find(
            filter_src, project, db_reference="company_data", output_format="list"
        )

        return response[0]["dimension_value"]

    def custom_classification_ga(self, data, column):

        data_ = data.copy()

        filter_sm = {"dimension": "custom_source_analytics"}

        project = {"dimension_value": 1}

        response = self.find(
            filter_sm, project, db_reference="company_data", output_format="list"
        )

        try:

            custom_sources = response[0]["dimension_value"]

        except (KeyError, IndexError):

            custom_sources = {}

        utm_source = {
            utm: class_source
            for class_source, utms in custom_sources.items()
            for utm in utms
        }

        data_.loc[:, "source"] = data_[column].map(utm_source)

        return data_

    def adwords_classification(self, data_):
        """
        Adwords classification by Ad group or campaign

        Arguments:
            data_ {pd.DataFrame} -- data

        Returns:
            pd.DataFrame -- data with adwdors classification
        """

        data = data_.copy()

        # Get data campaign - source
        filter_sm = {"dimension": "campaign"}

        project = {"channel": 1, "dimension_value": 1}

        data_adwords = self.find(filter_sm, project, db_reference="adwords_account")

        if data_adwords.empty:

            data.loc[:, "source"] = nan

            return data

        data_adwords.dimension_value = data_adwords.dimension_value.str[0]

        data_adwords_g = data_adwords.groupby("channel")

        source_campaigns_ad = {
            group: sub_data.dimension_value.unique().tolist()
            for group, sub_data in data_adwords_g
        }

        campaign_source = {
            campaign: source
            for source, campaigns in source_campaigns_ad.items()
            for campaign in campaigns
        }

        # Get data Ad group - source
        filter_sm = {"dimension": "ad"}

        project = {"Ad group": 1, "campaign": 1}

        data_ad_group = self.find(filter_sm, project, db_reference="adwords_account")

        if not data_ad_group.empty:

            data_ad_group.drop_duplicates(inplace=True)

            campaign_adGroup = pd.DataFrame(
                data_ad_group.groupby("campaign")["Ad group"].unique()
            )

            campaign_adGroup.reset_index(inplace=True)

            campaign_adGroup.campaign = campaign_adGroup.campaign.map(campaign_source)

            campaign_adGroup = PandasUtils.unlistify(campaign_adGroup, "Ad group")

            response = pd.DataFrame(
                campaign_adGroup.groupby("Ad group")["campaign"].unique()
            )

            mask = response.campaign.str.len() > 1

            response.loc[mask, "campaign"] = "googlePaid"

            response.loc[~mask, "campaign"] = response[~mask].campaign.str[0]

            campaign_adGroup = {
                campaign: AdGroup["campaign"]
                for campaign, AdGroup in response.to_dict("index").items()
            }

            mask = data.campaign_ga.isin(campaign_adGroup.keys())

            data.loc[mask, "source"] = data[mask].campaign_ga.map(campaign_adGroup)

        mask = data.campaign_ga.isin(campaign_source.keys())

        data.loc[mask, "source"] = data[mask].campaign_ga.map(campaign_source)

        return data

    def campaign_classification_ga(self, data, column):

        data_ = data.copy()

        filter_sm = {"dimension": "campaign_source_analytics"}

        project = {"dimension_value": 1}

        response = self.find(
            filter_sm, project, db_reference="company_data", output_format="list"
        )

        try:

            campaign_sources = response[0]["dimension_value"]

        except (KeyError, IndexError):

            campaign_sources = {}

        campaigns = {i["campaign"]: i["source"] for i in campaign_sources}

        campaign_data = data_[data_.campaign_ga.isin(campaigns.keys())]

        no_campaign_data = data_[~data_.campaign_ga.isin(campaigns.keys())]

        campaign_data.loc[:, "source"] = campaign_data[column].map(campaigns)

        data_ = pd.concat([campaign_data, no_campaign_data], sort=True)

        return data_

    def source_ga(self, column="dimension_value", format_data=False, budget=False):

        if format_data:

            data_ = self.format_data()

        else:

            data_ = self.data.copy()

        if not budget:

            data_ = self.custom_classification_ga(data_, column)

            data_ = self.campaign_classification_ga(data_, "campaign_ga")

            data_ = self.adwords_classification(data_)

        sources_data = data_[~data_.source.isnull()]

        no_sources_data = data_[data_.source.isnull()]

        if not no_sources_data.empty:
            no_sources_data = source_classification(
                no_sources_data, column=column, campaign_column="campaign_ga"
            )

        data_ = pd.concat([sources_data, no_sources_data], sort=False)

        return data_
