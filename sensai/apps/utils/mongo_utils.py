from sensai.apps.utils.utils import MongoConnectionSM, D_SHOPS, DATE_FORMAT_YMD

from dataclasses import dataclass

import pandas as pd

import multiprocessing

from pymongo.errors import BulkWriteError


def get_overall_match(date_field, start_date, end_date):
    """[summary.

    [description]

    Arguments:
        date_field {[type]} -- [description]
        start_date {[type]} -- [description]
        end_date {[type]} -- [description]

    Returns:
        [type] -- [description]
    """
    match = {"$match": {}}
    match["$match"].update({date_field: {"$gte": start_date, "$lte": end_date}})
    return match


def get_unwind(self, field):
    """[summary.

    [description]

    Arguments:
        field {[type]} -- [description]

    Returns:
        [type] -- [description]
    """
    unwind = {"$unwind": "$%s" % field}
    return unwind


def get_product_group(customer_id_field, item_name_field, dimension):
    """[summary.

    [description]

    Arguments:
        customer_id_field {[type]} -- [description]
        item_name_field {[type]} -- [description]
        dimension {[type]} -- [description]

    Returns:
        [type] -- [description]
    """
    group = {
        "$group": {
            "_id": {"customer": "$%s" % customer_id_field, "source": "$%s" % dimension},
            "products": {
                "$addToSet": {"name": "$%s" % item_name_field, "id": "$line_items.id"}
            },
        }
    }
    return group


def get_product_match(product):
    """[summary.

    [description]

    Arguments:
        product {[type]} -- [description]

    Returns:
        [type] -- [description]
    """
    match = {"$match": {"products.name": product}}
    return match


def get_project():
    """[summary.

    [description]

    Returns:
        [type] -- [description]
    """
    project = {"$project": {"customers": "$_id.customer", "source": "_id.source"}}
    return project


def get_facet_stage(dimension_value):
    """[summary.

    [description]

    Arguments:
        dimension_value {[type]} -- [description]

    Returns:
        [type] -- [description]
    """
    stage = [{"$match": {"_id.source": dimension_value}}, {"$count": "customers"}]
    return stage


def get_facet(d_values, except_value=None):
    """[summary.

    [description]

    Arguments:
        d_values {[type]} -- [description]

    Keyword Arguments:
        except_value {[type]} -- [description] (default: {None})

    Returns:
        [type] -- [description]
    """
    facet = {
        "$facet": {
            "totals": [{"$count": "customers"}],
            "totals_except_%s"
            % except_value: [
                {"$match": {"_id.source": {"$ne": except_value}}},
                {"$count": "customers"},
            ],
        }
    }
    for d in d_values:
        facet["$facet"].update({d: get_facet_stage(d)})
    return facet


def get_product_pipeline(
    customer_id_field,
    item_name_field,
    dimension,
    d_values,
    except_value,
    date_field,
    product,
    start_date,
    end_date,
):
    """[summary.

    [description]

    Arguments:
        customer_id_field {[type]} -- [description]
        item_name_field {[type]} -- [description]
        dimension {[type]} -- [description]
        d_values {[type]} -- [description]
        except_value {[type]} -- [description]
        date_field {[type]} -- [description]
        product {[type]} -- [description]
        start_date {[type]} -- [description]
        end_date {[type]} -- [description]

    Returns:
        [type] -- [description]
    """
    pipeline = [
        get_overall_match(date_field, start_date, end_date),
        get_product_group(customer_id_field, item_name_field, dimension),
        get_product_match(product),
        get_project(),
        get_facet(d_values, except_value),
    ]
    return pipeline


# ------------------------ BETA -------------------- #


# Conjuntos de variables por tipo a transformar (Categóricas y tiempo)
CATEGORICALS_VARS = [
    "database_source",
    "dimension",
    "dimension_value",
    "currency",
    "financial_status",
    "fulfillment_status",
    "gateway",
    "presentment_currency",
    "processing_method",
    "sm:channel",
    "sm:source",
    "sm:device",
    "sm:totals",
    "source_identifier",
    "source_name",
]


DATETIME_VARS = [
    "date_obtained",
    "closed_at",
    "created_at",
    "processed_at",
    "updated_at",
]

