""" Adwords queries """

DEFAULT_METRIC_FIELDS = (
    "segments.date, metrics.cost_micros, metrics.clicks, metrics.impressions"
)

CONVERSION_FIELDS = "segments.date, metrics.conversions, metrics.conversions_value, segments.conversion_action_name"

"""
Here you can configure the GoogleAds queries, set the origin and dimension
for each one. You can add children to them, when running children queries
they'll be added to their parents documents in the same dimension.

origin: Refers to the mongo colleciton where results will be stored {origin}_{collection}
dimension: refers to the document dimension
query:  Adwords query
children: Extra queries that will be appended to the same document (dimension)
grouped_by: Force grouping for a given field. Will drop non compatible columns.
"""

QUERIES = [
    {
        "origin": "account",
        "dimension": "publisher_platform",
        "query": f"SELECT {DEFAULT_METRIC_FIELDS}, segments.ad_network_type, customer.currency_code FROM customer",
        "children": [
            {
                "origin": "account",
                "dimension": "publisher_platform",
                "child_id": "conversion",
                "query": f"SELECT {CONVERSION_FIELDS}, segments.ad_network_type FROM customer",
            },
        ],
    },
    {
        "origin": "account",
        "dimension": "totals",
        "query": f"SELECT {DEFAULT_METRIC_FIELDS}, customer.currency_code FROM customer",
        "children": [
            {
                "origin": "account",
                "dimension": "totals",
                "child_id": "conversion",
                "query": f"SELECT {CONVERSION_FIELDS} FROM customer",
            },
        ],
    },
    {
        "origin": "account",
        "dimension": "channel",
        "grouped_by": "channel",
        "query": f"SELECT {DEFAULT_METRIC_FIELDS}, campaign.advertising_channel_type, customer.currency_code FROM campaign",
        "children": [
            {
                "origin": "account",
                "dimension": "channel",
                "child_id": "conversion",
                "query": f"SELECT {CONVERSION_FIELDS}, campaign.advertising_channel_type FROM campaign",
            },
        ],
    },
    {
        "origin": "account",
        "dimension": "campaign",
        "query": f"SELECT {DEFAULT_METRIC_FIELDS}, campaign.advertising_channel_type, campaign.advertising_channel_sub_type, customer.currency_code, campaign.name, campaign.status, campaign.id, segments.device, segments.ad_network_type FROM campaign",
        "children": [
            {
                "origin": "account",
                "dimension": "campaign",
                "child_id": "conversion",
                "query": f"SELECT {CONVERSION_FIELDS}, campaign.advertising_channel_type, campaign.name, campaign.status, campaign.id, segments.ad_network_type FROM campaign",
            },
        ],
    },
    {
        "origin": "account",
        "dimension": "ad",
        "query": f"SELECT {DEFAULT_METRIC_FIELDS}, ad_group_ad.ad.id, ad_group_ad.status, ad_group.status, ad_group.id, ad_group.name, campaign.name, campaign.status, campaign.id, segments.device FROM ad_group_ad",
        "children": [
            {
                "origin": "account",
                "dimension": "ad",
                "child_id": "conversion",
                "query": f"SELECT {CONVERSION_FIELDS}, ad_group_ad.ad.id FROM ad_group_ad",
            },
        ],
    },
    {
        "origin": "account",
        "dimension": "shopping",
        "query": f"SELECT {DEFAULT_METRIC_FIELDS}, segments.product_merchant_id, segments.product_item_id, segments.product_brand, campaign.name, campaign.id FROM shopping_performance_view",
        "children": [
            {
                "origin": "account",
                "dimension": "shopping",
                "child_id": "conversion",
                "query": f"SELECT {CONVERSION_FIELDS}, campaign.name, campaign.id, segments.product_item_id FROM shopping_performance_view",
            },
        ],
    },
    {
        "origin": "account",
        "dimension": "product_partition",
        "query": f"SELECT {DEFAULT_METRIC_FIELDS}, campaign.id, campaign.name, ad_group_criterion.criterion_id, ad_group.id, ad_group_criterion.negative FROM product_group_view",
        "children": [
            {
                "origin": "account",
                "dimension": "product_partition",
                "child_id": "conversion",
                "query": f"SELECT {CONVERSION_FIELDS}, ad_group_criterion.criterion_id FROM product_group_view",
            },
        ],
    },
]

QUERIES_NOT_YET = [
    {
        "origin": "account",
        "dimension": "audience",
        "query": f"SELECT {DEFAULT_METRIC_FIELDS}, campaign.id, campaign.name, user_list.name, customer.currency_code from campaign_audience_view",
        "children": [
            {
                "origin": "account",
                "dimension": "audience",
                "child_id": "conversion",
                "query": f"SELECT {CONVERSION_FIELDS}, user_list.name, campaign.name, campaign.id FROM campaign_audience_view",
            },
        ],
    },
]
