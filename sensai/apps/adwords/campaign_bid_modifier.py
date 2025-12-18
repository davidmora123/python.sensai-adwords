from django.conf import settings
from dataclasses import dataclass
import uuid


@dataclass
class CampaignBidModifier:

    service: None

    @property
    def selector(self):
        selector = {'fields': ['CampaignId', 'BidModifier',
                               'BaseAdGroupId', 'Id', 'PlatformName'],
                    # 'predicates': [{'field': 'BudgetStatus',
                    #                 'operator': 'EQUALS',
                    #                 'values': ['ENABLED']}]
                    }
        return selector

    @property
    def output_fields(self):
        return ['campaignId', 'criterionUse', 'criterion']

    def get_campaign_bid_modifiers(self):
        return self.format_campaign_bid_modifier(self.service.get(self.selector))

    def format_campaign_bid_modifier(self, campaign_bid_modifier):
        #del campaign_bid_modifier["totalNumEntries"]
        #del campaign_bid_modifier["Page.Type"]
        campaign_bid_modifier = campaign_bid_modifier['entries'][0]
        #campaign_bid_modifier = [{field: campaign_bm[field] for field in self.output_fields} for campaign_bm in campaign_bid_modifier]
        return self.map(campaign_bid_modifier)
        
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

    def create_campaign_bid_adjustment(self, campaign_id, data):
        criterion_ids = []
        for criterion in data:
            operation = {
                'operator': 'SET',
                'operand': {
                    'campaignId': campaign_id,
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