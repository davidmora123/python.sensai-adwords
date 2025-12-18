import re
import datetime
import pandas as pd
import sensai.apps.utils.utils as utils


D_ANALYTICS = { 
				'sessions':'ga:sessions',
                'users':'ga:users',
                'bounces':'ga:bounces',
                'sales':'ga:transactions',
                'revenue':'ga:transactionRevenue',
                'newUsers':'ga:newUsers',
                'time_on_page': 'ga:timeOnPage',
                'item_quantity': 'ga:itemQuantity',
                'page_views': 'ga:pageviews',
              }

D_CHANNELS = {
               "social": "instagram|facebook|youtube|snapchat|pinterest|twitter",
               "paid_search": "google|cpc",
               "organic_search": "organic",
               "direct": "direct|none",
               "email": "mail"
             }

D_SOURCES = {
			 "instagram": "instagram", 
			 "facebook":"facebook",
			 "youtube": "youtube",
			 "snapchat": "snapchat",
			 "pinterest": "pinterest",
			 "twitter": "twitter",
             "paid_search": "google|cpc",
             "organic_search": "organic",
             "direct": "direct|none",
             "email": "mail"
             }

D_RESULTS = {
  "by_source": {
    "sessions": {
      "referral": 0,
      "twitter": 0,
      "facebook": 0,
      "instagram": 0,
      "snapchat": 0,
      "pinterest": 0,
      "google": 0,
      "bing": 0,
      "mailing": 0,
      "direct": 0
    },
    "bounces": {
      "referral": 0,
      "twitter": 0,
      "facebook": 0,
      "instagram": 0,
      "snapchat": 0,
      "pinterest": 0,
      "google": 0,
      "bing": 0,
      "mailing": 0,
      "direct": 0
    },
    "items": {
      "referral": 0,
      "twitter": 0,
      "facebook": 0,
      "instagram": 0,
      "snapchat": 0,
      "pinterest": 0,
      "google": 0,
      "bing": 0,
      "mailing": 0,
      "direct": 0
    },
    "new_users": {
      "referral": 0,
      "twitter": 0,
      "facebook": 0,
      "instagram": 0,
      "snapchat": 0,
      "pinterest": 0,
      "google": 0,
      "bing": 0,
      "mailing": 0,
      "direct": 0
    },
    "revenue": {
      "referral": 0,
      "twitter": 0,
      "facebook": 0,
      "instagram": 0,
      "snapchat": 0,
      "pinterest": 0,
      "google": 0,
      "bing": 0,
      "mailing": 0,
      "direct": 0
    },
    "time_on_page": {
      "referral": 0,
      "twitter": 0,
      "facebook": 0,
      "instagram": 0,
      "snapchat": 0,
      "pinterest": 0,
      "google": 0,
      "bing": 0,
      "mailing": 0,
      "direct": 0
    },
    "page_views": {
      "referral": 0,
      "twitter": 0,
      "facebook": 0,
      "instagram": 0,
      "snapchat": 0,
      "pinterest": 0,
      "google": 0,
      "bing": 0,
      "mailing": 0,
      "direct": 0
    },
    "transactions": {
      "referral": 0,
      "twitter": 0,
      "facebook": 0,
      "instagram": 0,
      "snapchat": 0,
      "pinterest": 0,
      "google": 0,
      "bing": 0,
      "mailing": 0,
      "direct": 0
    },
    "users": {
      "referral": 0,
      "twitter": 0,
      "facebook": 0,
      "instagram": 0,
      "snapchat": 0,
      "pinterest": 0,
      "google": 0,
      "bing": 0,
      "mailing": 0,
      "direct": 0
    }
  },
  "by_channel": {
    "sessions": {
      "mailing": 0,
      "referral": 0,
      "social": 0,
      "paid_search": 0,
      "organic_search": 0,
      "direct": 0
    },
    "bounces": {
      "mailing": 0,
      "referral": 0,
      "social": 0,
      "paid_search": 0,
      "organic_search": 0,
      "direct": 0
    },
    "items": {
      "mailing": 0,
      "referral": 0,
      "social": 0,
      "paid_search": 0,
      "organic_search": 0,
      "direct": 0
    },
    "new_users": {
      "mailing": 0,
      "referral": 0,
      "social": 0,
      "paid_search": 0,
      "organic_search": 0,
      "direct": 0
    },
    "revenue": {
      "mailing": 0,
      "referral": 0,
      "social": 0,
      "paid_search": 0,
      "organic_search": 0,
      "direct": 0
    },
    "time_on_page": {
      "mailing": 0,
      "referral": 0,
      "social": 0,
      "paid_search": 0,
      "organic_search": 0,
      "direct": 0
    },
    "page_views": {
      "mailing": 0,
      "referral": 0,
      "social": 0,
      "paid_search": 0,
      "organic_search": 0,
      "direct": 0
    },
    "transactions": {
      "mailing": 0,
      "referral": 0,
      "social": 0,
      "paid_search": 0,
      "organic_search": 0,
      "direct": 0
    },
    "users": {
      "mailing": 0,
      "referral": 0,
      "social": 0,
      "paid_search": 0,
      "organic_search": 0,
      "direct": 0
    }
  },
  "by_device": {
  	"sessions": {
      "tablet": 0,
      "mobile": 0,
      "desktop": 0
    },
    "bounces": {
      "tablet": 0,
      "mobile": 0,
      "desktop": 0
    },
    "items": {
      "tablet": 0,
      "mobile": 0,
      "desktop": 0
    },
    "new_users": {
      "tablet": 0,
      "mobile": 0,
      "desktop": 0
    },
    "revenue": {
      "tablet": 0,
      "mobile": 0,
      "desktop": 0
    },
    "time_on_page": {
      "tablet": 0,
      "mobile": 0,
      "desktop": 0
    },
    "page_views": {
      "tablet": 0,
      "mobile": 0,
      "desktop": 0
    },
    "transactions": {
      "tablet": 0,
      "mobile": 0,
      "desktop": 0
    },
    "users": {
      "tablet": 0,
      "mobile": 0,
      "desktop": 0
    }
  }
}


