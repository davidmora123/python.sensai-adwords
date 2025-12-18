from django.conf import settings
from dataclasses import dataclass
from .campaign import Campaign
from .adgroup import AdGroup
from .budget import Budget
from .adgroup_ad import AdGroupAd
from .adgroup_criterion import AdGroupCriterion
from .campaign_criterion import CampaignCriterion
from .adgroup_bid_modifier import AdGroupBidModifier
from .campaign_bid_modifier import CampaignBidModifier

@dataclass
class CampaignBuilder:

    campaign_type: str
    client: None
    company: None
    
    def get_service_data(self, data, service):
        service_data = data[service]
        return service_data

    def create_campaign(self, merchant_id, budget_id, campaign_data):
        campaign = Campaign(
            self.client.campaign_service, self.campaign_type, self.client.budget_service).create_campaign(
                merchant_id, budget_id, campaign_data)
        return campaign

    def build_dynamic_remarketing_campaign(self, data):
        budget_id = self.create_budget(data['budget'], data['create_budget'])
        campaign = self.create_campaign(
            data['merchant_id'], budget_id, data['campaign'])
        
        if "product_scopes" in data:
            campaign_criterion_ids = self.add_campaign_criterion(
                campaign['id'], data['product_scopes'])
        
        if "location" in data:
            location_criterion_ids = self.add_campaign_location_criterion(
                campaign['id'], data['location'])

        for adgroup_data in data['adgroups']:

            adgroup = AdGroup(self.client.adgroup_service).create_dynamic_remarketing_adgroup( campaign['id'], adgroup_data['adgroup'])

            if "adgroup_criteria" in adgroup_data:
                adgroup_criterions = AdGroupBidModifier(self.client.adgroup_bid_modifier_service).create_adgroup_bid_adjustment(adgroup['id'], adgroup_data['adgroup_criteria'])
            
            if "negative_keywords" in adgroup_data:
                for data in data['negative_keywords']:
                    adgroup_keywords_criterion = AdGroupCriterion(self.client.adgroup_criterion_service).create_negative_keyword_criteria(adgroup['id'], adgroup_data['negative_keywords'])
            
            if 'product_group' in adgroup_data:
                product_partition_criterion_ids = self.add_standard_product_groups(adgroup['id'], adgroup_data['product_group'])
                
            adgroup_criterion_ids = self.add_user_lists(adgroup['id'], adgroup_data['user_lists'])

            for ad_data in adgroup_data['ads']:
                ad = AdGroupAd(self.client.adgroupad_service, self.client.asset_service, self.company).create_dynamic_remarketing_ad(adgroup['id'], ad_data)

        return {"campaign": campaign,
                #"campaign_criterion_ids": campaign_criterion_ids,
                "budget_id": budget_id,
                "adgroup_id": adgroup['id'],
                "adgroup_criterion_ids": adgroup_criterion_ids,
                "ad": ad['id']}

    def build_smart_shopping_campaign(self, data):
        budget_id = self.create_budget(data['budget'], data['create_budget'])
        campaign = self.create_campaign(
            data['merchant_id'], budget_id, data['campaign'])
        
        if "location" in data:
            location_criterion_ids = self.add_campaign_location_criterion(
                campaign['id'], data['location'])
        
        if 'adgroup' in data:
            adgroup = AdGroup(self.client.adgroup_service).create_smart_shopping_adgroup(
                campaign['id'], data['adgroup'])
        else:
            adgroup = AdGroup(self.client.adgroup_service).create_smart_shopping_adgroup(
                campaign['id'], None)

        if 'product_group' in data:
            product_partition_criterion_ids = self.add_smart_product_groups(adgroup['id'], data['product_group'])

        if 'ad' in data:
            ad = AdGroupAd(self.client.adgroupad_service, self.client.asset_service, self.company).create_smart_shopping_ad(adgroup['id'], data['ad'])

        return {"campaign": campaign,
                "budget_id": budget_id,
                "adgroup_id": adgroup['id'],
                "ad": ad['id']}
    
    def build_standard_shopping_campaign(self, data):

        budget_id = self.create_budget(data['budget'], data['create_budget'])
        
        campaign = self.create_campaign(
            data['merchant_id'], budget_id, data['campaign'])

        if "campaign_criteria" in data:
            campaign_criterions = CampaignCriterion(
                self.client.campaign_criterion_service).create_campaign_bid_adjustment(
                    campaign['id'], data['campaign_criteria'])
        
        if 'distance_targeting' in data:
            campaign_criterions = CampaignCriterion(self.client.campaign_criterion_service).create_campaign_location_distance_criterion(campaign['id'], data['campaign_criteria'])
        
        if "location" in data:
            location_criterion_ids = self.add_campaign_location_criterion(
                campaign['id'], data['location'])

        if "product_scopes" in data:
            campaign_criterion_ids = self.add_campaign_criterion(
                campaign['id'], data['product_scopes'])

        for adgroup_data in data['adgroups']:
            adgroup = AdGroup(self.client.adgroup_service).create_standard_shopping_adgroup(
                campaign['id'], adgroup_data['adgroup'])

            if "adgroup_criteria" in adgroup_data:
                adgroup_criterions = AdGroupBidModifier(self.client.adgroup_bid_modifier_service).create_adgroup_bid_adjustment(adgroup['id'], adgroup_data['adgroup_criteria'])

            if "negative_keywords" in adgroup_data:
                for data in data['negative_keywords']:
                    adgroup_keywords_criterion = AdGroupCriterion(self.client.adgroup_criterion_service).create_negative_keyword_criteria(adgroup['id'], adgroup_data['negative_keywords'])
            
            if 'product_group' in adgroup_data:
                product_partition_criterion_ids = self.add_standard_product_groups(adgroup['id'], adgroup_data['product_group'])

            adgroup_criterion_ids = self.add_user_lists(adgroup['id'], adgroup_data['user_lists'])
            
            ad = AdGroupAd(self.client.adgroupad_service, self.client.asset_service, self.company).create_standard_shopping_ad(adgroup['id'], None)
        
        return {"campaign": campaign,
                "budget_id": budget_id,
                "adgroup_id": adgroup['id'],
                "ad": ad['id']}

    def build_campaign(self, data):
        return getattr(self, f'build_{self.campaign_type}_campaign')(data)

    def create_budget(self, data, create=True):
        if create:
            budget = getattr(Budget(self.client.budget_service), f"create_{self.campaign_type}_budget")(data)
            budget_id = budget['budgetId']
        else:
            budget_id = data['budgetId']
        return budget_id

    def add_campaign_criterion(self, campaign_id, data):
        campaign_criterion_ids = CampaignCriterion(self.client.campaign_criterion_service).create_campaign_criterion(campaign_id, data)
        return campaign_criterion_ids

    def add_campaign_location_criterion(self, campaign_id, data):
        campaign_criterion_ids = CampaignCriterion(self.client.campaign_criterion_service).create_campaign_location_criterion(campaign_id, data)
        return campaign_criterion_ids

    def add_user_lists(self, adgroup_id, data):
        adgroup_criterion_ids = AdGroupCriterion(self.client.adgroup_criterion_service).create_adgroup_criterion(adgroup_id, data)
        return adgroup_criterion_ids

    def add_standard_product_groups(self, adgroup_id, data):
        adgroup_criterion_ids = AdGroupCriterion(self.client.adgroup_criterion_service).create_adgroup_criterion_product_partition(adgroup_id, data)
        return adgroup_criterion_ids

    def add_smart_product_groups(self, adgroup_id, data):
        adgroup_criterion_ids = AdGroupCriterion(self.client.adgroup_criterion_service).create_smart_adgroup_criterion_product_partition(adgroup_id, data)
        return adgroup_criterion_ids