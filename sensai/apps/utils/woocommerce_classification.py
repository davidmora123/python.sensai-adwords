from dataclasses import dataclass

from typing import Any

from .processing_data import Data

@dataclass
class WoocommerceClassification(Data):

    _data: Any = None

    _pipeline: Any = None

    def get_data(self):

        if self._data is not None:
            test_validation = Validations(self._data)

            getattr(test_validation, self.db_reference)()

        else:
            self._data = self.data(pipeline=self._pipeline)

    def format_data(self):

        data = self._data.copy()

        self._data = data

        self._data_to_classify = data

    def map_classification(self):

        pass

    def classification(self, map_classification):

        data = self._data
        # TODO: Empty data
        data.loc[:, 'source'] = 'unclassified'

        data.loc[:, 'device'] = 'unclassified'

        return data

    def main(self):

      map_classification = self.map_classification()

      data = self.classification(map_classification)

      return data