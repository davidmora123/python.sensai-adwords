from django.conf import settings
from dataclasses import dataclass
import uuid


@dataclass
class ConstantData:

    service: None
    criterion: str

    @property
    def criterions(self):
        return {
            "age": "getAgeRangeCriterion",
            "carrier": "getCarrierCriterion",
            "gender": "getGenderCriterion",
            "language": "getLanguageCriterion",
            "mobile_app_category": "getMobileAppCategoryCriterion",
            "mobile_device": "getMobileDeviceCriterion",
            "os_version": "getOperatingSystemVersionCriterion",
            "product_bidding_category": "getProductBiddingCategoryData",
            "user_interest": "getUserInterestCriterion",
            "vertical": "getVerticalCriterion",
            "platform": "PLATFORM"
        }

    @property
    def selector(self):
        selector = {'fields': ['CampaignId', 'AdGroupId', 'BidModifier',
                               'BaseAdGroupId', 'Id'],
                    # 'predicates': [{'field': 'BudgetStatus',
                    #                 'operator': 'EQUALS',
                    #                 'values': ['ENABLED']}]
                    }
        return selector

    def get_constant_data(self):
        return self.format_constant_data(getattr(self.service, self.criterions[self.criterion])())

    def format_constant_data(self, constant_data):
        constant_data = constant_data
        data = [self.map(data) for data in constant_data]
        return data
        
    def map(self, entity):
        fields = dir(entity)
        result = {}
        for f in fields:
            if type(entity) == list:
                for elem in entity:
                    self.map(elem)
            else:
                result[f] = entity[f]
        return result
