import pandas as pd

from datetime import datetime, timedelta

from dataclasses import dataclass

from sensai.apps.utils.utils import MongoConnectionSM, D_SHOPS

from sensai.apps.utils.mongo_utils import MakeConsultSM


DATE_FORMAT_YMD = '%Y-%m-%d'

# CREAR DECORADOR PARA MÉTODOS DE get_min_max

def send_dates_to_company_data(company, JSON):
    """
    Actualiza las fechas en registros de company_data
    collection str : company.collencion
    JSON dict : información para actualizar company_data
    """
    MakeConsultSM(company).update({'dimension_value':JSON['dimension_value']},
                                  {"$set": JSON}, upsert=True, db_reference='company_data')


def make_date_JSON(dimension_value=None, min_date=None, max_date=None, info=None):
    """
    Crea el JSON para actualizar company_data
    dimension_value str: dimension_value
    min_date str/datetime : fecha mínima en base
    max_date str/datetime : fecha máxima en base
    info list : lista con información de fechas mínimas
    y máximas fechas en capas
    """
    JSON = {'dimension': 'infoDate',
            'dimension_value': dimension_value,
            'maxdate': max_date,
            'mindate': min_date,
            'moreInfo': info}
    return JSON


def get_min_max_dates(company, pipeline, dimension_value, database):
    """
    Recupera información sobre fechas mínimas y máximas en bases y sus capas
    collection str : company.collection
    pipeline list : pipeline para agregación
    dimension_value str : dimension value
    database str: base de datos de donde se quiere recuperar
    información de fechas
    """
    df_dates = MakeConsultSM(company).aggregate(pipeline, db_reference=database,output_format='df')

    df_dates.rename(columns={'_id':'dimension'}, inplace=True)

    if df_dates.empty:
        # Verificamis si no hay registros de la base deseada devolviendo
        # una respuesta vacía.

        JSON = {}

    else:
        max_date = df_dates.max_date.min()

        min_date = df_dates.min_date.min()

        info = df_dates.to_dict('record')

        JSON = make_date_JSON(dimension_value, min_date=min_date, max_date=max_date, info=info)

    return JSON


def get_min_max_dates_facebook(company, send=False):
    """
    """
    database = 'facebook'

    dimValue = 'facebook'

    pipeline = [{"$group": {"_id": "$dimension",
                            "max_date": {"$max": "$date_start"},
                            "min_date": {"$min": "$date_start"}}}]

    JSON = get_min_max_dates(company, pipeline, dimValue, database)

    if len(JSON) == 0:
        pass
    else:
        if send:
            if len(JSON) == 0:
                pass
            else:
                send_dates_to_company_data(company, JSON)
        else:
            return JSON


def get_min_max_dates_tracker(company, db='_TRACKER', send=False):

    dimValue = 'tracker'
    conn_tracker = MongoConnectionSM('_TRACKER').conn.tracker['%s_session'%collection]
    if conn_tracker.count_documents({}) == 0:
        max_date = None
        min_date = None
    else:
        max_date = conn_tracker.find_one(sort=[("start_date", -1)],projection={'_id':0})["start_date"]
        min_date = conn_tracker.find_one(sort=[("start_date",  1)],projection={'_id':0})["start_date"]
    info  = [{'dimension': 'tracker', 'max_date':max_date, 'min_date':min_date}]
    JSON = make_date_JSON(dimValue,min_date=min_date,max_date=max_date,info = info)
    if len(JSON) == 0:
        pass
    else:
        if send:
            if len(JSON) == 0:
                pass
            else:
                send_dates_to_company_data(company,JSON)
        else:
            return JSON

def get_min_max_dates_orders(company, send=True):
    from sensai.apps.utils.dates_utils import get_min_max_dates
    date_obtained = D_SHOPS[shop]['created_at']
    dimValue = 'orders'
    database = f'{shop}_orders'
    pipeline  = [{"$group":{
                    "_id":None,
                    "max_date":{"$max":"$%s"%(date_obtained)},
                    "min_date":{"$min":"$%s"%(date_obtained)}
                }}]
    JSON = get_min_max_dates(company,pipeline,dimValue,database)
    if len(JSON) == 0:
        pass
    else:
        if send:
            if len(JSON) == 0:
                pass
            else:
                send_dates_to_company_data(company,JSON)
        else:
            return JSON

def get_min_max_spend_paidRevenue(database,collection,send=False):
    pipeline = [{"$match":{"$and":[{"database_source": database_source},
                                   {"sm:spend":{"$exists":True}}]}},
                {"$group":{
                 "_id":"$dimension",
                 "max_date":{"$max":"$date_obtained"},
                 "min_date":{"$min":"$date_obtained"}
                }}]
    conn = MongoConnectionSM('_SUMMARY_TRACKER').conn[database]['%s_summary_tracker'%collection]
    df_dates = pd.DataFrame(list(conn.aggregate(pipeline,allowDiskUse=True)))
    #.rename({"_id":"dimension"},axis=1
    if df_dates.empty:
        JSON     = {'dimension_value':dimension_value}
    else:
        max_date = df_dates.max_date.min()
        min_date = df_dates.min_date.min()
        info     = df_dates.to_dict('record') 
        JSON     = make_date_JSON(dimension_value,min_date=min_date,max_date=max_date,info=info)
    return JSON


