from dataclasses import dataclass

from django.test import TestCase

import unittest
# Create your tests here.


#@dataclass
class SourceGATest(TestCase):

    def format_data_test(self, data):

        self.assertIn('dimension_value', data.columns, msg="dimension_value is not in data columns")

        self.assertTrue(data.dimension_value.str.len().unique().tolist()[0] is 3, msg="more or less dimension_values in data")

    @unittest.skip("Test skipped")
    def test_testing(self):
        pass