PROJECT_ST_BASE = {
    "dimension_value": 1,
    "dimension": 1,
    "database_source": 1,
    "date_obtained": 1,
}


FLOAT_VARS_SHOPIFY_ORDERS = [
    "total_price",
    "total_discounts",
    "total_tip_received",
    "total_tax",
    "total_price_usd",
    "total_line_items_price",
    "subtotal_price",
]


def make_vars(df, reference):
    if reference == "shopify_orders":
        FLOAT_VARS_SHOPIFY_ORDERS_ = list(
            set(FLOAT_VARS_SHOPIFY_ORDERS).intersection(df.columns)
        )
        df[FLOAT_VARS_SHOPIFY_ORDERS_] = df[FLOAT_VARS_SHOPIFY_ORDERS_].astype(float)
    return df


def make_format_df_summary_tracker(df, sm_opt=True, sm_index=True):
    tmp_df = df.copy()
    if sm_opt:
        tmp_df = get_opt_df(df)
    if sm_index:
        SET_INDEX = list(set(PROJECT_ST_BASE.keys()).intersection(tmp_df.columns))
        tmp_df.set_index(SET_INDEX, inplace=True)
    return tmp_df


def make_consult(
    collection=None,
    project=None,
    filter_sm=None,
    instance=None,
    db=None,
    suffix=None,
    output_format="df",
    sm_format=True,
    sm_opt=True,
    sm_index=False,
    limit=0,
    action="find",
):
    """[summary]

    Keyword Arguments:
        collection {str} -- company.collection (default: {None})
        project {dict} -- mongo projection (default: {None})
        filter_sm {dict} -- mongo filter (default: {None})
        instance {str} -- [description] (default: {None})
        db {[type]} -- [description] (default: {None})
        suffix {[type]} -- [description] (default: {None})
        output_format {str} -- [description] (default: {'df'})
        limit {int} -- [description] (default: {0})
    
    Returns:
        [type] -- [description]
    """
    conn = MongoConnectionSM(instance).conn

    db = conn[db][f"{collection}{suffix}"]

    if not filter_sm:
        filter_sm = {}
    if not suffix:
        suffix = ""
    if not instance:
        instance = ""
    if not project:
        project = {}
    if not db:
        db = ""

    # Acción

    if action == "find":

        response = db.find(filter_sm, project).limit(limit)

    elif action == "aggregate":

        response = db.aggregate(filter_sm)

    # Objeto de formato
    if output_format == "df":

        res = pd.DataFrame(list(response))

    if output_format == "list":

        res = list(response)

    conn.close()

    if sm_format:

        if sm_opt:

            res = make_format_df_summary_tracker(res, sm_opt=sm_opt, sm_index=sm_index)
    return res


dbs_reference = {  # ANALYTICS
    "analytics": {"db": "analytics", "suffix": "", "instance": ""},
    "adwords_account": {"db": "adwords", "suffix": "_account", "instance": ""},
    "analytics_funnel": {"db": "analytics", "suffix": "_funnel", "instance": ""},
    # BUDGET
    "budget_allocation": {"db": "budget_allocation", "suffix": "", "instance": ""},
    # CLV
    "clv": {"db": "clv", "suffix": "", "instance": ""},
    # COMPANY_DATA
    "company_data": {"db": "company_data", "suffix": "", "instance": ""},
    # FACEBOOK
    "facebook": {"db": "facebook", "suffix": "", "instance": ""},
    "facebook_ad_account": {"db": "facebook", "suffix": "_ad_account", "instance": ""},
    "facebook_adset": {"db": "facebook", "suffix": "_adset", "instance": ""},
    "facebook_audience": {
        "db": "facebook",
        "suffix": "_audienceinsights",
        "instance": "",
    },
    # SHOPIFY
    "shopify_orders": {"db": "shopify", "suffix": "_orders", "instance": ""},
    "shopify_view": {"db": "shopify", "suffix": "_orders_view", "instance": ""},
    "shopify_products": {"db": "shopify", "suffix": "_products", "instance": ""},
    "shopify_summary": {"db": "shopify", "suffix": "_summary", "instance": ""},
    "shopify_collect": {"db": "shopify", "suffix": "_collect", "instance": ""},
    "shopify_customerCollect": {
        "db": "shopify",
        "suffix": "_customerCollect",
        "instance": "",
    },
    # SHOP
    "shop_orders": {"db": "shop", "suffix": "_orders", "instance": ""},
    "shop_products": {"db": "shop", "suffix": "_products", "instance": ""},
    "shop_summary": {"db": "shop", "suffix": "_summary", "instance": ""},
    # WOOCOMMERCE
    "woocommerce_orders": {"db": "woocommerce", "suffix": "_orders", "instance": ""},
    "woocommerce_products": {
        "db": "woocommerce",
        "suffix": "_products",
        "instance": "",
    },
    "woocommerce_summary": {"db": "woocommerce", "suffix": "_summary", "instance": ""},
    # TRACKER
    "tracker_session": {"db": "tracker", "suffix": "_session", "instance": "_TRACKER"},
    "tracker_page_view": {
        "db": "tracker",
        "suffix": "_page_view",
        "instance": "_TRACKER",
    },
    # SUMMARY TRACKER
    "summary_tracker": {
        "db": "summary_tracker",
        "suffix": "_summary_tracker",
        "instance": "_SUMMARY_TRACKER",
    },
}


