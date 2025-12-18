from django.conf import settings
from dataclasses import dataclass
import uuid

@dataclass
class ConversionTracker:

    service: None     
  
    @property
    def selector(self):
        selector = {
            "fields": ["Id", "OriginalConversionTypeId", "Name", "Status", "Category",
                        "GoogleEventSnippet",  "GoogleGlobalSiteTag", "LastReceivedRequestTime",
                        "MostRecentConversionDate", "AttributionModelType", "ExcludeFromBidding",
                        "AlwaysUseDefaultRevenueValue", "DefaultRevenueCurrencyCode", "DefaultRevenueValue",
                        "CountingType", "CtcLookbackWindow", "ViewthroughLookbackWindow", 
                        "ConversionTypeOwnerCustomerId", "DataDrivenModelStatus"],
            "predicates": [
                {
                    "field": "Status",
                    "operator": "EQUALS",
                    "values": "ENABLED"
                }
            ]
        }
        return selector
    
    @property
    def output_fields(self):
        return ['id', 'originalConversionTypeId', 'name', 'status', 
                'category', 'googleEventSnippet', 'googleGlobalSiteTag',
                'dataDrivenModelStatus', 'conversionTypeOwnerCustomerId',
                'viewthroughLookbackWindow', 'ctcLookbackWindow', 'countingType',
                'defaultRevenueValue', 'defaultRevenueCurrencyCode',
                'alwaysUseDefaultRevenueValue', 'excludeFromBidding',
                'attributionModelType', 'mostRecentConversionDate',
                'lastReceivedRequestTime']

    def get_conversion_types(self):
        return self.format_conversion_type(self.output_fields, self.service.get(self.selector))
    
    def format_conversion_type(self, fields, conversion_types):
        del conversion_types["totalNumEntries"]
        del conversion_types["Page.Type"]
        conversion_types_output = [{field: conversion_type[field] for field in fields} for conversion_type in conversion_types['entries']]
        return conversion_types_output
