from django.conf import settings
from dataclasses import dataclass

@dataclass
class CampaignCriterion:

    service: None
  
    @property
    def selector(self):
        selector = {
            'fields': ['Id', 'Name', 'Status', 'CampaignId'],
        }
        return selector
    
    def get_campaign_criterion(self):
        return self.service.get(self.selector)
    
    def create_campaign_criterion(self, campaign_id, data):
        """
        Create a campaign product filter.
        """
        criterion_ids = []
        for scope in data:
            
            product_scope = {
                'xsi_type': 'ProductScope',
                'dimensions': scope['dimensions']
            }

            campaign_criterion = {
                'campaignId': campaign_id,
                'criterion': product_scope
            }

            operations = [{
                'operator': 'ADD',
                'operand': campaign_criterion
            }]
            criterion = self.service.mutate(operations)['value'][0]['criterion']
            criterion_ids.append(criterion['id'])

        return criterion_ids

    def create_campaign_location_criterion(self, campaign_id, data):
        """
        Create a campaign location filter.
        """
        criterion_ids = []
        for scope in data:
            
            location = {
                'xsi_type': 'Location',
                'id': scope['location']
            }

            campaign_criterion = {
                'campaignId': campaign_id,
                'criterion': location
            }

            operations = [{
                'operator': 'ADD',
                'operand': campaign_criterion
            }]
            criterion = self.service.mutate(operations)['value'][0]['criterion']
            criterion_ids.append(criterion['id'])

        return criterion_ids

    def create_campaign_location_distance_criterion(self, campaign_id, data):
        """
        Create a campaign location distance radius filter.
        """
        criterion_ids = []
        for scope in data:
            
            location = {
                'xsi_type': 'Location',
                'locationId': scope['location'],
                'radius': scope['radius']
            }

            campaign_criterion = {
                'campaignId': campaign_id,
                'criterion': location
            }

            operations = [{
                'operator': 'ADD',
                'operand': campaign_criterion
            }]
            criterion = self.service.mutate(operations)['value'][0]['criterion']
            criterion_ids.append(criterion['id'])

        return criterion_ids

    
    def remove_campaign_criterion(self):
        pass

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