def make_consult_sm(
    collection=None,
    db_reference=None,
    filter_sm=None,
    project=None,
    output_format="df",
    sm_format=True,
    sm_opt=False,
    sm_index=False,
    limit=0,
    _id=False,
    action="find",
):
    """[summary]
    
    Keyword Arguments:
        collection {str} -- company.collection (default: {None})
        db_reference {str} -- key to dbs_reference (default: {None})
        filter_sm {dict} -- mongo filter (default: {None})
        project {dict} -- mongo project (default: {None})
        output_format {str} -- {'df':pd.DataFrame,'list':list} (default: {'df'})
        sm_format {bool} -- standar format to data (default: {True})
        sm_opt {bool} -- make var optimization over data (default: {True})
        sm_index {bool} -- set index (database_source,dimension,dimension_value,date_obtained) in data (default: {False})
        limit {int} -- mongo limit (default: {0})
    
    Returns:
        output_format object -- db response 
    """
    # Manejo de filtro y proyección
    if not _id:
        project = {**project, **{"_id": 0}}

    db_reference = dbs_reference[db_reference]

    json_consult = {
        "db": db_reference["db"],
        "suffix": db_reference["suffix"],
        "project": project,
        "instance": db_reference["instance"],
        "filter_sm": filter_sm,
        "collection": collection,
        "output_format": output_format,
    }

    res = make_consult(
        **json_consult,
        limit=limit,
        sm_format=sm_format,
        sm_opt=sm_opt,
        sm_index=sm_index,
        action=action,
    )

    return res


# ---------------------------- MAKE CONSULT SM BETA ----------------------------


def json_consult(db_reference):
    """Return a JSON with information necessary to mongo connection 
    
    Arguments:
        db_reference {str} -- reference to db
    
    Returns:
        dict -- JSON 
    """

    db_reference = dbs_reference[db_reference]

    json_consult = {
        "db": db_reference["db"],
        "suffix": db_reference["suffix"],
        "instance": db_reference["instance"],
    }

    return json_consult


def get_opt_df(df, db_reference, utc=False):
    """[summary]
    
    Arguments:
        df {[type]} -- [description]
        reference {[type]} -- [description]
    
    Keyword Arguments:
        utc {bool} -- [description] (default: {False})
    
    Returns:
        [type] -- [description]
    """
    opt_df = df.copy()
    opt_df = make_vars(opt_df, db_reference)
    df_int = opt_df.select_dtypes(include=[int]).copy()
    try:
        convert_int = df_int.apply(pd.to_numeric, downcast="int")
    except:
        convert_int = df_int.apply(pd.to_numeric, downcast="unsigned")

    df_float = opt_df.select_dtypes(include=[float]).copy()
    convert_float = df_float.apply(pd.to_numeric, downcast="float")

    df_object = opt_df.select_dtypes(include=[object]).copy()
    convert_object = df_object.copy()

    CATEGORICALS_VARS_ = set(CATEGORICALS_VARS).intersection(df_object.columns)

    for categorical_var in CATEGORICALS_VARS_:
        convert_object[categorical_var] = df_object[categorical_var].astype("category")

    DATETIME_VARS_ = set(DATETIME_VARS).intersection(df_object.columns)

    for datetime_var in DATETIME_VARS_:
        convert_object[datetime_var] = pd.to_datetime(df_object[datetime_var], utc=utc)

    opt_df[convert_int.columns] = convert_int
    opt_df[convert_float.columns] = convert_float
    opt_df[convert_object.columns] = convert_object
    return opt_df


