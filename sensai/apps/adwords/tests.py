from django.test import TestCase
import unittest
from dataclasses import dataclass


#@dataclass
class ConversionTypeTest(TestCase):

    @unittest.skip("Test skipped")
    def test_adwords_data(self, df):
        """Assert to check if adwords data is empty

        Arguments:
            df {pd.DataFrame} -- adwords data
        """

        self.assertFalse(df.empty, msg="No data to Adwords")

    @unittest.skip("Test skipped")
    def test_list_coversion_types(self, conversion_types_):
        """Assert to check if conversion types list is empty

        Arguments:
            conversion_types_ {list} -- conversion types list
        """

        self.assertTrue(conversion_types_, msg="No conversion types")
