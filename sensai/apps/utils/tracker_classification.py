from dataclasses import dataclass

from typing import Any

from .processing_data import Data

from .source_utils import get_utm_param, get_source, get_landing

from .classification_methods import (
    classification_by_landing,
    classification_by_sourceMedium,
    classification_by_campaign,
)

from .validations import Validations


@dataclass
class TrackerClassification(Data):

    _data: Any = None

    _pipeline: Any = None

    def get_data(self):

        if self._data is not None:
            test_validation = Validations(self._data)

            getattr(test_validation, self.db_reference)()

        else:

            self._data = self.data(pipeline=self._pipeline)

    @staticmethod
    def get_utm_params(data):

        utm_source = data.landing_page.apply(get_utm_param, args=("utm_source",))

        utm_Medium = data.landing_page.apply(get_utm_param, args=("utm_medium",))

        data.loc[:, "sourceMedium"] = utm_source + " / " + utm_Medium

        data.loc[:, "utm_campaign"] = data.landing_page.apply(
            get_utm_param, args=("utm_campaign",)
        )

        return data

    @staticmethod
    def get_device(user_agent):

        device_info = user_agent.get("device") if user_agent else None

        device = device_info.get("type") if device_info else "unclassified"

        return device

    def format_data(self):

        data = self._data.copy()
        # TODO: Add happy path to classify orders from tracker

        data.loc[:, "device"] = data.user_agent.apply(self.get_device)

        data.drop("user_agent", axis=1, inplace=True)

        data.drop_duplicates(inplace=True)

        data.reset_index(drop="index", inplace=True)

        data.loc[:, "landing"] = data.landing_page.apply(get_landing)

        data = get_utm_param(data)

        self._data = data

        data = data[["utm_campaign", "sourceMedium", "landing"]].drop_duplicates()

        self._data_to_classify = data

        self._data = data

    def map_classification(self):

        data = self._data_to_classify.copy()

        data = classification_by_sourceMedium(data, self.collection)

        data = classification_by_campaign(data, self.collection)

        data = classification_by_landing(data, self.collection)

        drop_columns = [
            column for column in data.columns if column.startswith("source_by_")
        ]

        data.drop(drop_columns, axis=1, inplace=True)

        data.loc[:, "campaign_sourceMedium_landing"] = data.utm_campaign.add(
            data.sourceMedium
        ).add(data.landing)

        data.drop(["utm_campaign", "sourceMedium", "landing"], inplace=True, axis=1)

        map_classification = data.set_index(["campaign_sourceMedium_landing"]).to_dict(
            "index"
        )

        map_classification = {
            campaign_sourceMedium_landing: source["source"]
            for campaign_sourceMedium_landing, source in map_classification.items()
        }

        return map_classification

    def classification(self, map_classification):

        data = self._data

        data.loc[:, "campaign_sourceMedium_landing"] = data.utm_campaign.add(
            data.sourceMedium
        ).add(data.landing)

        data.loc[:, "source"] = data.campaign_sourceMedium_landing.map(
            map_classification
        )

        data.drop(
            [
                "campaign_sourceMedium_landing",
                "landing",
                "sourceMedium",
                "utm_campaign",
            ],
            axis=1,
            inplace=True,
        )

        return data

    def main(self):

        map_classification = self.map_classification()

        data = self.classification(map_classification)

        return data