def make_optimization(func):
    """Decorator to make optimization
    
    Arguments:
        func {func} -- make consult
    
    Returns:
        func -- decorator function
    """

    def wrapper(*args, **kwargs):
        response = func(*args, **kwargs)

        if "sm_opt" not in kwargs.keys():
            kwargs["sm_opt"] = False

        if kwargs["sm_opt"]:
            response = get_opt_df(response, db_reference=kwargs["db_reference"])

        return response

    return wrapper


def open_close_connection(func):
    """Decorator to open and close Mongo connection 
    
    Arguments:
        func {func} -- make consult
    
    Returns:
        func -- decorator function
    """

    def wrapper(*args, **kwargs):
        json_consult_ = json_consult(kwargs["db_reference"])
        conn = MongoConnectionSM(json_consult_["instance"]).conn
        response = func(
            *args, **kwargs, mongo_connection=conn, json_consult=json_consult_
        )
        conn.close()
        return response

    return wrapper


def make_output_format(func):
    """Decorator to make format to mongo response
    
    Arguments:
        func {func} -- make consult
    
    Returns:
        func -- decorator function
    """

    def wrapper(*args, **kwargs):
        response = func(*args, **kwargs)

        if "output_format" not in kwargs.keys():
            kwargs["output_format"] = "df"

        if kwargs["output_format"] == "df":
            response_ = pd.DataFrame(list(response))
        elif kwargs["output_format"] == "list":
            response_ = list(response)
        elif kwargs["output_format"] == "cursor":
            response_ = response

        return response_

    return wrapper


