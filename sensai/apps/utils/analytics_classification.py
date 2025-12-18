from dataclasses import dataclass

from typing import Any

from pandas import DataFrame, concat

from .processing_data import Data

from .validations import Validations

from .source_utils import get_source

from .classification_methods import (
    classification_adwords,
    classification_by_campaign,
    classification_by_sourceMedium,
)

columns = ["sourceMedium", "device", "utm_campaign"]


@dataclass
class AnalyticsClassification(Data):

    _data: Any = None

    _pipeline: Any = None

    def get_data(self):

        if self._data is not None:
            test_validation = Validations(self._data)

            getattr(test_validation, self.db_reference)()

        else:
            self._data = self.data(pipeline=self._pipeline)

    def validation_data(self, data):
        if data.empty:
            empty_data = DataFrame(
                columns=["dimension_value", "utm_campaign", "sourceMedium", "device"]
            )

            data = concat([data, empty_data])

        return data

    def id_to_numeric(self, id):
        try:
            return int(id)
        except ValueError:
            return id

    def format_data(self):

        data = self._data.copy()

        data = self.validation_data(data)
        # FIXME: Un dataframe vacío no tiene posición 0 !
        if (len(data.dimension_value.iloc[0]) == 4) & (len(columns) == 3):
            columns.insert(0, "id")
        elif (len(data.dimension_value.iloc[0]) == 3) & (len(columns) == 4):
            columns.pop(0)

        for index, column in enumerate(columns):
            data.loc[:, column] = data.dimension_value.str[index]

        data.drop(["dimension_value"], axis=1, inplace=True)

        if "id" in columns:
            data.id = data.id.apply(self.id_to_numeric)

        self._data = data

        data = data[["utm_campaign", "sourceMedium"]].drop_duplicates()

        self._data_to_classify = data

    def map_classification(self):

        data = self._data_to_classify.copy()

        data = classification_by_campaign(data, self.company)

        data = classification_by_sourceMedium(data, self.company)

        data = classification_adwords(data, self.company)

        data = get_source(data)

        return data

    def classification(self, map_classification):

        data = self._data

        data = data.merge(map_classification)

        data.drop(columns=["utm_campaign", "sourceMedium"], inplace=True)

        return data

    def main(self):

        map_classification = self.map_classification()

        data = self.classification(map_classification)

        return data
