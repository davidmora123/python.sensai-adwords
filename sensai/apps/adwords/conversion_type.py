""" Conversion Types module """
from dataclasses import dataclass

from sensai.apps.utils.mongo_utils import MakeConsultSM, make_consult_sm
from sensai.apps.adwords.tests import ConversionTypeTest
from sensai.apps.adwords.constants_adwords import PRIORITY_CONVERSION_TYPE


@dataclass
class AdwordsSM(MakeConsultSM, ConversionTypeTest):
    """Conversion Type to Adwords

    Arguments:
        MakeConsultSM {class} -- class to connect
    """

    company: object

    @property
    def collection(self):
        return self.company.collection

    @property
    def conversion_types(self):
        """All conversion types in adwords data from collection

        Returns:
            list -- conversion types
        """
        conversion_types_ = self.distinct(
            filter_sm={},
            field='conversion.conversion_type',
            db_reference='adwords_account'
        )

        return conversion_types_

    @property
    def conversion_types_to_front(self):
        """Conversion types to select by user

        Returns:
            list -- conversion types
        """

        general_conversion_types = make_consult_sm('general', filter_sm={'dimension': 'conversion_adwords'}, project={'dimension_value':1},
                                                   db_reference='company_data',output_format='list')[0]['dimension_value']

        conversion_types_to_front_ = list(set(self.conversion_types).difference(general_conversion_types))

        return conversion_types_to_front_

    @property
    def current_conversion_type(self):
        """Current conversion type in company data

        Returns:
            str -- conversion type
        """

        current_conversion_type_ = self.find(
            filter_sm={'dimension':'conversion_type_adwords'},
            project={'dimension_value':1},
            db_reference='company_data',
            output_format='list'
        )
        if current_conversion_type_:
            return current_conversion_type_[0]['dimension_value']
        else:
            return []

    def send_conversion_type(self, conversion_type):
        """Action to send a new conversion type to company data

        Arguments:
            conversion_type {str} -- conversion type
        """

        filter_sm = {'dimension': 'conversion_type_adwords'}

        set_update = {'$set': {'dimension_value': conversion_type}}

        self.update(filter_sm, set_update, upsert=True, db_reference='company_data')

    def auto_select_conversion_type(self):
        """Make a auto select of a conversion type from all conversion types of adwords data
        """

        conversion_types_ = self.conversion_types

        try:

            self.test_list_coversion_types(conversion_types_)

            for priority_conv_type in PRIORITY_CONVERSION_TYPE.values():

                if priority_conv_type in conversion_types_:

                    self.send_conversion_type([priority_conv_type])

                    break

                else:

                    auto_assigned = conversion_types_[0]

                    self.send_conversion_type([auto_assigned])

        except AssertionError:

            self.send_conversion_type([""])
