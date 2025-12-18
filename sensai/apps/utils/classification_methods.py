from pandas import DataFrame

from re import compile, search

from .utils import PandasUtils

from .constants import BASE_SOURCES

from .mongo_utils import MakeConsultSM

from .utils_exceptions import CompanyDataError

from .source_utils import classification


def classification_by_landing(data, company):

    data.loc[(data.landing.str.len() > 1), "source_by_landing"] = data.loc[
        (data.landing.str.len() > 1), "landing"
    ].apply(classification)

    data.loc[~(data.landing.str.len() > 1), "source_by_landing"] = None

    mask = (data.landing.str.contains(company.collection[:-4])) & (
        data.source_by_landing.isna()
    )
    data.loc[mask, "source_by_landing"] = "direct"

    return data


def classification_by_campaign(data, company):
    # TODO: Cambiar la forma de conexión
    connection = MakeConsultSM(company)

    filter_sm = {"dimension": "campaign_source_analytics"}

    project = {"dimension_value": 1}

    response = connection.find(
        filter_sm,
        project,
        db_reference="company_data",
        output_format="list",
    )

    try:
        campaign_source = DataFrame().from_dict(response[0]["dimension_value"]).dropna()

    except IndexError:
        raise CompanyDataError()

    if campaign_source.empty:
        return data

    campaign_source.rename(
        columns={
            "campaign": "utm_campaign",
            "utm_source": "sourceMedium",
            "source": "source_by_campaign",
        },
        inplace=True,
    )

    return data.merge(campaign_source, how="outer")


def classification_by_sourceMedium(data, company):
    # TODO: Cambiar la forma de conexión
    connection = MakeConsultSM(company)

    filter_sm = {"dimension": "custom_source_analytics"}

    project = {"dimension_value": 1}

    response = connection.find(
        filter_sm, project, db_reference="company_data", output_format="list"
    )

    try:
        response = response[0]["dimension_value"]

    except IndexError:
        raise CompanyDataError()

    sourceMedium_src = {
        sourceMedium: source
        for source, sourceMediums in response.items()
        for sourceMedium in sourceMediums
    }

    data.loc[:, "source_by_sourceMedium"] = data.sourceMedium.map(sourceMedium_src)

    return data


def classification_by_group_adwords(data_, campaign_source, collection):

    connection = MakeConsultSM(collection)

    data = data_.copy()

    filter_sm = {"dimension": "ad"}

    project = {"Ad group": 1, "campaign": 1}

    data_ad_group = connection.find(filter_sm, project, db_reference="adwords_account")

    data_ad_group.drop_duplicates(inplace=True)

    if data_ad_group.empty:
        return data

    campaign_adGroup = DataFrame(data_ad_group.groupby("campaign")["Ad group"].unique())

    campaign_adGroup.reset_index(inplace=True)

    campaign_adGroup.campaign = campaign_adGroup.campaign.map(campaign_source)

    campaign_adGroup = PandasUtils.unlistify(campaign_adGroup, "Ad group")

    response = DataFrame(campaign_adGroup.groupby("Ad group")["campaign"].unique())

    # TODO: Caso vacío!

    mask = response.campaign.str.len() > 1

    response.loc[mask, "campaign"] = "googlePaid"

    response.loc[~mask, "campaign"] = response[~mask].campaign.str[0]

    campaign_adGroup = {
        campaign: AdGroup["campaign"]
        for campaign, AdGroup in response.to_dict("index").items()
    }

    mask = data.utm_campaign.isin(campaign_adGroup.keys())

    data.loc[mask, "source"] = data[mask].utm_campaign.map(campaign_adGroup)

    return data


def classification_adwords(data, collection):

    connection = MakeConsultSM(collection)

    filter_sm = {"dimension": "campaign"}

    project = {"channel": 1, "dimension_value": 1}

    data_adwords = connection.find(filter_sm, project, db_reference="adwords_account")

    if data_adwords.empty:
        return data

    data_adwords.dimension_value = data_adwords.dimension_value.str[0]

    campaign_source = data_adwords.set_index("dimension_value").to_dict()["channel"]

    data = classification_by_group_adwords(data, campaign_source, collection)

    mask = data.utm_campaign.isin(campaign_source.keys())

    data.loc[mask, "source_by_adwords"] = data[mask].utm_campaign.map(campaign_source)

    return data
