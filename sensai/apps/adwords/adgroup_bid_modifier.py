from django.conf import settings
from dataclasses import dataclass
import uuid


@dataclass
class AdGroupBidModifier:

    service: None

    @property
    def selector(self):
        selector = {'fields': ['CampaignId', 'AdGroupId', 'BidModifier',
                               'BaseAdGroupId', 'Id', 'PlatformName'],
                    # 'predicates': [{'field': 'BudgetStatus',
                    #                 'operator': 'EQUALS',
                    #                 'values': ['ENABLED']}]
                    }
        return selector

    @property
    def output_fields(self):
        return ['adGroupId', 'criterionUse', 'criterion']

    def get_adgroup_bid_modifiers(self):
        return self.format_adgroup_bid_modifier(self.service.get(self.selector))

    def format_adgroup_bid_modifier(self, adgroup_bid_modifier):
        #del adgroup_bid_modifier["totalNumEntries"]
        #del adgroup_bid_modifier["Page.Type"]
        adgroup_bid_modifier = adgroup_bid_modifier['entries'][0]
        #adgroup_bid_modifier = [{field: adgroup_bm[field] for field in self.output_fields} for adgroup_bm in adgroup_bid_modifier]
        return self.map(adgroup_bid_modifier)
        
    def map(self, entity):
        fields = dir(entity)
        result = {}
        for f in fields:
            if isinstance(entity[f], (zeep,)):
                result[f] = self.map(entity[f])
            elif type(entity) == list:
                for elem in entity:
                    self.map(elem)
            else:
                result[f] = entity[f]
        return result

    def create_adgroup_bid_adjustment(self, adgroup_id, data):
        criterion_ids = []
        for criterion in data:
            operation = {
                'operator': 'ADD',
                'operand': {
                    'adGroupId': adgroup_id,
                    'criterion': {
                        'xsi_type': criterion['criteria'],
                        'id': criterion['id']
                    },
                    'bidModifier': criterion['bidModifier']
                }
            }
            criterion_id = self.service.mutate(operation)['value'][0]['criterion']['id']
            criterion_ids.append(criterion_id)
        return criterion_ids