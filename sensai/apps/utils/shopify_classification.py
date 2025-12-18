from dataclasses import dataclass

from typing import Any

from pandas import DataFrame, concat

from .processing_data import Data

from .source_utils import get_utm_param, get_source, get_landing

from .classification_methods import (
    classification_by_landing,
    classification_by_sourceMedium,
    classification_by_campaign,
)

from .validations import Validations


@dataclass
class ShopifyClassification(Data):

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

        utm_source = data.referring_site.apply(get_utm_param, args=("utm_source",))

        utm_Medium = data.referring_site.apply(get_utm_param, args=("utm_medium",))

        data.loc[:, "sourceMedium"] = utm_source + " / " + utm_Medium

        data.loc[:, "utm_campaign"] = data.referring_site.apply(
            get_utm_param, args=("utm_campaign",)
        )

        return data

    def validation_data(self, data):
        if data.empty:
            empty_data = DataFrame(columns=["referring_site"])

            data = concat([data, empty_data])

        return data

    def format_data(self):

        data = self._data.copy()

        data = self.validation_data(data)

        data.rename({"order_number": "id"}, axis=1, errors="ignore", inplace=True)

        data.drop_duplicates(inplace=True)

        data.reset_index(drop="index", inplace=True)

        # Landing page
        if not "referring_site" in data.columns:
            data.loc[:, "referring_site"] = self.company.domain

        data.loc[
            (data.referring_site == "") | (data.referring_site.isna()), "referring_site"
        ] = self.company.domain

        data.loc[:, "landing"] = data.referring_site.apply(get_landing)

        # Utms params

        data = self.get_utm_params(data)

        self._data = data

        # Unique values
        data = data[["utm_campaign", "sourceMedium", "landing"]].drop_duplicates()

        self._data_to_classify = data

    def map_classification(self):

        data = self._data_to_classify.copy()

        data = classification_by_sourceMedium(data, self.company)

        data = classification_by_campaign(data, self.company)

        data = classification_by_landing(data, self.company)

        data = get_source(data)

        return data

    def classification(self, map_classification):

        data = self._data

        data = data.merge(map_classification)

        data.drop(
            [
                "landing",
                "sourceMedium",
                "utm_campaign",
            ],
            axis=1,
            inplace=True,
        )

        # TODO: Classify by device
        data.loc[:, "device"] = "unclassified"

        return data

    def main(self):

        map_classification = self.map_classification()

        data = self.classification(map_classification)

        return data
