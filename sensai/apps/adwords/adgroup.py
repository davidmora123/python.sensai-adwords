from django.conf import settings
from dataclasses import dataclass
import uuid

@dataclass
class AdGroup:

    service: None
  
    @property
    def selector(self):
        selector = {
            'fields': ['Id', 'Name', 'Status', 'CampaignId', 'CampaignName', 'Settings', 'AdGroupType', 'ContentBidCriterionTypeGroup'],
            # 'predicates': [{
            #     'field': 'Status',
            #     'operator': 'IN', 
            #     'values': ['enabled']
            # }]
        }
        return selector
    
    @property
    def output_fields(self):
        return ['id','campaignId','campaignName','name',
                'status', 'labels',
                'forwardCompatibilityMap',
                'biddingStrategyConfiguration',
                'contentBidCriterionTypeGroup','baseCampaignId',
                'baseAdGroupId','trackingUrlTemplate',
                'finalUrlSuffix','urlCustomParameters',
                'adGroupType','adGroupAdRotationMode']

    def format_adgroup(self, adgroup, single=False):
        if 'totalNumEntries' in adgroup:
            del adgroup['totalNumEntries']
        if 'Page.Type' in adgroup:
            del adgroup['Page.Type']
        if 'entries' in adgroup:
            adgroup_output = [{field: adgroup_[field] for field in self.output_fields} 
                               for adgroup_ in adgroup['entries']]
        else:
            adgroup_output = {field: adgroup[field] for field in self.output_fields}
        return adgroup_output

    def get_adgroups(self):
        adgroups = self.service.get(self.selector)
        return self.format_adgroup(adgroups)
    
    def create_dynamic_remarketing_adgroup(self, campaign_id, data):
        """
        Create a dynamic remarketing campaign adgroup.
        """
        ad_group = {
            'name': f"{data['name']}_{uuid.uuid4()}",
            'campaignId': campaign_id,
            'status': data['status'],
        }

        if 'targetRoasOverride' in data:
            ad_group.update({'biddingStrategyConfiguration': {}})
            ad_group['biddingStrategyConfiguration'].update({'targetRoasOverride': data['targetRoasOverride']})

        operations = [{
          'operator': 'ADD',
          'operand': ad_group
        }]

        return self.service.mutate(operations)['value'][0]
    
    def create_standard_shopping_adgroup(self, campaign_id, data):
        """
        Create a standard shopping campaign adgroup.
        """
        ad_group = {
            'name': f"{data['name']}_{uuid.uuid4()}",
            'campaignId': campaign_id,
			'biddingStrategyConfiguration': {
				'bids': data['bids']
			},
            'trackingUrlTemplate': data['trackingUrlTemplate'],
            'urlCustomParameters': data['urlCustomParameters'],
            'status': data['status']
        }

        if 'targetRoasOverride' in data:
            ad_group['biddingStrategyConfiguration'].update({'targetRoasOverride': data['targetRoasOverride']})

        operations = [{
            'operator': 'ADD',
            'operand': ad_group
        }]
        
        return self.service.mutate(operations)['value'][0]

    def edit_standard_shopping_adgroup(self, adgroup_id, data):
        """
        Edit a standard shopping campaign adgroup.
        """
        operations = [{
            'operator': 'SET',
            'operand': data
        }]

        return self.service.mutate(operations)['value'][0]

    def create_smart_shopping_adgroup(self, campaign_id, data):
        """
        Create a smart shopping campaign adgroup.
        """
        if data is not None:
          ad_group = {
            'adGroupType': "SHOPPING_GOAL_OPTIMIZED_ADS",
            'name': f"{data['name']}_{uuid.uuid4()}",
            'campaignId': campaign_id,
            'status': data['status']
          }
        else:
          ad_group = {
            'adGroupType': "SHOPPING_GOAL_OPTIMIZED_ADS",
            'name': f"SENSAI_{uuid.uuid4()}",
            'campaignId': campaign_id,
            'status': 'ENABLED'
          }


        operations = [{
          'operator': 'ADD',
          'operand': ad_group
        }]

        return self.service.mutate(operations)['value'][0]

    def remove_adgroup(self):
        pass