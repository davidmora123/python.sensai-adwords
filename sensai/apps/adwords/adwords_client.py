from django.conf import settings
from dataclasses import dataclass
from sensai.apps.base.models import Company
from googleads import adwords, oauth2
import json

@dataclass
class AdwordsClient:
    
    company: object
    customer_select: bool
    
    @property
    def collection(self):
        return self.company.collection
    
    @property
    def credentials(self):
        ad_int = self.company.integration_set.get(name='adwords')
        ad_creds = ad_int.credentials
        credentials = json.loads(ad_creds)
        return credentials
    
    @property
    def oauth2_client(self):
        oauth2_client = oauth2.GoogleRefreshTokenClient(
            self.credentials['client_id'],
            self.credentials['client_secret'],
            self.credentials['refresh_token']
        )
        return oauth2_client

    @property
    def client(self):
        client = adwords.AdWordsClient(
            settings.DEV_TOKEN_ADWORDS, self.oauth2_client)
        if self.customer_select:
            client.SetClientCustomerId(self.credentials['customer_id'])
        return client
    
    @property
    def oauth2_manager_client(self):
        oauth2_manager_client = oauth2.GoogleRefreshTokenClient(
            settings.ADWORDS_CLIENT_ID,
            settings.ADWORDS_CLIENT_SECRET,
            settings.ADWORDS_REFRESH_TOKEN
        )
        return oauth2_manager_client
        
    @property
    def manager_client(self):
        manager_client = adwords.AdWordsClient(
            settings.DEV_TOKEN_ADWORDS, self.oauth2_manager_client)
        manager_client.SetClientCustomerId(settings.ADWORDS_CUSTOMER_ID)
        return manager_client

    @property
    def adwords_version(self):
        return settings.VERSION_GA_ADWORDS
    
    @property
    def merchant_selector(self):
        merchant_selector = {
          'fields': ['ServiceType'],
          'predicates': [{'field': 'ServiceType',
                          'operator': 'EQUALS',
                          'values': ['MERCHANT_CENTER']}]}
        return merchant_selector
        
    @property
    def budget_service(self):
        budget_service = self.client.GetService("BudgetService", version=self.adwords_version)
        return budget_service
    
    @property    
    def adgroup_service(self):
        adgroup_service = self.client.GetService("AdGroupService", version=self.adwords_version)
        return adgroup_service

    @property
    def adgroupad_service(self):
        adgroupad_service = self.client.GetService('AdGroupAdService', version=self.adwords_version)
        return adgroupad_service
    
    @property
    def ad_service(self):
        ad_service = self.client.GetService('AdService', version=self.adwords_version)
        return ad_service

    @property
    def asset_service(self):
        asset_service = self.client.GetService('AssetService', version=self.adwords_version)
        return asset_service

    @property
    def user_list_service(self):
        user_list_service = self.client.GetService('AdwordsUserListService', version=self.adwords_version)
        return user_list_service

    @property
    def adgroup_criterion_service(self):
        adgroup_criterion_service = self.client.GetService('AdGroupCriterionService', version=self.adwords_version)
        return adgroup_criterion_service

    @property
    def campaign_service(self):
        campaign_service = self.client.GetService("CampaignService", version=self.adwords_version)
        return campaign_service

    @property
    def campaign_criterion_service(self):
        campaign_criterion_service = self.client.GetService("CampaignCriterionService", version=self.adwords_version)
        return campaign_criterion_service
    
    @property
    def customer_service(self):
        customer_service = self.client.GetService('CustomerService', version=self.adwords_version)
        return customer_service

    @property
    def media_service(self):
        media_service = self.client.GetService('MediaService', version=self.adwords_version)
        return media_service

    @property
    def manager_managed_customer_service(self):
        managed_customer_service = self.manager_client.GetService('ManagedCustomerService', version=self.adwords_version)
        return managed_customer_service
    
    @property
    def client_managed_customer_service(self):
        client_managed_customer_service = self.client.GetService('ManagedCustomerService', version=self.adwords_version)
        return client_managed_customer_service

    @property
    def conversion_tracker_service(self):
        conversion_tracker_service = self.client.GetService('ConversionTrackerService', version=self.adwords_version)
        return conversion_tracker_service

    @property
    def adgroup_bid_modifier_service(self):
        adgroup_bid_modifier_service = self.client.GetService('AdGroupBidModifierService', version=self.adwords_version)
        return adgroup_bid_modifier_service

    @property
    def campaign_bid_modifier_service(self):
        campaign_bid_modifier_service = self.client.GetService('CampaignBidModifierService', version=self.adwords_version)
        return campaign_bid_modifier_service

    @property
    def constant_data_service(self):
        constant_data_service = self.client.GetService('ConstantDataService', version=self.adwords_version)
        return constant_data_service

    def get_merchant_ids(self):
        mcc = self.customer_service.getServiceLinks(self.merchant_selector)
        merchant_ids = [mc['serviceLinkId'] for mc in mcc]
        return merchant_ids