def get_min_max_dates_analytics(company, instance='',send=True):
    database = 'analytics'
    dimValue = 'analytics'
    pipeline = [{"$match": {"dimension": {"$in": ["ga:totals",
                                                  "ga:sourceMedium",
                                                  "ga:deviceCategory",
                                                  "ga:productName",
                                                  "mcf:sourceMediumPath"]},
                            "date_obtained":{'$ne': "(other)"}}},
                {"$group": {
                  "_id": "$dimension",
                 "max_date": {"$max": "$date_obtained"},
                 "min_date": {"$min": "$date_obtained"}
                }}]
    JSON = get_min_max_dates(company, pipeline, dimValue, database)
    if send:
        if len(JSON) == 0:
            pass
        else:
            send_dates_to_company_data(company,JSON)
    else:
        return JSON

def get_min_max_dates_analytics_funnel(company,send=True):
    database = 'analytics'
    dimValue = 'analyticsFunnel'
    pipeline = [{"$match":{"$or":[{"dimension":"mcf:sourceMediumPath"}
                                 ]}},
                {"$group":{
                  "_id":"$dimension",
                 "max_date":{"$max":"$start_time"},
                 "min_date":{"$min":"$start_time"}
                }}]
    JSON = get_min_max_dates(company,pipeline,dimValue,database)
    if send:
        if not JSON:
            pass
        else:
            send_dates_to_company_data(company,JSON)
    else:
        return JSON


def get_min_max_dates_summary(company,database_source,send=True):
    database = 'summary_tracker'
    dimValue = 'summary%s'%database_source.capitalize()
    pipeline = [{"$match":{"database_source":database_source}},
                
            {"$group":{
                 "_id":"$dimension",
                 "max_date":{"$max":"$date_obtained"},
                 "min_date":{"$min":"$date_obtained"}
            }}]
    JSON = get_min_max_dates(company,pipeline,dimValue,database)
    if len(JSON) == 0:
        pass
    else:
        if send:
            if len(JSON) == 0:
                pass
            else:
                send_dates_to_company_data(company,JSON)
        else:
            return JSON


@dataclass
class RecoveDataDates:
    """
    Recover dates from databases 
    collection str : company.collection
    send bool : True if u want send data to company_data
                False if u want just recover data of dates from databases
    """
    
    company: object

    send : bool = False


    @property
    def shop(self):
        return self.company.database

    @property
    def collection(self):
        return self.company.collection

    @property
    def check_orders(self):
        # Check/send dates from orders db
        return get_min_max_dates_orders(self.company, send=self.send)
    
    @property
    def check_analytics(self):
        # Check/send dates from analytics 
        return get_min_max_dates_analytics(self.company,instance='',send=self.send)
    
    @property
    def check_analytics_funnel(self):
        # Check/send dates from analytics funnel
        return get_min_max_dates_analytics_funnel(self.company,send=self.send)
    
    @property
    def check_facebook(self):
        # Check/send dates from facebook
        return get_min_max_dates_facebook(self.company,send=self.send)
    
    @property
    def check_tracker(self):
        # Check/send dates from tracker
        return get_min_max_dates_tracker(self.company,send=self.send)

    @property
    def check_summary_analytics(self):
        # Check/send dates from summary analytics
        return get_min_max_dates_summary(self.company,'analytics',send=self.send)
    
    @property
    def check_summary_orders(self):
        # Check/send dates from summary orders
        return get_min_max_dates_summary(self.company,'orders',send=self.send)
    
    @property
    def check_summary_ordersId(self):
        # Check/send dates from summary ordersId
        return get_min_max_dates_summary(self.company,'orderId',send=self.send)
    
    @property
    def check_summary_tracker(self):
        # Check/send dates from summary tracker
        return get_min_max_dates_summary(self.company,'tracker',send=self.send)
    
def convert_date(date,strftime=True,date_format=DATE_FORMAT_YMD):
    """Convert a date in string or datetime object
    
    Arguments:
        date {str / datetime} -- date
    
    Keyword Arguments:
        strftime {bool} --  (default: {True})
        date_format {str} -- date format (default: {DATE_FORMAT_YMD})
    
    Returns:
        object -- Converted object
    """
    if strftime:
        date_ = datetime.strftime(date,date_format)
    else:
        date_ = datetime.strptime(date,date_format)
    return date_


def timedelta_str(date, delta, unit='days', date_format='%Y-%m-%d'):
    """Apply timedelta to a string date
    
    Arguments:
        date {str} -- date string
        delta {int} -- delta
    
    Keyword Arguments:
        unit {str} -- scale time (default: {'days'})
    
    Returns:
        str -- timedelta 
    """
    argument = {unit: delta}

    response_date = convert_date(convert_date(date,
                                              strftime=False,
                                              date_format=date_format) - timedelta(**argument),
                                 date_format=date_format)

    return response_date

def delta2str(str_date1, str_date2):
    """Delta tiem between two string dates
    
    Arguments:
        str_date1 {str} -- end date 
        str_date2 {str} -- start date
    
    Returns:
        int -- time delta
    """
    date_1 = convert_date(str_date1, strftime=False)

    date_2 = convert_date(str_date2, strftime=False)

    delta = (date_1 - date_2).days

    return delta