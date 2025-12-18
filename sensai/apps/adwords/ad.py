from django.conf import settings
from dataclasses import dataclass

@dataclass
class Ad:

    service: None
    
    @property
    def selector(self):
        selector = {
            'fields': ['Id', 'AdType', 'Url', 'DisplayUrl',],
            'predicates': [
                {
                    'field': 'AdType',
                    'operator': 'IN',
                    'values': ['GOAL_OPTIMIZED_SHOPPING_AD']
                }
            ]
        }
        #adgroup 80608864442
        #ad_id = 386519474361
        return selector
        
    def get_ads(self):
        ads = self.service.get(self.selector)
        return ads
        

    def get_ad_cta(self):
        ads = self.service.get(self.selector)
