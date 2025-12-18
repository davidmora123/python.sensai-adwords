from django.conf import settings
from dataclasses import dataclass
import uuid
from .constants_adwords import (CAMPAIGN_CONFIG,
                                CAMPAIGN_STATUS,
                                BIDDING_CONFIG,
                                BIDDING_SCHEME_OPTIONS,
                                EDITION_FIELDS,
                                PRODUCT_DIMENSION,
                                PLATFORM_BID_ADJUSTMENT_CRITERIONS,
                                BUDGET_DELIVERY_METHODS,
                                BIDDING_LABELS,
                                PRODUCT_DIMENSIONS_OPTIONS,
                                PRODUCT_DIMENSIONS_BY_CAMPAIGN_TYPE)

from .adwords_client import AdwordsClient



@dataclass
class Campaign:
    
    service: None
    campaign_type: str
    budget_service: None
    
    @property
    def selector(self):
        selector = {'fields': ['CampaignName', 'CampaignStatus', 'AdvertisingChannelType',
                               'StartDate', 'EndDate', 'AdvertisingChannelSubType',
                               'UrlCustomParameters',
                               'Settings', 'BiddingStrategyId',
                               'BiddingStrategyName',
                               'BudgetId', 'BudgetName'],
                    'predicates': [{'field': 'CampaignStatus',
                                    'operator': 'IN',
                                    'values': ['PAUSED', 'ENABLED']}]}
        return selector

    @property
    def output_fields(self):
        return ['id', 'campaignGroupId', 'name', 'status',
                'servingStatus', 'startDate', 'endDate',
                'adServingOptimizationStatus',
                'advertisingChannelType', 'advertisingChannelSubType',
                'labels', 'campaignTrialType', 'baseCampaignId',
                'forwardCompatibilityMap', 'trackingUrlTemplate',
                'finalUrlSuffix',
                'vanityPharma', 'universalAppCampaignInfo',
                'selectiveOptimization']

    def campaign_info(self, campaign, budget_amounts):

        info = {field: campaign[field] for field in self.output_fields}

        try:

            amount = budget_amounts[campaign.budget.budgetId]

        except KeyError:

            amount = None

        budget_info = {'budgetAmount': amount,
                       'budgetName': campaign.budget.name,
                       'budgetId': campaign.budget.budgetId}

        info = {**info, **budget_info}

        return info

    def format_campaign(self, campaign, single=False):
        if 'totalNumEntries' in campaign:
            del campaign['totalNumEntries']
        if 'Page.Type' in campaign:
            del campaign['Page.Type']
        if 'entries' in campaign:

            budget_ids = [campaign_.budget.budgetId
                          for campaign_ in campaign.entries]

            selector = {'fields': ['Amount'],
                        'predicates': [{'field': 'BudgetId',
                                        'operator': 'IN',
                                        'values': budget_ids}]}

            budget_response = self.budget_service.get(selector).entries

            budget_amounts = {budget.budgetId: budget.amount.microAmount
                              for budget in budget_response}

            campaign_output = [self.campaign_info(campaign_, budget_amounts) 
                               for campaign_ in campaign['entries']]
        else:
            campaign_output = {field: campaign[field] for field in self.output_fields}
        return campaign_output

    def get_bidding_options(self):
        return BIDDING_CONFIG[self.campaign_type]
    
    def get_bidding_scheme_options(self):
        return BIDDING_SCHEME_OPTIONS

    def get_status_options(self):
        return CAMPAIGN_STATUS

    def get_edition_fields(self):
        return EDITION_FIELDS[self.campaign_type]

    def get_product_dimensions(self):
        return PRODUCT_DIMENSION

    def get_product_dimensions_options(self):
        return PRODUCT_DIMENSIONS_OPTIONS

    def get_product_dimensions_by_campaign_type(self):
        return PRODUCT_DIMENSIONS_BY_CAMPAIGN_TYPE[self.campaign_type]

    def get_platform_bid_criterions(self):
        return PLATFORM_BID_ADJUSTMENT_CRITERIONS
    
    def get_campaigns(self):
        return self.format_campaign(self.service.get(self.selector))

    def get_budget_delivery_method(self):
        return BUDGET_DELIVERY_METHODS

    def get_bidding_labels(self):
        return BIDDING_LABELS

    def create_campaign(self, merchant_id, budget_id, data):
        return self.format_campaign(
            getattr(
                self, f'create_{self.campaign_type}_campaign')(
                    merchant_id, budget_id, data))
    
    def create_dynamic_remarketing_campaign(self, merchant_id, budget_id, data):
        """
        Creates a new Display Network campaign.
        """
        campaign = {
          'name': f"SENSAI_{data['name']}_{uuid.uuid4()}",
          'advertisingChannelType': 'DISPLAY',
          'status': data['status'],
          'budget': {
              'budgetId': budget_id
          },
          'biddingStrategyConfiguration': data['biddingStrategyConfiguration'],
          'adServingOptimizationStatus': "CONVERSION_OPTIMIZED",
          'trackingUrlTemplate': data['trackingUrlTemplate'],
          'finalUrlSuffix': data['finalUrlSuffix'],
          'urlCustomParameters': data['urlCustomParameters'],
          'networkSetting': data['networkSetting'],
          'settings': [{
              'xsi_type': 'ShoppingSetting',
              'campaignPriority': 0,
              'merchantId': merchant_id,
              'salesCountry': 'ZZ',
              'enableLocal': True,
          }]
        }

        operations = [{
          'operator': 'ADD',
          'operand': campaign
        }]

        return self.service.mutate(operations)['value'][0]
    
    def create_standard_shopping_campaign(self, merchant_id, budget_id, data):
        """
        Creates a new Standard Shopping campaign.
        """
        campaign = {
            'name': f"SENSAI_{data['name']}_{uuid.uuid4()}",
            'advertisingChannelType': 'SHOPPING',
            'status': data['status'],
            'budget': {
              'budgetId': budget_id
            },
            #Help increase conversions with Enhanced CPC
            'biddingStrategyConfiguration': data['biddingStrategyConfiguration'],
            'adServingOptimizationStatus': "CONVERSION_OPTIMIZED",
            'trackingUrlTemplate': data['trackingUrlTemplate'],
            'finalUrlSuffix': data['finalUrlSuffix'],
            'urlCustomParameters': data['urlCustomParameters'],
            'networkSetting': data['networkSetting'],
            'settings': [{
              'xsi_type': 'ShoppingSetting',
              'campaignPriority': 0,
              'merchantId': merchant_id,
              'salesCountry': data['salesCountry'],
              'enableLocal': True,
          }]
        }

        operations = [{
          'operator': 'ADD',
          'operand': campaign
        }]

        return self.service.mutate(operations)['value'][0]

    def create_smart_shopping_campaign(self, merchant_id, budget_id, data):
        """
        Creates a new smart shopping campaign.
        """
        campaign = {
          'name': f"SENSAI_{data['name']}_{uuid.uuid4()}",
          'advertisingChannelType': 'SHOPPING',
          'advertisingChannelSubType': "SHOPPING_GOAL_OPTIMIZED_ADS",
          'status': data['status'],
          'budget': {
              'budgetId': budget_id
          },
          'biddingStrategyConfiguration': data['biddingStrategyConfiguration'],
          'adServingOptimizationStatus': "CONVERSION_OPTIMIZED",
          'settings': [{
              'xsi_type': 'ShoppingSetting',
              'merchantId': merchant_id,
              'salesCountry': data['salesCountry'],
              'enableLocal': True
          }]
        }

        operations = [{
          'operator': 'ADD',
          'operand': campaign
        }]

        return self.service.mutate(operations)['value'][0]

    def edit_smart_shopping_campaign(self, data, budget_id=None):
        if budget_id is not None:
            data.update({"budget": {"budgetId": budget_id}})
        
        operations = [{
          'operator': 'SET',
          'operand': data
        }]

        res = self.service.mutate(operations)['value'][0]

        res = self.format_campaign(res)

        return res

    def edit_dynamic_remarketing_campaign(self, data, budget_id=None):
        if budget_id is not None:
            data.update({"budget": {"budgetId": budget_id}})
        
        operations = [{
          'operator': 'SET',
          'operand': data
        }]

        res = self.service.mutate(operations)['value'][0]
        res = self.format_campaign(res)

        return res

    def edit_standard_shopping_campaign(self, data, budget_id=None):
        
        if budget_id is not None:
            data.update({"budget": {"budgetId": budget_id}})
        
        operations = [{
          'operator': 'SET',
          'operand': data
        }]

        res = self.service.mutate(operations)['value'][0]
        res = self.format_campaign(res)

        return res
