PRIORITY_CONVERSION_TYPE = {1: 'Google Shopping App Purchase',
                            2: 'Transactions (Todos los datos de sitios web)',
                            3: 'Transactions (All Web Site Data)',
                            4: 'Purchase'}



# CAMPAIGN
CAMPAIGN_CONFIG = {
    "dynamic_remarketing": {
        'advertisingChannelType': 'DISPLAY',
        'settings': [{
          'xsi_type': 'ShoppingSetting',
          'salesCountry': 'ZZ',
          'enableLocal': True,
        }],
    },
    "standard_shopping": {"advertisingChannelSubType": None},
    "smart_shopping": {"advertisingChannelSubType": "SHOPPING_GOAL_OPTIMIZED_ADS"}
}

BIDDING_CONFIG = {"dynamic_remarketing": ["MANUAL_CPC", "MANUAL_CPM", "TARGET_SPEND",
                                          "TARGET_CPA", "TARGET_ROAS"],
                  "standard_shopping": ["MANUAL_CPC", "TARGET_ROAS", "TARGET_SPEND"],
                  "smart_shopping": ["MAXIMIZE_CONVERSION_VALUE"]}
BIDDING_LEVEL = {
    "standard_shopping": {"ADGROUP": ["MANUAL_CPC"], "CAMPAIGN": ["TARGET_ROAS", "TARGET_SPEND"]}
}

BIDDING_LABELS = {"TARGET_SPEND": "Maximize Clicks",
                  "TARGET_CPA": "Target CPA",
                  "TARGET_ROAS": "Taget ROAS",
                  "MANUAL_CPC": "Manual CPC", 
                  "MANUAL_CPM": "Viewable CPM",
                  "MAXIMIZE_CONVERSION_VALUE": "Maximize Conversions"}

CAMPAIGN_STATUS = ["ENABLED", "PAUSED", "REMOVED"]

BIDDING_SCHEME_OPTIONS =  {
                    "TARGET_CPA": {"xsi_type": "TargetCpaBiddingScheme", "targetCpa": {"microAmount": ""}},
                    "TARGET_ROAS": {"xsi_type": "TargetRoasBiddingScheme", "targetRoas": ""},
                    "MAXIMIZE_CONVERSION_VALUE": {"xsi_type": "MaximizeConversionValueBiddingScheme", "targetRoas": ""},
                    "MANUAL_CPC": {"xsi_type": "ManualCpcBiddingScheme", "enhancedCpcEnabled": ""},
                    "TARGET_SPEND": {"xsi_type": "TargetSpendBiddingScheme", "bidCeiling": {"microAmount": ""}},
                    "MANUAL_CPM": {"xsi_type": "ManualCpmBiddingScheme"},
                }

# BUDGET
BUDGET_STATUS = ["ENABLED", "REMOVED", "UNKNOWN"]

BUDGET_DELIVERY_METHODS = ["STANDARD", "ACCELERATED"]

PRODUCT_DIMENSION = {"Condition": "ProductCanonicalCondition", "Grouping": "ProductAdwordsGrouping", "Labels": "ProductAdwordsLabels", "Brand": "ProductBrand"}

PRODUCT_TYPE_DIMENSION_VALUES = ["PRODUCT_TYPE_L1", "PRODUCT_TYPE_L2", "PRODUCT_TYPE_L3",
                                 "PRODUCT_TYPE_L4", "PRODUCT_TYPE_L5"]


FREQUENCY_CAP = "GOOGLE OPTION"
#"UNKNOWN", "BIDDING_CATEGORY_L1", "BIDDING_CATEGORY_L2",
#"BIDDING_CATEGORY_L3", "BIDDING_CATEGORY_L4",
#"BIDDING_CATEGORY_L5", "BRAND", "CANONICAL_CONDITION", 
#"CUSTOM_ATTRIBUTE_0","CUSTOM_ATTRIBUTE_1","CUSTOM_ATTRIBUTE_2",
#"CUSTOM_ATTRIBUTE_3", "CUSTOM_ATTRIBUTE_4", "OFFER_ID",


CAMPAIGN_REQUIREMENTS = {
    "standard_shopping": [],
    "dynamic_remarketing": [],
    "smart_shopping": []
}

