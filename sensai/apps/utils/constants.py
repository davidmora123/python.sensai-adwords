"""
It contains the necessary references to do source classification
"""
DATABASE_PROPERTIES = [
    {"reference": "shop", "db_reference": "shop_orders"},
    {"reference": "woocommerce", "db_reference": "woocommerce_orders"},
    {"reference": "shopify", "db_reference": "shopify_orders"},
    {"reference": "tracker", "db_reference": "tracker_session"},
    {"reference": "analytics", "db_reference": "analytics"},
]

"""
It contains all regex expresions to do source classification
"""
BASE_SOURCES = {
    "direct": "direct",
    "(?i)adscale": "adscale",
    "(?i)whatsapp": "WhatsApp",
    "(?i)VTEXCEM": "VTEXMailing",
    r"(?i)mail|(?i)outlook|us[0-9]+.|(?i)klaviyo|(?i)mailchimp": "mailing",
    "(?i)search": "Search",
    "(?i)shopping": "Shopping",
    "(?i)display": "Display",
    "(?i)discovery": "Discovery",
    "(?i)youtube|(?i)Video|(?i)googleads": "Video",
    "google": "google",
    r"(?i)doubleclick|(?i)adwo|goo.|googlead": "googlePaid",
    r"(?i)instagram|(?i)^ig_|(?i)_ig_|Stories|IGShopping": "instagram",
    r"(?i)facebook|(?i)^fb_|(?i)^fb |(?i)_fb_|(?i)messenger": "facebook",
    "(?i)kwanko": "kwanko",
    "(?i)veinteractive": "VeInteractive",
    "(?i)bing": "bing",
    "(?i)pinterest": "pinterest",
    "(?i)snapchat": "snapchat",
    "criteo": "criteo",
    "(?i)twitter": "twitter",
    "(?i)ecosia": "ecosia",
    "(?i)yahoo": "yahoo",
    "(?i)duckduck": "duckduck",
    "(?i)taboola": "taboola",
    r"(?i)tiktok|(?i)tik tok": "TikTok",
}

PAID_SOURCES = [
    "facebook",
    "taboola",
    "googlePaid",
    "instagram",
    "criteo",
    "Shopping",
    "Display",
    "Video",
    "Search",
    "adscale",
    "kwanko",
]

SPEND_PROCESSES = ('make_spend_layer','auto_conversion_type')


class UpdateDataStores:
    woocommerce = "update_woocommerce_data"
    shopify = "update_shopify_data"
    shop = "update_shop_data"
