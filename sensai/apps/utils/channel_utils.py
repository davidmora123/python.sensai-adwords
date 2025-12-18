from typing import Any

from dataclasses import dataclass

from sensai.apps.utils.mongo_utils import MakeConsultSM

CHANNELS_BASE = {
    "other_paid": "taboola|criteo|VeInteractive|kwanko|adscale",
    "social": "facebook|instagram|pinterest|snapchat|twitter|WhatsApp",
    "search": "google|bing|yahoo|duckduck|ecosia",
    "googleAds": "Video|video|Search|Shopping|Display|Discovery",
    "mailing": "mailing|mail|VTEXMailing",
    "searchPaid": "bingPaid",
    "direct": "direct",
    "referral": "referral",
}


def get_channels(df_chn, channels_base=CHANNELS_BASE):
    """Classification by channel

    Arguments:
        df_chn {pd.DataFrame} -- analytics data

    Keyword Arguments:
        channels_base {dict} -- {channel: regex_source}
                                (default: {CHANNELS_BASE})

    Returns:
        pd.DataFrame -- analytics data with channel
    """
    df_chn.reset_index(drop="index", inplace=True)

    mask_no_Paid = ~df_chn.source.str.contains("Paid", regex=True)

    for channel, regex_channel in channels_base.items():

        df_chn.loc[
            (df_chn.source.str.contains(regex_channel, regex=True)) & mask_no_Paid,
            "channel",
        ] = channel

    df_chn.loc[
        (df_chn.source.str.contains("Paid", regex=True)), "channel"
    ] = "googleAds"

    return df_chn


@dataclass
class ChannelGA(MakeConsultSM):

    company: object

    data_ga: Any

    @property
    def collection(self):
        return self.company.collection

    @property
    def channels(self):

        filter_sm = {"dimension": "source_channel"}

        project = {"dimension_value": 1}

        list_channels = self.find(
            filter_sm, project, db_reference="company_data", output_format="list"
        )

        if list_channels:
            channels = list_channels[0]["dimension_value"]

        else:
            channels = []

        return channels

    def channel_ga(self, column="source", all_dimensions=False):

        data_ga = self.data_ga.copy()

        data_ga.loc[:, "channel"] = (
            data_ga[column].map(self.channels).fillna("unclassified")
        )

        data_ga.drop(
            ["dimension_value", "campaign_ga"], axis=1, errors="ignore", inplace=True
        )

        if all_dimensions:

            data_ga.loc[:, "sourceDevice"] = (
                data_ga[column].add("/").add(data_ga.device)
            )

            data_ga.loc[:, "totals"] = "totals"

        return data_ga