EDITION_FIELDS = {
        "smart_shopping": {
            "campaign_type": "smart_shopping",
            "data": {
                "id": "",
                "status": "",
                "budget": "",
                "settings": [
                    {
                        "xsi_type": "ShoppingSetting",
                        "salesCountry": ""
                    }
                ],
                "produdct_scopes": [
                    {
                        "xsi_type": "",
                        "value": ""
                    }
                ],
                "ad": {
                "headlines": [
                    {
                        "asset": {
                            "xsi_type": "TextAsset",
                            "assetText": ""
                        }
                    }
                ],
                "descriptions": [
                    {
                        "asset": {
                            "xsi_type": "TextAsset",
                            "assetText": ""
                        }
                    }
                ],
                "businessName": "",
                "longHeadline": {
                    "asset": {
                        "xsi_type": "TextAsset",
                        "assetText": ""
                    }
                },
                "marketingImages": [
                    {
                        "image": ""
                    }
                ],
                "squareMarketingImages": [
                    {
                        "image": ""
                    }
                ],
                "callToActionText": "",
                "formatSetting": "",
                "logoImages": [
                    {
                        "image": ""
                    }
                ]
	        }
            }
        },
        "dynamic_remarketing": {
	        "campaign_type": "dynamic_remarketing",
            "data": {
                "id": "",
                'biddingStrategyConfiguration': {
                    'biddingStrategyType': "",
                    'biddingScheme': ""
                 },
                "status": "",
                "location": [
                {
                    "location": ""
                }],
            "budget": "",
            "adgroup": {
                "status": ""
            },
            "produdct_scopes": [
                {
                    "dimension": "",
                    "value": ""
                }
            ],
            "user_lists": [
                ""
            ],
            "ad": {
                "headlines": [
                    {
                        "asset": {
                            "xsi_type": "TextAsset",
                            "assetText": ""
                        }
                    }
                ],
                "descriptions": [
                    {
                        "asset": {
                            "xsi_type": "TextAsset",
                            "assetText": ""
                        }
                    }
                ],
                "businessName": "",
                "longHeadline": {
                    "asset": {
                        "xsi_type": "TextAsset",
                        "assetText": ""
                    }
                },
                "marketingImages": [
                    {
                        "image": ""
                    }
                ],
                "squareMarketingImages": [
                    {
                        "image": ""
                    }
                ],
                "callToActionText": "",
                "formatSetting": "",
                "logoImages": [
                    {
                        "image": ""
                    }
                ]
	        }
            },
        },
        "standard_shopping": {
	        "campaign_type": "standard_shopping",
            "data": {
                "id": "",
                "budget": "",
                "settings": [
                    {
                        "xsi_type": "ShoppingSetting",
                        "salesCountry": ""
                    }
                ],
                "adgroup": {
                    "status": ""
                },
                "user_lists": [""],
                "produdct_scopes": [
                    {
                        "dimension": "",
                        "value": ""
                    }
                ]
            }
        }
    }


PLATFORM_BID_ADJUSTMENT_CRITERIONS = {"criteria": ["Platform", "Location", "USER_LIST"],
                                      "Platform": {"Desktop": '30000',
                                                   "HighEndMobile": '30001',
                                                   "Tablet": '30002',
                                                   "ConnectedTv": '30004'}}

LEVEL_FIELDS = {
    "campaign": {"bid_adjustment": ["Platform", "Location"]},
    "adgroup": {"bid_adjustment": ["USER_LIST", "Platform"]},
    "ad": {}
}


CAMPAIGN_CRITERIA_OPTIONS = {"Platform": {}}

PRODUCT_DIMENSIONS_BY_CAMPAIGN_TYPE = {
    "smart_shopping": ["ProductBiddingCategory", "ProductBrand",
                       "ProductCanonicalCondition", "ProductCustomAttribute",
                       "ProductOfferId", "ProductType"],
    "standard_shopping": ["ProductBiddingCategory", "ProductBrand",
                          "ProductCanonicalCondition", "ProductCustomAttribute",
                          "ProductOfferId", "ProductType", "ProductChannel",
                          "ProductChannelExclusivity"],
    "dynamic_remarketing": ["ProductBiddingCategory", "ProductBrand",
                          "ProductCanonicalCondition", "ProductCustomAttribute",
                          "ProductOfferId", "ProductType", "ProductChannel",
                          "ProductChannelExclusivity"],
}

PRODUCT_DIMENSIONS_OPTIONS = {
    "ProductChannel": ["LOCAL", "ONLINE"]
}
