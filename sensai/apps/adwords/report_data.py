from sensai.apps.utils.mongo_utils import MakeConsultSM
from dataclasses import dataclass
from datetime import datetime, timedelta

@dataclass
class ReportData(MakeConsultSM):

    company: object
    start_date: str
    end_date: str

    @property
    def collection(self):
        return self.company.collection

    @property
    def end_date_plus(self):
        """
        Add 1 day to end_date to restrict dates interval.
        """
        date = self.end_date
        date = datetime.strptime(
            date + " 00:00:00.000", "%Y-%m-%d %H:%M:%S.%f")
        date = date + timedelta(days=1)
        date = str(date).split(" ")[0]
        return date

    @property
    def conversion_type(self):
        filter_sm = {'dimension': 'conversion_type_adwords'}

        project = {'dimension_value': 1}

        try:
            conversion_type = self.find(filter_sm,
                                        project,
                                        db_reference='company_data',
                                        output_format='list')[0]['dimension_value']
        except IndexError:

            conversion_type = []

        return conversion_type
    

    def get_campaign_data(self):
        pipeline = [{'$match': {'dimension': 'campaign', 'date': {'$gte': self.start_date, '$lt': self.end_date_plus},
                                'status': {"$in": ["paused", "enabled"]}}},
                    {'$unwind':{'path': '$new_conversion', 'preserveNullAndEmptyArrays': True}},
                    {"$addFields": {"new_conversion.conversion_value": {"$cond": [{"$in": ["$new_conversion.conversion_type",self.conversion_type]}, "$new_conversion.conversion_value", 0] }}},
                    {'$unwind': '$dimension_value'},
                    {'$group': {'_id': '$dimension_value', 'spend': {'$sum': '$new_spend'}, 
                                                           'clicks': {'$sum': '$clicks'},
                                                           'impressions': {'$sum': '$impressions'},
                                                           'devices': {'$addToSet': '$device'},
                                                           'status': {'$last': '$status'},
                                                           'channel': {'$last': '$channel'},
                                                           'conversions': {'$sum': '$new_conversion.conversion_number'}, 
                                                           'total_conversion_value': {'$sum': '$new_conversion.conversion_value'},
                                                           'campaign_id': {'$last': '$campaign_id'}}}]
        res = self.aggregate(pipeline=pipeline, db_reference='adwords_account', output_format='list')
        return res

    def get_totals_data(self):

        pipeline = [{"$match": {"dimension": "totals", "date": {"$lt": self.end_date_plus,
                                                          "$gte": self.start_date }}},
                    {'$unwind': '$dimension_value'},
                    {"$addFields": {"new_conversion.conversion_value": {"$cond": [{"$in": ["$new_conversion.conversion_type",self.conversion_type]}, "$new_conversion.conversion_value", 0] }}},
                    {'$group': {'_id': None, 'spend': {'$sum': '$new_spend'},
                                            'clicks': {'$sum': '$clicks'},
                                            'impressions': {'$sum': '$impressions'},
                                            'devices': {'$addToSet': '$device'},
                                            'channel': {'$last': '$channel'},
                                            'channel_subtype': {'$last': '$channel_subtype'},
                                            'conversions': {'$sum': '$new_conversion.conversion_number'}, 
                                            'total_conversion_value': {'$sum': '$new_conversion.conversion_value'},
                                            'campaign_id': {'$last': '$campaign_id'}}}]
        res = self.aggregate(pipeline=pipeline, db_reference='adwords_account', output_format='list')
        conversion_totals = self.get_totals_conversions()
        conversions = 0
        total_conversion_value = 0
        try:
            conversions = conversion_totals[0]['conversions']
            total_conversion_value = conversion_totals[0]['total_conversion_value']
        except Exception:
            res = [{}]
        res[0]['conversions'] = conversions
        res[0]['total_conversion_value'] = total_conversion_value
        return res

    def get_totals_conversions(self):
        pipeline = [{'$match': {'dimension': 'totals', 'date': {'$lt': self.end_date_plus, '$gte': self.start_date}}},
                    {"$unwind": "$new_conversion"},
                    {"$match": {"new_conversion.conversion_type": {"$in": self.conversion_type}}},
                    {'$group': {'_id': None, 'conversions': {'$sum': '$new_conversion.conversion_number'},
                                             'total_conversion_value': {'$sum': '$new_conversion.conversion_value'},
                                             'campaign_id': {'$last': '$campaign_id'}}}]

        res = self.aggregate(pipeline=pipeline, db_reference='adwords_account', output_format='list')
        return res


    def get_product_data(self):
        pipeline = [{"$match": {"dimension": "shopping", "date": {"$lt": self.end_date_plus,
                                                                  "$gte": self.start_date }}},
                    {"$unwind": "$dimension"},
                    {"$group": {"_id": {"campaign_id": "$campaign_id",
                                        "dimension_value": "$dimension_value"},
                                "spend": {"$sum": "$new_spend"}, 
                                "clicks": {"$sum": "$clicks"},
                                "impressions": {"$sum": "$impressions"},
                                "device": {"$last": "$device"},
                                'conversions': {'$push': '$new_conversion'},
                                "campaign_id": {"$last": "$campaign_id"}}},
                    {'$unwind': {'path': '$conversions', "preserveNullAndEmptyArrays": True}},
                    {'$unwind': {'path': '$conversions', "preserveNullAndEmptyArrays": True}},
                    {"$addFields": {"conversion.conversion_value": {"$cond": [{"$in": ["$conversion.conversion_type",self.conversion_type]}, "$conversion.conversion_value", 0] }}},
                    {'$group': {'_id': '$_id', 'spend': {'$last': '$spend'}, 
                                                        'clicks': {'$last': '$clicks'},
                                                        'impressions': {'$last': '$impressions'},
                                                        'devices': {'$last': '$device'},
                                                        'channel': {'$last': '$channel'},
                                                        'conversions': {'$sum': '$conversions.conversion_number'},
                                                        'total_conversion_value': {'$sum': '$conversions.conversion_value'},
                                                        'campaign_id': {'$last': '$campaign_id'}}}]
        res = self.aggregate(pipeline=pipeline, db_reference='adwords_account', output_format='list')
        return res

    def get_product_group_data(self):
        pipeline = [{"$match": {"dimension": "product_partition", "date": {"$lt": self.end_date_plus, "$gte": self.start_date}}},
                    {"$unwind": "$dimension"},
                    {"$unwind": "$dimension_value"},
                    {"$group": {"_id": {"dimension_value": "$dimension_value",
                                        "campaign_id": "$campaign_id"},
                                "spend": {"$sum": "$new_spend"}, 
                                "clicks": {"$sum": "$clicks"},
                                "device": {"$last": "$device"},
                                "conversions":{"$push": "$new_conversion"},
                                "impressions": {"$sum": "$impressions"}}},
                    {'$unwind': {'path': '$conversions', "preserveNullAndEmptyArrays": True}},
                    {'$unwind': {'path': '$conversions', "preserveNullAndEmptyArrays": True}},
                    {"$addFields": {"conversion.conversion_value": {"$cond": [{"$in": ["$new_conversion.conversion_type",self.conversion_type]}, "$new_conversion.conversion_value", 0] }}},
                    {'$group': {'_id': '$_id', 'spend': {'$last': '$spend'}, 
                                                        'clicks': {'$last': '$clicks'},
                                                        'impressions': {'$last': '$impressions'},
                                                        'devices': {'$last': '$device'},
                                                        'channel': {'$last': '$channel'},
                                                        'conversions': {'$sum': '$conversions.conversion_number'},
                                                        'total_conversion_value': {'$sum': '$conversions.conversion_value'},
                                                        'campaign_id': {'$last': '$campaign_id'}}}]
        res = self.aggregate(pipeline=pipeline, db_reference='adwords_account', output_format='list')
        return res

    def get_ad_data(self):
        pipeline = [{"$match": {"dimension": "ad", "date": {"$lt": self.end_date_plus, "$gte": self.start_date}}},
                    {"$unwind": "$dimension"},
                    {"$unwind": "$dimension_value"},
                    {"$group": {"_id": {"dimension_value": "$dimension_value",
                                        "campaign_id": "$campaign_id"},
                                "spend": {"$sum": "$new_spend"}, 
                                "clicks": {"$sum": "$clicks"},
                                "conversions":{"$push": "$new_conversion"},
                                "impressions": {"$sum": "$impressions"}}},
                    {'$unwind': {'path': '$conversions', "preserveNullAndEmptyArrays": True}},
                    {'$unwind': {'path': '$conversions', "preserveNullAndEmptyArrays": True}},
                    {"$addFields": {"conversion.conversion_value": {"$cond": [{"$in": ["$new_conversion.conversion_type",self.conversion_type]}, "$new_conversion.conversion_value", 0] }}},
                    {'$group': {'_id': '$_id', 'spend': {'$last': '$spend'}, 
                                                        'clicks': {'$last': '$clicks'},
                                                        'impressions': {'$last': '$impressions'},
                                                        'devices': {'$last': '$device'},
                                                        'channel': {'$last': '$channel'},
                                                        'conversions': {'$sum': '$conversions.conversion_number'},
                                                        'total_conversion_value': {'$sum': '$conversions.conversion_value'},
                                                        'campaign_id': {'$last': '$campaign_id'}}}]
        res = self.aggregate(pipeline=pipeline, db_reference='adwords_account', output_format='list')
        return res