def check_min_date(db, collection, attribute):
    pipeline = [{
       "$group":
         {
           "_id": None,
           "mindate": { "$min": "$%s"%attribute }
         }
     }]
    res = pd.DataFrame(list(db[collection].aggregate(pipeline)))
    min_date = res['mindate'].iloc[0]
    return min_date

def get_two_periods(date_o,date_f,mindate):
	min_date = utils.get_local_to_utc(mindate,'UTC')
	if min_date <= date_o:
	    date_a_o = None
	    date_a_f = None
	    date_t_o = date_o
	    date_t_f = date_f
	elif (min_date > date_o)  & (min_date <= date_f):
	    date_a_o = date_o
	    date_a_f = min_date
	    date_t_o = min_date
	    date_t_f = date_f
	elif (min_date > date_f):
	    date_a_o = date_o
	    date_a_f = date_f
	    date_t_o = None
	    date_t_f = None
    
	return date_a_o,date_a_f,date_t_o,date_t_f

def make_consult_tracker(date_t_o,date_t_f):
    if (date_t_o == None):
        return 0
    else:
        return 2
    
def make_consult_analytics(date_a_o,date_a_f):
    if (date_a_o == None):
        return 0
    else:
        return 1


def merge_res_a_t(res_t,res_a):
	return res_t + res_a

def get_match(start_date, end_date):
    match = {"$match": {
                        "date_obtained": {"$gte": start_date, "$lte": end_date}
                       } 
            }
    return match

def get_pipeline(start_date, end_date):

    pipeline = [
    				{"$match": {
                        "date_obtained": {"$gte": start_date, "$lte": end_date}
                       } 
            		},
                    {"$unwind": "$rows"},
                    {"$group": { "_id": "$rows.dimension_value", 
                                 "sessions":     { "$sum":"$rows.ga:sessions"},
                                 "users":        { "$sum":"$rows.ga:users"},
                                 "bounces":      { "$sum":"$rows.ga:bounces"},
                                 "transactions": { "$sum":"$rows.ga:transactions"},
                                 "revenue":      { "$sum":"$rows.ga:transactionsRevenue"},
                                 "new_users":    { "$sum":"$rows.ga:newUsers"},
                                 "time_on_page":   { "$sum":"$rows.ga:timeOnPage"},
                                 "items":        { "$sum":"$rows.ga:itemQuantity"},
                                 "page_views":   { "$sum":"$rows.ga:pageviews"}
                                }
                    }

                ]
    return pipeline

def get_ga_data(db, collection, start_date, end_date):
	l = list(db[collection].aggregate(get_pipeline(start_date, end_date)))
	if len(l) != 0:
		res = pd.DataFrame(l)
		res['source'] = 'referral'
		res['channel'] = 'referral'
		data_source = {}
		for source in D_SOURCES:
		    res.loc[res['_id'].str.lower().str.contains('^%s'%D_SOURCES[source]), 'source'] = source
		sources = res.groupby(['source'])['sessions', 'bounces', 'items', 'new_users', 'revenue', 'time_on_page', 'page_views', 'transactions', 'users'].agg('sum')
		
		data_source = sources.to_dict(orient='records')

		data_channel = {}
		for channel in D_CHANNELS:
		    res.loc[res['_id'].str.lower().str.contains('^%s'%D_CHANNELS[channel]), 'channel'] = channel
		channels = res.groupby(['channel'])['sessions', 'bounces', 'items', 'new_users', 'revenue', 'time_on_page', 'page_views', 'transactions', 'users'].agg('sum')
		
		data_channel = channels.to_dict(orient='records')
		    
		ga_data = {"by_source": data_source, "by_channel": data_channel}
		return ga_data
	return 0