@dataclass
class MakeConsultSM:
    """Connection to mongo db 
    
    Returns:
        Any -- response from mongo db
    """

    company: object

    @property
    def collection(self):
        return self.company.collection

    @make_optimization
    @make_output_format
    @open_close_connection
    def find(
        self,
        filter_sm,
        project,
        db_reference=None,
        output_format=None,
        _id=False,
        mongo_connection=None,
        json_consult=None,
        sm_opt=False,
        sort=None,
        limit=0,
        suffix=None
    ):
        try:
            suffix_= suffix if suffix else json_consult.get("suffix", '')
        except:
            suffix_ = ''

        if not _id:
            project = {**project, **{"_id": 0}}

        db_conn = mongo_connection[json_consult["db"]][
            f"{self.collection}{suffix_}"
        ]

        if sort:
            return db_conn.find(filter_sm, project).sort(sort[0], sort[1]).limit(limit)
        return db_conn.find(filter_sm, project).limit(limit)

    @open_close_connection
    def distinct(
        self,
        field,
        filter_sm,
        db_reference=None,
        output_format=None,
        _id=False,
        mongo_connection=None,
        json_consult=None,
        sm_opt=False,
        limit=0,
    ):

        db_conn = mongo_connection[json_consult["db"]][
            f"{self.collection}{json_consult['suffix']}"
        ]

        return db_conn.distinct(field, filter_sm)

    @open_close_connection
    def count_documents(
        self,
        filter_sm,
        db_reference=None,
        output_format=None,
        _id=False,
        mongo_connection=None,
        json_consult=None,
        sm_opt=False,
        limit=0,
    ):

        db_conn = mongo_connection[json_consult["db"]][
            f"{self.collection}{json_consult['suffix']}"
        ]

        return db_conn.count_documents(filter_sm)

    @open_close_connection
    def delete_many_with_reference_date(self,mongo_connection=None, json_consult=None, db_reference=None, filter_sm=None, start_date=None):

        filter_sm = {"date_obtained": {"$gte": start_date}}
        db_conn = mongo_connection[json_consult["db"]][
            f"{self.collection}{json_consult['suffix']}"
        ]
        print("success with delete")
        return db_conn.delete_many(filter_sm)

    @make_optimization
    @make_output_format
    @open_close_connection
    def aggregate(
        self,
        pipeline,
        db_reference=None,
        output_format=None,
        mongo_connection=None,
        json_consult=None,
        sm_opt=False,
        allowDiskUse=False,
    ):

        db_conn = mongo_connection[json_consult["db"]][
            f"{self.collection}{json_consult['suffix']}"
        ]

        return db_conn.aggregate(pipeline, allowDiskUse=allowDiskUse)

    @open_close_connection
    def update(
        self,
        filter_sm,
        set_update,
        db_reference=None,
        many=False,
        upsert=False,
        mongo_connection=None,
        json_consult=None,
    ):

        db_conn = mongo_connection[json_consult["db"]][
            f"{self.collection}{json_consult['suffix']}"
        ]

        if many:
            db_conn.update_many(filter_sm, set_update, upsert=upsert)
            return "It's done"
        else:
            db_conn.update_one(filter_sm, set_update, upsert=upsert)
            return "It's done"

    @open_close_connection
    def remove(
        self, filter_sm, db_reference=None, mongo_connection=None, json_consult=None
    ):

        db_conn = mongo_connection[json_consult["db"]][
            f"{self.collection}{json_consult['suffix']}"
        ]

        db_conn.remove(filter_sm)

    @open_close_connection
    def insert_many(
        self, data_list, db_reference=None, mongo_connection=None, json_consult=None
    ):

        db_conn = mongo_connection[json_consult["db"]][
            f"{self.collection}{json_consult['suffix']}"
        ]

        db_conn.insert_many(data_list)

    @open_close_connection
    def insert_catalog(
        self, data_list, db_reference=None, mongo_connection=None, json_consult=None
    ):
        
        db_conn = mongo_connection[json_consult["db"]][
            f"product_catalog_{self.collection}"
        ]

        db_conn.insert_many(data_list)

    @open_close_connection
    def create_index(
        self,
        index,
        index_name=None,
        db_reference=None,
        mongo_connection=None,
        json_consult=None,
    ):

        db_conn = mongo_connection[json_consult["db"]][
            f"{self.collection}{json_consult['suffix']}"
        ]

        if index_name:
            db_conn.create_index(index, name=index_name)
        else:
            db_conn.create_index(index)

    @open_close_connection
    def drop_database(
        self, db_reference=None, mongo_connection=None, json_consult=None
    ):

        db_conn = mongo_connection[json_consult["db"]][
            f"{self.collection}{json_consult['suffix']}"
        ]

        db_conn.drop()

    @open_close_connection
    def bulk_write(
        self,
        requests,
        db_reference=None,
        many=False,
        ordered=False,
        mongo_connection=None,
        json_consult=None,
    ):

        db_conn = mongo_connection[json_consult["db"]][
            f"{self.collection}{json_consult['suffix']}"
        ]

        try:

            db_conn.bulk_write(requests, ordered=ordered)

        except BulkWriteError as bwe:

            response = bwe.details

            return response

    @open_close_connection
    def verify_collection_exists(
        self,
        requests=None,
        db_reference=None,
        many=False,
        ordered=False,
        mongo_connection=None,
        json_consult=None,
        db=None
    ):

        db_conn = mongo_connection[db]

        collections = db_conn.list_collection_names()

        return collections

@dataclass
class MultiFindMongo(MakeConsultSM):

    company: object

    @property
    def collection(self):
        return self.company.collection

    @property
    def shop(self):
        return self.company.database

    def func(self, i, pipeline, return_dict, db_reference):
        response = self.aggregate(
            pipeline, db_reference=db_reference, output_format="list"
        )

        return_dict[i] = response

        return return_dict

    def multifind(self, Pipelines, db_reference):

        manager = multiprocessing.Manager()

        return_dict = manager.dict()

        jobs = []

        for i, pipeline in enumerate(Pipelines):

            proc = multiprocessing.Process(
                target=self.func, args=[i, pipeline, return_dict, db_reference]
            )

            jobs.append(proc)

            proc.start()

        for proc in jobs:

            proc.join()

        return return_dict.values()
