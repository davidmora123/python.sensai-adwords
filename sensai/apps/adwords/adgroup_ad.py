from django.conf import settings
from dataclasses import dataclass
from sensai.apps.adwords.asset import Asset
from sensai.apps.adwords.media_service import MediaService
from sensai.apps.base.models import Company



@dataclass
class AdGroupAd:

    service: None
    asset_service: None
    company: None
    
    @property
    def selector(self):
        selector = {
            'fields': ['Id', 'AdType', 'Url', 'DisplayUrl', 'ImageCreativeName', 'MultiAssetResponsiveDisplayAdCallToActionText'],
            'predicates': [
                {
                    'field': 'AdGroupId',
                    'operator': 'IN',
                    'values': [80608864442]
                }
            ]
        }

        #ad_id = 386519474361
        return selector

    @property
    def asset(self):
        return Asset(self.asset_service)
        
    def get_ads(self):
        ads = self.service.get(self.selector)
        return ads
        
    def get_company_urls(self):
        url = self.company.domain_set.first().domain
        return url

    def get_ad_cta(self):
        ads = self.service.get(self.selector)

    def create_dynamic_remarketing_ad(self, adgroup_id, data):
        multi_asset_responsive_display_ad = {
            'xsi_type': 'MultiAssetResponsiveDisplayAd',
            'headlines': data['headlines'],
            'descriptions': data['descriptions'],
            'businessName': data['businessName'],
            'longHeadline': data['longHeadline'],
            'marketingImages': self.create_asset_fields(data['marketingImages']),
            'squareMarketingImages': self.create_asset_fields(data['squareMarketingImages']),
            "finalUrls": [f'https://{self.get_company_urls()}'],
            'callToActionText': data['callToActionText'],
            "formatSetting": data['formatSetting'],
            'logoImages': self.create_asset_fields(data['logoImages'])}
        
        
        ad_group_ad = {
          'adGroupId': adgroup_id,
          'ad': multi_asset_responsive_display_ad,
          'status': 'ENABLED'
        }

        ad = self.service.mutate([{'operator': 'ADD', 'operand': ad_group_ad}])['value'][0]['ad']
        return ad

    def create_standard_shopping_ad(self, adgroup_id, data):
        adgroup_ad = {
            'adGroupId': adgroup_id,
            'ad': {
                'xsi_type': 'ProductAd',
                'Ad.Type': 'ProductAd'
            }
        }

        ad_result =self.service.mutate([{'operator': 'ADD', 'operand': adgroup_ad}])['value'][0]['ad']

        return ad_result

    def create_smart_shopping_ad(self, adgroup_id, data):
        adgroup_ad = {
            'adGroupId': adgroup_id,
            'ad': {
                'xsi_type': 'GoalOptimizedShoppingAd',
                'displayUrl': data['displayUrl'],
                'finalUrls': [self.get_company_urls()]

            }
        }

        ad_result = self.service.mutate([{'operator': 'ADD', 'operand': adgroup_ad}])['value'][0]['ad']

        return ad_result

    def create_smart_shopping_display_ad(self, adgroup_id, data):
        adgroup_ad = {
            'adGroupId': adgroup_id,
            'ad': {
                'xsi_type': 'ResponsiveDisplayAd',
                'shortHeadline': data['shortHeadline'],
                'description': data['description'],
                'longHeadline': data['longHeadline'],
                'marketingImage': data['marketingImage'],
                #'squareMarketingImages': self.create_asset_fields(data['squareMarketingImages']),
                "finalUrls": data['finalUrls'],
                #'logoImage': self.create_asset_fields(data['logoImage'])
            }
        }

        ad_result = self.service.mutate([{'operator': 'ADD', 'operand': adgroup_ad}])['value'][0]['ad']

        return ad_result

    def create_asset_fields(self, data):
        assets = []
        for image in data:
            asset_id = image['image']
            assets.append({"asset": {"xsi_type": "ImageAsset",
                                     "assetId": asset_id}})
        return assets
    
    def remove_ad(self):
        pass