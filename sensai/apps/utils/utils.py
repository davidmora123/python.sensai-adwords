# -*- coding:utf-8 -*-


# ---------------------------------------- #
# Módulos
# ---------------------------------------- #

# ! NOTA Para los Sensai del futuro  OPTIMIZACIÓN
# Hacer las importaciones necesarias dentro de cada clase o método
# así evitaremos carga de módulos de forma innecesaria

# Settings
from django.conf import settings

# from sensai.apps.utils.mongo_utils import MakeConsultSM
from dataclasses import dataclass
from attrdict import AttrDict


# Series de tiempo variables
from datetime import datetime
from pandas import date_range
from datetime import timedelta
from dateutil import tz

# Conexión mongo
import os
import jmespath
import pymysql
from pymongo import MongoClient
import numpy as np
from numpy import nan

# PandasUtils
import pandas as pd
import json
import pytz
import random
import string

from .constants import BASE_SOURCES

DATE_FORMAT_YMD = "%Y-%m-%d"

# ---------------------------------------- #
# Métodos
# ---------------------------------------- #

# Series de tiempo variables


class TimeSeriesSM(object):
    def __init__(self, date_o, date_f):
        """
        Entradas:
            · date_o / str / YYYY-MM-DD
            · date_f / str / YYYY-MM-DD
        Salidas :
            · labels_f  / list - str / lista de fechas por frecuencia
            · frecuency / str / marca para agrupamiento
        """
        self.__date_o = date_o
        self.__date_f = date_f

    def __get_frecuency(self, delta_t_days):
        if delta_t_days <= 14:
            frecuency = "1D"
        elif (delta_t_days > 14) & (delta_t_days <= 59):
            frecuency = "7D"
        else:
            frecuency = "30D"
        return frecuency

    def get_timeserie(self, freq=True, int_format=False):
        delta_t = (
            datetime.strptime(self.__date_f, "%Y-%m-%d")
            - datetime.strptime(self.__date_o, "%Y-%m-%d")
        ).days
        frecuency = self.__get_frecuency(delta_t)
        labels_f = (
            date_range(
                start=self.__date_o, end=self.__date_f, closed=None, freq=frecuency
            )
            .astype(str)
            .tolist()
        )
        if self.__date_f not in labels_f:
            labels_f.insert(-1, self.__date_f)
        labels_f.sort()
        if freq:
            if int_format:

                return labels_f, int(frecuency.replace("D", ""))
            else:
                return labels_f, frecuency
        else:
            return labels_f


def get_str_dates(str_date, date_format="%Y-%m-%d"):
    """Convert a str date in a str date with a specif date format

    Arguments:
        str_date {str} -- str date

    Keyword Arguments:
        date_format {str} -- date format (default: {DATE_FORMAT_YMD})

    Returns:
        str -- str date with date_format
    """
    pd_date = (
        pd.to_datetime(str_date).tz_localize(None).replace(second=0, hour=0, minute=0)
    )
    str_YMD_date = datetime.strftime(pd_date.to_pydatetime(), date_format)
    return str_YMD_date


# ---------------------------------------------------------------------- #
# MongoConnectionSM
# ·················
# Conexión y consulta a mongodb
# ---------------------------------------------------------------------- #


class MongoConnectionSM(object):
    def __init__(self, db=""):
        self.__hostsm = settings.MONGO_DB["HOST"]
        self.__portsm = settings.MONGO_DB["PORT"]
        self.__usersm = settings.MONGO_DB["USER"]
        self.__passsm = settings.MONGO_DB["PASS"]
        self.db = db
        self.open_connection()

    def close_connection(self):
        self.conn = self.conn.close()
        self.status = 0

    def open_connection(self):
        self.conn = MongoClient(settings.MONGO_URI)
        self.status = 1

    @classmethod
    def with_mongo_connection(cls, decorated, db=""):
        """
        Decorator that supplies mongo instanced connection to a function
        and closes it when finished
        """

        def connection(*args, **kwargs):
            mongo = cls(db)
            mongo.open_connection()
            result = decorated(*args, **kwargs, mongo_connection=mongo.conn)
            mongo.close_connection()
            return result

        return connection


def make_consult(
    db="",
    source=None,
    collection=None,
    sub_collection=None,
    filter_sm=None,
    projection=None,
    limit=0,
    pipeline=None,
    option="find",
    out_format="df",
):
    """
    v1.3
    Consultas a base Mongo SM
    Entradas:
        db     / str / base de datos a consultar / v.e. : ('','_TRACKER')
        source / str / fuente a consultar / v.e. : ('woocommerce','tracker','shopify')
        collection / str / colección a consultar / v.e. : user collection
        sub_collection / str / sub colección a consultar / v.e. ('orders','products',etc.)
        filter_sm  / JSON / filtros a aplicar en la consulta / v.ej. {'$and':[{'$lt':10,'%gt':1}]}
        projection / JSON / projección esperada / v.ej. {'_id':0,'col1':1,'col1.subcol':1}
        limit / int / cantidad de registros esperados / limit == 0 : sin límites

    Salidas:
        df_res / pd.DataFrame / DataFrame con los registros de la consulta
    Notas:
        Trabaja con la Clase MongoConnectionSM
    """
    objMongo = MongoConnectionSM(db=db)
    db_tc = objMongo.conn[source]
    ss_db = db_tc["%s%s" % (collection, sub_collection)]

    if filter_sm is None:
        filter_sm = {}
    else:
        pass
    if option == "find":
        res = ss_db.find(filter_sm, projection=projection).limit(limit)
    elif option == "aggregate":
        res = ss_db.aggregate(pipeline)
    else:
        pass

    if out_format == "df":
        objMongo.close_connection()
        del objMongo
        return pd.DataFrame(list(res))
    else:
        return res


# ---------------------------------------------------------------------- #
# SQLConnectionSM
# ·················
# Conexión y consulta a SQLdb
# ---------------------------------------------------------------------- #


class SQLConnectionSM(object):
    def __init__(self, db=None):
        self.__hostsm = os.environ["HOST_SQL_SM"]
        self.__passsm = os.environ["PASS_SQL_SM"]
        self.__usersm = os.environ["USER_SQL_SM"]
        self.__portsm = 3306
        self.__db = db
        # self.__portsm = os.environ['PORT_SQL_SM']
        self.open_connection()

    def close_connection(self):
        self.conn = self.conn.close()
        self.status = 1

    def open_connection(self):
        self.conn = pymysql.connect(
            host=self.__hostsm, password=self.__passsm, user=self.__usersm, db=self.__db
        )
        self.__cursor = self.conn.cursor()

    def execute_query_and_fetchall(self, query):
        self.__cursor.execute(query)
        return self.__cursor.fetchall()


def get_company_paths(collection):
    """Return company's paths

    Arguments:
        collection {str} -- company's collection

    Returns:
        dict -- A dictionary with the company's paths to blog, products, checkout, etc.
    """
    query = (
        "SELECT name,path FROM company_urlpath WHERE company_id IN (SELECT id FROM company WHERE collection = '%s')"
        % collection
    )
    d_paths = {
        path[0]: path[1]
        for path in SQLConnectionSM("sensai").execute_query_and_fetchall(query)
    }
    return d_paths


def make_sql_consult(db, query, columns=None, output="df"):
    objSQL = SQLConnectionSM(db)
    res_query = objSQL.execute_query_and_fetchall(query)
    if output == "df":
        if columns is not None:
            res = pd.DataFrame(list(res_query), columns=columns)
        else:
            res = pd.DataFrame(list(res_query))
    elif output == "list":
        res = [e[0] for e in list(res_query)]
    return res


# ---------------------------------------------------------------------- #
# PandasUtils
# ·················
# Utilidades para Pandas
# ---------------------------------------------------------------------- #


class PandasUtils(object):
    def unlistify(df, column):
        s = (
            df.apply(lambda x: pd.Series(x[column]), axis=1)
            .stack()
            .reset_index(level=1, drop=True)
        )
        s.name = column
        df = df.drop(column, axis=1).join(s)
        return df

    def get_FieldsfromColumns(df, column, drop_c=True):
        """
        Este método abre los JSONs en columnas y devuelve cada valor del JSON como una columna nueva del
        DataFrame.
        Entradas:
        df     / DataFrame / DataFrame con información
        column / str       / Nombre de la columna a abrir
        drop_c / bool      / True  = eliminar la columna abierta
                             False = conservar la columna abierta
                             Por defecto True
        """
        if drop_c is True:
            res_df = pd.concat(
                [df.reset_index(drop="index"), pd.json_normalize(df[column])], axis=1
            ).drop(column, axis=1)
        elif drop_c is False:
            res_df = pd.concat(
                [df.reset_index(drop="index"), pd.json_normalize(df[column])], axis=1
            )
        return res_df


# ---------------------------------------------------------------------- #
# filter_orders
# ·················
# Filtros de datos en ordenes
# ---------------------------------------------------------------------- #


def filter_orders(df, shop):
    """
    Arguments:
        df {pd.DatataFrame} -- orders dataframe
        shop {str} -- woocommerce/shopify

    Returns:
        pd.DataFrame -- Filtered data
    """
    if shop == "woocommerce":
        df_res = df[
            ~df.status.isin(
                ["pending", "on-hold", "cancelled", "refunded", "failed", "-"]
            )
        ]
    elif shop in ["shopify", "shop"]:
        try:
            df_res = df[df.cancelled_at.astype(str) == "None"]
        except:
            df_res = df.copy()
    return df_res


# ---------------------------------------------------------------------- #
# get_channels, get_source,get_device,
# ·················
# Clasificación de datos  en TRACKER por fuente y canal
# ---------------------------------------------------------------------- #


def get_channels(df_con, domain, rename_df=True, rm=False):
    # NOTE: la base tiene un error de referral por refferal
    DROP_COLUMNS = ["refferal.host", "refferal.name", "refferal.search"]
    """
    Posible error en dict al usarlo como str !!!
    Solo debe ser sobre los valores y no las llaves !!!!
    """
    channels_prim = {
        "youtube|facebook|instagram|snapchat|pinterest": "social",
        "mail|outlook": "mailing",
    }
    res_df = PandasUtils.get_FieldsfromColumns(df_con, "channel_by_source").copy()
    # res_df.drop(['referral.host','referral.name','referral.search'],inplace=True,axis=1)
    L_DROP = set(DROP_COLUMNS).intersection(set(res_df.columns))
    res_df.drop(L_DROP, inplace=True, axis=1)

    if "refferal.type" in res_df.columns:
        referral_type = "refferal.type"
    elif "referral.type" in res_df.columns:
        referral_type = "referral.type"

    res_df[referral_type].fillna(0, inplace=True)

    tmp_df = res_df[res_df[referral_type] == 0].copy()
    for s, v in channels_prim.items():
        i_tmp = tmp_df[
            (tmp_df.source_page.str.lower().str.contains(s))
            | tmp_df.utm_params.astype(str).str.lower().str.contains(s)
            | (tmp_df.landing_page.str.lower().str.contains(s))
        ].index
        res_df[referral_type].loc[i_tmp] = v
        tmp_df = tmp_df[~tmp_df.index.isin(i_tmp)]

    index_pay = res_df[
        (res_df[referral_type] == "search") & (res_df.utm_params != {})
    ].index
    index_org = res_df[
        (res_df[referral_type] == "search") & (res_df.utm_params == {})
    ].index

    res_df[referral_type].loc[index_pay] = "paid"
    res_df[referral_type].loc[index_org] = "organic"

    index_dir = res_df[
        (res_df[referral_type] == 0)
        & res_df.source_page.str.lower().str.contains(domain)
    ][referral_type].index
    res_df[referral_type].loc[index_dir] = "direct"

    index_dir = res_df[(res_df[referral_type] == 0) & res_df.utm_params == {}][
        referral_type
    ].index
    res_df[referral_type].loc[index_dir] = "direct"

    index_ref = res_df[res_df[referral_type] == 0].index
    res_df[referral_type].loc[index_ref] = "referral"

    if rename_df:
        res_df.rename({referral_type: "channel"}, axis=1, inplace=True)
    if rm:
        res_df.drop(["source_page", "landing_page", "utm_params"], inplace=True, axis=1)
    return res_df


def get_info_order(row):
    return {"id": row[2], "dv": row[0], "device": row[1]}


def get_source(res_df, domain):
    """
    df_con = pd.DataFrame
    """
    if "utm_params" not in res_df.columns:
        res_df.drop_duplicates(inplace=True)

    if "source" not in res_df.columns:
        res_df["source"] = None

    for regex_source, source in BASE_SOURCES.items():
        mask = (
            (res_df.source_page.str.lower().str.contains(regex_source))
            | (res_df.landing_page.str.lower().str.contains(regex_source))
        ) & res_df.source.isna()
        res_df.loc[mask, "source"] = source

    # --------------------------------------------------------------------- #
    # googlePaid
    # --------------------------------------------------------------------- #
    mask = (res_df.source == "google") & (
        (res_df.utm_params.str.len() != 0)
        | (res_df.landing_page.str.contains("gclid"))
        | (res_df.landing_page.str.contains("gclsrc"))
        | (res_df.source_page.str.contains("gclid"))
        | (res_df.source_page.str.contains("gclsrc"))
    )

    res_df.loc[mask, "source"] = "googlePaid"
    # --------------------------------------------------------------------- #
    # direct
    # --------------------------------------------------------------------- #

    mask = (
        (res_df.source.isna())
        & (res_df.utm_params == {})
        & (~res_df.landing_page.str.contains("utm", na=False))
        & (~res_df.landing_page.str.contains("referral", na=False))
        & ((res_df.source_page.str.contains(domain)) | (res_df.source_page == ""))
    )
    res_df.loc[mask, "source"] = "direct"

    # --------------------------------------------------------------------- #
    # utms
    # --------------------------------------------------------------------- #
    try:
        res_df = PandasUtils.get_FieldsfromColumns(res_df, "utm_params", drop_c=False)
        res_df.drop(
            ["utm_content", "utm_campaign", "utm_medium", "utm_term"],
            axis=1,
            inplace=True,
        )
        mask = (res_df.utm_params != {}) & (res_df.source.isna())
        res_df.loc[mask, "source"] = res_df.loc[mask, "utm_source"]
    except (KeyError, AttributeError):
        pass

    # --------------------------------------------------------------------- #
    # referral
    # --------------------------------------------------------------------- #
    res_df.loc[res_df.source.isna(), "source"] = "referral"

    return res_df


def get_sources_ga(collection, df, rm=False):
    df_ = df.copy()
    df_["source"] = ""

    all_sources = (
        MongoConnectionSM("")
        .conn.company_data[collection]
        .find({"dimension": "sm:source"}, {"dimension_value"})[0]["dimension_value"]
    )
    try:
        all_sources.remove("referral")
    except ValueError:
        pass
    for source in all_sources:
        if source == "mailing":
            source = "mail"
        if not source.endswith("Paid"):
            df_["source"].loc[
                (df_.dimension_value.str.lower().str.contains(source, regex=True))
                & (df_.source == "")
            ] = source
        else:
            df_["source"].loc[
                (
                    df_.dimension_value.str.lower().str.contains(
                        source.replace("Paid", ""), regex=True
                    )
                )
                & (df_.dimension_value.str.lower().str.contains("cpc", regex=True))
            ] = source
    # df_.source.loc[(df_.dimension_value.str.contains('cpc')) & (~df_.dimension_value.str.lower().str.contains('facebook'))]  += 'Paid'
    df_["source"].loc[(df_.source == "")] = "referral"

    if rm:
        df_.drop(["dimension_value"], axis=1, inplace=True)
    return df_


def get_device(df, rename=False, rm=False):
    set_rm_columns = set(
        [
            "browser",
            "device.model",
            "device.vendor",
            "language",
            "size.height",
            "size.width",
            "so",
        ]
    )

    df = PandasUtils.get_FieldsfromColumns(df, "user_agent")
    df["device.type"].fillna("desktop", inplace=True)
    if rm:
        col_rm = list(set_rm_columns.intersection(set(df.columns)))
        df.drop(col_rm, axis=1, inplace=True)
    if rename:
        df.rename({"device.type": "device"}, axis=1, inplace=True)
    return df


# ---------------------------------------------------------------------- #
# get_deltatime_in_out,get_utc_to_local
# ·················
# Utilerias para TRACKER
# ---------------------------------------------------------------------- #


def get_deltatime_in_out(df_con, rm=False):
    df_con = df_con[df_con["in"].str.len() == df_con["out"].str.len()].dropna(
        subset=["in", "out"], how="any"
    )
    res_1 = PandasUtils.unlistify(df_con, "in").reset_index()
    res_2 = PandasUtils.unlistify(df_con, "out").reset_index()
    del df_con

    res_2["delta_in_out"] = pd.to_datetime(res_2["out"]) - pd.to_datetime(res_1["in"])
    res_2["in"] = res_1["in"]

    if rm:
        res_2.drop(["index", "in", "out"], inplace=True, axis=1)

    return res_2


def get_local_to_utc(date, timezone):
    local = pytz.timezone(timezone)
    local_dt = local.localize(date, is_dst=None)
    utc_dt = local_dt.astimezone(pytz.utc)
    return utc_dt


def get_date_from_str(date, kind=None):
    if kind == "start":
        date = datetime.strptime(date + "T00:00:00.000Z", "%Y-%m-%dT%H:%M:%S.%fZ")
    else:
        date = datetime.strptime(date + "T23:59:59.999Z", "%Y-%m-%dT%H:%M:%S.%fZ")
    return date


def from_utc_to_zone(date, timezone):
    from_zone = tz.gettz("UTC")
    to_zone = tz.gettz(timezone)
    utc = date.replace(tzinfo=from_zone)
    central = utc.astimezone(to_zone)
    return central


# ---------------------------------------------------------------------- #
# get_by_period, get_deltatime_in_out,check_min_date
# ·················
# Utileria para insights y subconjuntos de datos
# ---------------------------------------------------------------------- #


def get_by_period(
    db,
    period,
    projection,
    filter_sm,
    source,
    collection,
    sub_collection,
    rm=False,
    df_tots=False,
    db_param=None,
    limit=0,
    now=True,
    base_time=None,
):
    if now:
        base_time_ = datetime.utcnow()
        base_time = datetime.utcnow().strftime("%Y-%m-%d")
    elif (now is False) & (base_time is not None):
        base_time_ = datetime.strptime(base_time, "%Y-%m-%d")

    date_N_days_ago = (base_time_ - timedelta(days=period)).strftime("%Y-%m-%d")
    date_N_days_sec = (base_time_ - timedelta(days=period * 2)).strftime("%Y-%m-%d")
    df_con = make_consult(
        db=db,
        source=source,
        collection=collection,
        sub_collection=sub_collection,
        filter_sm=filter_sm,
        projection=projection,
        limit=0,
    )
    if df_con.empty:
        df_con_ago = pd.DataFrame()
        df_con_sec = pd.DataFrame()
        return df_con_ago, df_con_sec

    if (
        (source == "woocommerce")
        | (source == "shopify")
        | (source == "csv")
        | (source == "shop")
    ):
        created_at = D_SHOPS[source]["created_at"]
        df_con.rename({created_at: "start_date"}, inplace=True, axis=1)

    elif source == "facebook":
        df_con = PandasUtils.get_FieldsfromColumns(df_con, db_param)
        created_at = D_SHOPS[source]["created_at"]
        df_con.rename({"date_start": "start_date"}, inplace=True, axis=1)

    elif source == "adwords":
        df_con.date = pd.to_datetime(df_con.date)
        df_con.rename({"date": "start_date"}, inplace=True, axis=1)

    elif sub_collection == "_page_view":
        df_con.rename({"end_date": "start_date"}, inplace=True, axis=1)
    df_con_ago = df_con[
        (df_con.start_date <= base_time) & (df_con.start_date >= date_N_days_ago)
    ].copy()
    df_con_sec = df_con[
        (df_con.start_date >= date_N_days_sec) & (df_con.start_date < date_N_days_ago)
    ].copy()
    if rm:
        df_con_ago = df_con_ago.drop(["start_date"], axis=1).copy()
        df_con_sec = df_con_sec.drop(["start_date"], axis=1).copy()
    else:
        pass

    if df_tots:
        df_tot_ago = df_con[df_con.start_date < date_N_days_ago].copy()
        df_tot_sec = df_con[df_con.start_date < date_N_days_sec].copy()
        return df_con_ago, df_con_sec, df_tot_ago, df_tot_sec
    else:
        pass
    return df_con_ago, df_con_sec


def check_min_max_date(collection, sub_collection="_session", max_date=False):
    pipeline = [
        {
            "$group": {
                "_id": None,
                "mindate": {"$min": "$start_date"},
                "maxdate": {"$max": "$start_date"},
            }
        }
    ]
    option = "aggregate"
    res = make_consult(
        db="_TRACKER",
        source="tracker",
        sub_collection=sub_collection,
        collection=collection,
        pipeline=pipeline,
        option=option,
    )
    min_date = res.mindate.iloc[0]

    if max_date:
        max_date = res.maxdate.iloc[0]
        return min_date, max_date
    else:
        return min_date


def get_two_periods_min_max(collection, date_o, date_f):
    # No podemos comparar fechas por formato de la tz
    min_date, max_date = check_min_max_date(collection, max_date=True)
    min_date, max_date = (
        get_local_to_utc(min_date, "UTC"),
        get_local_to_utc(max_date, "UTC"),
    )
    if min_date <= date_o:
        date_a_o = None
        date_a_f = None
        date_t_o = date_o
        date_t_f = date_f
    elif (min_date > date_o) & (min_date <= date_f):
        date_a_o = date_o
        date_a_f = min_date
        date_t_o = min_date
        date_t_f = date_f
    elif min_date > date_f:
        date_a_o = date_o
        date_a_f = date_f
        date_t_o = None
        date_t_f = None
    elif date_f > max_date:
        date_t_f = max_date

    return date_a_o, date_a_f, date_t_o, date_t_f


# ---------------------------------------------------------------------- #
# make_df_opt_wc
# ·················
# Optimización de memoria para datos de WooCommerce
# ---------------------------------------------------------------------- #


DATE_FIELDS_WC = set(
    [
        "date_created",
        "date_created_gmt",
        "date_modified_gmt",
        "date_paid",
        "date_paid_gmt",
    ]
)
CAT_LIST_WC = set(
    [
        "status",
        "currency",
        "customer_ip_address",
        "version",
        "created_via",
        "customer_user_agent",
        "payment_method",
        "payment_method_title",
        "prices_include_tax",
    ]
)  # ,'address_1','address_2','city','company','country','first_name','last_name','state']
INT_LIST_WC = set(["customer_id", "id", "number", "parent_id"])  # ,'postcode']
FLOAT_LIST_WC = set(
    [
        "cart_tax",
        "discount_tax",
        "discount_total",
        "shipping_tax",
        "shipping_total",
        "total",
        "total_tax",
    ]
)


def make_df_opt_wc(df_op):
    date_fields = list(set(df_op.columns).intersection(DATE_FIELDS_WC))
    cat_list = list(set(df_op.columns).intersection(CAT_LIST_WC))
    int_list = list(set(df_op.columns).intersection(INT_LIST_WC))
    float_list = list(set(df_op.columns).intersection(FLOAT_LIST_WC))
    # df_op = PandasUtils.get_FieldsfromColumns(df,'billing')
    # Float
    df_op[float_list] = (
        df_op[float_list]
        .astype(float)
        .select_dtypes(include=["float"])
        .apply(pd.to_numeric, downcast="unsigned")
    )
    # Int
    df_op[int_list] = (
        df_op[int_list]
        .astype(int)
        .select_dtypes(include=["int"])
        .apply(pd.to_numeric, downcast="unsigned")
    )
    # Date
    for f in date_fields:

        df_op[f] = pd.to_datetime(df_op[f], format="%Y%m%d %H:%M:%S")
    # Cat
    cat_obj = df_op[cat_list]
    for col in cat_obj.columns:
        num_unique_values = len(cat_obj[col].unique())
        num_total_values = len(cat_obj[col])
        if num_unique_values / num_total_values < 0.5:
            df_op.loc[:, col] = cat_obj[col].astype("category")
        else:
            df_op.loc[:, col] = cat_obj[col]
    return df_op


# ---------------------------------------------------------------------- #
# D_SHOPS
# ·················
# Diccionarios para utilidades
# ---------------------------------------------------------------------- #
DATES = {"fb": {"time": "date_stop"}, "adwords": {"time": "date"}}


D_SHOPS = {
    "woocommerce": {
        "coupons": "new_coupon_lines",
        "code": "new_coupon_lines.code",
        "date": "date_paid",
        "discount_match": {"$match": {"total_discount": {"$gt": 0}}},
        "discount_diff": {
            "$addFields": {
                "total_discount": {"$subtract": ["$discount", "$item_price"]}
            }
        },
        "coupon_amount": "new_coupon_lines.discount",
        "email": "billing.email",
        "customer_id": "customer_id",
        "shipping_": "new_shipping_lines",
        "shipping_method_": "new_shipping_lines.method_title",
        "shipping_total_": "new_shipping_lines.total",
        "status_name": ["completed", "processing"],
        "items": "new_line_items",
        "items_price": "new_line_items.total",
        "items_name": "new_line_items.name",
        "products": "new_line_items",
        "products_name": "name",
        "date_suffix_start": "",
        "date_suffix_end": "",
        "date_split": "T",
        "only_price": "total",
        # --------------------------
        "billing": "billing",
        "shipping": "shipping",
        "created_at": "date_created",
        "discount": "discount_total",
        "discount_total": "discount_total",
        "line_items_subtotal": None,
        "line_items": "new_line_items",
        "line_items_id": "new_line_items.id",
        "item_name": "new_line_items.name",
        "name_items": "name",
        "total_items": "new_total",
        "item_total": "new_line_items.total",
        "item_sku": "new_line_items.sku",
        "quantity_items": "quantity",
        "total": "new_total",
        "total_unconverted":"total",
        "subtotal": "new_subtotal",
        "subtotal_unconverted":None,
        "total_discount": "new_total_discount",
        "total_discount_unconverted":"discount_total",
        "id": "id",
        "name": "name",
        "shipping_lines_title": "new_shipping_lines.method_title",
        "shipping_method_title": "method_title",
        "shipping_lines": "new_shipping_lines",
        "shipping_method": "method_title",
        "shipping_total": "shipping_total",
        "shipping_total_unconverted": "total",
        "shipping_discount": None,
        "total_line": "new_total",
        "id_line": "id",
        "coupon_lines": "new_coupon_lines",
        "payment_method": "payment_method",
        "state": "state",
        "_id": "_id",
        "status": "status",
        "exclusions": {"date_paid": {"$ne": None}},
        "product_variation_id": "variations",
        "order_variation_id": "new_line_items.variation_id",
        "variation_id": "variation_id",
        "product_canon_name": "name",
        "item_product_id": "new_line_items.product_id",
        "product_id": "wc_id",
        "variants": "variations",
    },
    "shopify": {
        "coupons": "new_discount_codes",
        "code": "new_discount_codes.code",
        "coupon_amount": "new_discount_codes.amount",
        "discount_match": {"$match": {"discount": {"$gt": 0}}},
        "discount_diff": {"$addFields": {"dummy": 0}},
        "date": "processed_at",
        "customer_id": "customer.id",
        "email": "email",
        "shipping_": "new_shipping_lines",
        "shipping_method_": "new_shipping_lines.title",
        "shipping_total_": "new_shipping_lines.price",
        "item_sku": "new_line_items.sku",
        "items_name": "new_line_items.title",
        "products": "new_line_items",
        "items_price": "new_line_items.price",
        "only_price": "price",
        "products_name": "title",
        "status_name": [None],
        "date_split": "T",
        "date_suffix_start": "T:00:00:00-06:00",
        "date_suffix_end": "T:23:59:59-06:00",
        # -------------------------------
        "billing": "billing_address",
        "shipping": "shipping_address",
        "created_at": "processed_at",
        "discount": "discount_applications",
        "discount_total": "discount_applications",
        "line_items_subtotal": "total_discount",
        "line_items": "new_line_items",
        "item_name": "new_line_items.title",
        "total_items": "price",
        "coupon_lines": "new_coupon_lines",  # Revisar
        "name_items": "name",
        "name": "title",
        "shipping_total": "price",
        "shipping_total_unconverted": "price",
        "quantity_items": "quantity",  # Revisar
        "total": "new_total_price",
        "total_unconverted":"total_price",
        "subtotal": "new_subtotal_price",
        "subtotal_unconverted":"subtotal_price",
        "total_discount": "new_total_discounts",
        "total_discount_unconverted":"total_discounts",
        "shipping_discount": "discounted_price",
        "shipping_lines_title": "new_shipping_lines.title",
        "shipping_method_title": "title",
        "shipping_lines": "new_shipping_lines",
        "shipping_method": "title",
        "total_line": "new_total",  # Revisar
        "id_line": "id",  # Revisar
        "id": "order_number",
        "payment_method": "processing_method",
        "_id": "_id",
        "state": "province",
        "status": "cancelled_at",
        "cancelled_at": "cancelled_at",
        "exclusions": {"cancelled_at": None},
        "product_variation_id": "variants.id",
        "order_variation_id": "new_line_items.variant_id",
        "product_canon_name": "title",
        "product_id": "id",
        "item_product_id": "new_line_items.product_id",
        "variation_id": "variant_id",
        "variant": "variants",
        #----------------------------
        "payment_terms": "payment_terms",
        "read_transactions": "read_transactions",
        "processing_method": "processing_method",
        "financial_status" : "financial_status",
        "read_all_orders": "read_all_orders",
    },
    "shop": {
        "coupons": "new_discount_codes",
        "code": "new_discount_codes.code",
        "coupon_amount": "new_discount_codes.amount",
        "discount_match": {"$match": {"discount": {"$gt": 0}}},
        "discount_diff": {"$addFields": {"dummy": 0}},
        "date": "processed_at",
        "customer_id": "customer.customer_id",
        "email": "email",
        "shipping_": "new_shipping_lines",
        "shipping_method_": "new_shipping_lines.title",
        "shipping_total_": "new_shipping_lines.price",
        "item_sku": "new_line_items.sku",
        "items_name": "new_line_items.title",
        "items_price": "new_line_items.price",
        "products_name": "title",
        "products": "new_line_items",
        "status_name": [None],
        "date_suffix_start": "T:00:00:00-06:00",
        "date_suffix_end": "T:23:59:59-06:00",
        # -------------------------------
        "billing": "billing_address",
        "shipping": "shipping_address",
        "created_at": "processed_at",
        "date_split": " ",
        "discount": "discount_applications",
        "discount_total": "discount_applications",
        "line_items_subtotal": "total_discount",
        "line_items": "new_line_items",
        "item_name": "new_line_items.title",
        "total_items": "price",
        "coupon_lines": "new_coupon_lines",  # Revisar
        "name_items": "name",
        "name": "title",
        "shipping_total": "price",
        "shipping_total_unconverted": "price",
        "quantity_items": "quantity",  # Revisar
        "total": "new_total_price",
        "total_unconverted":"total_price",
        "subtotal": "new_subtotal",
        "subtotal_unconverted":"subtotal_price",
        "total_discount": "new_total_discount",
        "total_discount_unconverted":"total_discounts",
        "shipping_discount": "discounted_price",
        "shipping_lines_title": "new_shipping_lines.title",
        "shipping_method_title": "title",
        "shipping_lines": "new_shipping_lines",
        "shipping_method": "title",
        "total_line": "new_total",  # Revisar
        "id_line": "id",  # Revisar
        "id": "order_id",
        "payment_method": "processing_method",
        "_id": "_id",
        "state": "province",
        "status": "cancelled_at",
        "cancelled_at": None,
        "exclusions": None,
        "product_variation_id": "variants.variant_id",
        "order_variation_id": "new_line_items.variant_id",
        "product_canon_name": "title",
        "product_id": "product_id",
        "item_product_id": "new_line_items.product_id",
        "variation_id": "variant_id",
        "variant": "variants",
        "only_price": "price",
    },
    "facebook": {"created_at": "date_start"},
    "analytics": {"created_at": "date_obtained"},
}


DATE_FORMAT_YMD = "%Y-%m-%d"


def get_data_summary(
    tmp_conn,
    date,
    metrics,
    dimensions,
    dimension_value,
    _id=False,
    set_index="dimension_value",
    database_source=None,
    dimension=False,
):
    filter_sm = {
        "database_source": {"$in": [database_source, "analytics"]},
        "date_obtained": date,
        "$and": [
            {"dimension_value": {"$in": dimension_value}},
            {"dimension": {"$in": dimensions}},
        ],
    }
    projection = {metric: 1 for metric in metrics}
    if dimension:
        projection.update({"dimension_value": 1, "database_source": 1, "dimension": 1})
    else:
        projection.update({"dimension_value": 1, "database_source": 1})
    if not _id:
        projection.update({"_id": 0})
    d_res = pd.DataFrame(list(tmp_conn.find(filter=filter_sm, projection=projection)))

    if d_res.empty:
        d_res = pd.DataFrame({"dimension_value": dimension_value})
        for metric in metrics:
            d_res[metric] = 0
        d_res["database_source"] = database_source
    zero_columns = set(metrics).difference(d_res.columns.tolist())
    for col in zero_columns:
        d_res[col] = 0

    if (
        len(
            set(d_res.database_source.unique().tolist()).difference(
                ["analytics", database_source]
            )
        )
        == 0
    ):
        if database_source in d_res.database_source.unique().tolist():
            d_res = d_res[d_res.database_source == database_source]
        else:
            d_res = d_res[d_res.database_source == "analytics"]
    d_res = d_res.fillna(0).drop("database_source", axis=1)
    d_res = d_res.set_index(set_index)
    return d_res


def get_data_summary_rows(
    tmp_conn,
    date,
    metrics,
    dimensions,
    dimension_value,
    _id=False,
    set_index="dimension_value",
    database_source=None,
    dimension=False,
):
    filter_sm = {
        "database_source": {"$in": [database_source, "analytics"]},
        "date_obtained": date,
        "$and": [
            {"dimension_value": {"$in": dimension_value}},
            {"dimension": {"$in": dimensions}},
        ],
    }
    projection = {metric: 1 for metric in metrics}
    if dimension:
        projection.update({"dimension_value": 1, "database_source": 1, "dimension": 1})
    else:
        projection.update({"dimension_value": 1, "database_source": 1})
    if not _id:
        projection.update({"_id": 0})
    d_res = pd.DataFrame(list(tmp_conn.find(filter=filter_sm, projection=projection)))

    if d_res.empty:
        d_res = pd.DataFrame({"dimension_value": dimension_value})
        for metric in metrics:
            d_res[metric] = np.empty((len(d_res), 0)).tolist()
        d_res["database_source"] = database_source
    zero_columns = set(metrics).difference(d_res.columns.tolist())
    for col in zero_columns:
        d_res[col] = np.empty((len(d_res), 0)).tolist()

    if (
        len(
            set(d_res.database_source.unique().tolist()).difference(
                ["analytics", database_source]
            )
        )
        == 0
    ):
        if database_source in d_res.database_source.unique().tolist():
            d_res = d_res[d_res.database_source == database_source]
        else:
            d_res = d_res[d_res.database_source == "analytics"]
    # d_res = d_res.fillna(np.empty((len(d_res), 0)).tolist())
    for metric in metrics:
        for row in d_res.loc[d_res[metric].isnull(), metric].index:
            d_res.at[row, metric] = []
    d_res = d_res.drop("database_source", axis=1)
    d_res = d_res.set_index(set_index)
    return d_res


def make_consult_summary(
    collection,
    date_o,
    date_f,
    metrics,
    dimensions,
    dimension_value,
    _id=False,
    database_source="tracker",
):
    conn = MongoConnectionSM("_SUMMARY_TRACKER").conn.summary_tracker[
        "%s_summary_tracker" % collection
    ]
    date_o = datetime.strftime(
        datetime.strptime(date_o, DATE_FORMAT_YMD) - timedelta(1), DATE_FORMAT_YMD
    )
    date_f = check_max_dates(conn, collection, date_f)
    df1 = get_data_summary(
        conn,
        date_o,
        metrics,
        dimensions,
        dimension_value,
        _id=_id,
        database_source=database_source,
    )
    df2 = get_data_summary(
        conn,
        date_f,
        metrics,
        dimensions,
        dimension_value,
        _id=_id,
        database_source=database_source,
    )

    d_res = df2.subtract(df1, fill_value=0)
    d_res[d_res < 0] = 0
    d_res = d_res.to_dict()
    return d_res


def check_max_dates(conn, collection, date_f):
    conn = MongoConnectionSM("_SUMMARY_TRACKER").conn.summary_tracker[
        "%s_summary_tracker" % collection
    ]
    maxdate = conn.find_one(sort=[("date_obtained", -1)], projection={"_id": 0})[
        "date_obtained"
    ]
    if date_f > maxdate:
        date_f = maxdate
    return date_f


def get_max_date_summary(collection):
    project = {"date_obtained": 1, "_id": 0}
    sort = [("date_obtained", -1)]

    conn = MongoConnectionSM("_SUMMARY_TRACKER").conn.summary_tracker[
        "%s_summary_tracker" % collection
    ]
    maxdate_analytics = list(
        conn.find({"database_source": "analytics"}, project, sort=sort, limit=1)
    )[0]["date_obtained"]
    maxdate_orders = list(
        conn.find({"database_source": "orders"}, project, sort=sort, limit=1)
    )[0]["date_obtained"]
    maxdate = min(maxdate_orders, maxdate_analytics)
    return maxdate


def check_max_dates_beta(collection, date_o, date_f):
    # conn = MongoConnectionSM('_SUMMARY_TRACKER').conn.summary_tracker['%s_summary_tracker'%collection]
    # maxdate = conn.find_one(sort=[("date_obtained", -1)],projection={'_id':0})["date_obtained"]
    maxdate = get_max_date_summary(collection)
    if date_o > maxdate:
        date_o = maxdate
    if date_f > maxdate:
        date_f = maxdate
    return date_o, date_f


def get_periods_ago_sec(date_o, date_f):
    delta_t = (
        datetime.strptime(date_f, DATE_FORMAT_YMD)
        - datetime.strptime(date_o, DATE_FORMAT_YMD)
    ).days
    date_o_ago = date_o
    date_f_ago = date_f
    date_f_sec = datetime.strftime(
        datetime.strptime(date_o_ago, DATE_FORMAT_YMD) - timedelta(0), DATE_FORMAT_YMD
    )
    date_o_sec = datetime.strftime(
        datetime.strptime(date_o_ago, DATE_FORMAT_YMD)
        - timedelta(1)
        - timedelta(delta_t - 1),
        DATE_FORMAT_YMD,
    )
    return date_o_ago, date_f_ago, date_f_sec, date_o_sec


# DATES TO COMPANY DATA

# Summary
def get_min_max_dates_summary(company, database_source, db="", send=True):
    database = "summary_tracker"
    dimValue = "summary%s" % database_source.capitalize()
    pipeline = [
        {"$match": {"database_source": database_source}},
        {
            "$group": {
                "_id": "$dimension",
                "max_date": {"$max": "$date_obtained"},
                "min_date": {"$min": "$date_obtained"},
            }
        },
    ]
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


# Orders
def get_min_max_dates_orders(company, send=True):
    date_obtained = D_SHOPS[company.database]["created_at"]
    database = f"{company.database}_orders"
    dimValue = "orders"
    pipeline = [
        {
            "$group": {
                "_id": None,
                "max_date": {"$max": "$%s" % (date_obtained)},
                "min_date": {"$min": "$%s" % (date_obtained)},
            }
        }
    ]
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


# Analytics
def get_min_max_dates_analytics(company, send=True):
    database = "analytics"
    dimValue = "analytics"
    pipeline = [
        {"$match": {"date_obtained": {"$ne": "(other)"}}},
        {
            "$group": {
                "_id": "$dimension",
                "max_date": {"$max": "$date_obtained"},
                "min_date": {"$min": "$date_obtained"},
            }
        },
        {
            "$match": {
                "_id": {
                    "$in": [
                        "ga:totals",
                        "ga:sourceMedium",
                        "ga:deviceCategory",
                        "ga:productName",
                        "mcf:sourceMediumPath",
                    ]
                }
            }
        },
    ]
    JSON = get_min_max_dates(company, pipeline, dimValue, database)
    if send:
        if len(JSON) == 0:
            pass
        else:
            send_dates_to_company_data(company, JSON)
    else:
        return JSON


def get_min_max_dates_analytics_funnel(company, send=True):
    from sensai.apps.utils.mongo_utils import MakeConsultSM

    database = "analytics_funnel"
    dimValue = "analyticsFunnel"
    project = {"dimension": 1, "start_time": 1, "_id": 0}
    min_date = MakeConsultSM(company).find(
        {},
        project,
        sort=["start_time", 1],
        limit=1,
        db_reference=database,
        output_format="df",
    )
    min_date.rename(columns={"start_time": "min_date"}, inplace=True)
    max_date = MakeConsultSM(company).find(
        {},
        project,
        sort=["start_time", -1],
        limit=1,
        db_reference=database,
        output_format="df",
    )
    max_date.rename(columns={"start_time": "max_date"}, inplace=True)
    try:
        JSON = {
            "dimension": "infoDate",
            "dimension_value": dimValue,
            "maxdate": max_date.iloc[0]["max_date"],
            "mindate": min_date.iloc[0]["min_date"],
        }
        max_date["min_date"] = min_date["min_date"]
        JSON["moreInfo"] = max_date.to_dict("records")
    except (KeyError, IndexError):
        JSON = {}
    if send:
        if not JSON:
            pass
        else:
            send_dates_to_company_data(company, JSON)
    else:
        return JSON


def send_dates_to_company_data(company, JSON):
    from sensai.apps.utils.mongo_utils import MakeConsultSM

    MakeConsultSM(company).update(
        {"dimension_value": JSON["dimension_value"]},
        {"$set": JSON},
        db_reference="company_data",
        upsert=True,
    )


def make_date_JSON(dv=None, min_date=None, max_date=None, info=None):
    JSON = {
        "dimension": "infoDate",
        "dimension_value": dv,
        "maxdate": max_date,
        "mindate": min_date,
        "moreInfo": info,
    }
    return JSON


def get_min_max_dates(company, pipeline, dimension_value, database):
    from sensai.apps.utils.mongo_utils import MakeConsultSM

    df_dates = MakeConsultSM(company).aggregate(
        pipeline, db_reference=database, output_format="df"
    )
    df_dates.rename(columns={"_id": "dimension"}, inplace=True)
    if df_dates.empty:
        JSON = {}
    else:
        max_date = df_dates.max_date.min()
        min_date = df_dates.min_date.min()
        info = df_dates.to_dict("records")
        JSON = make_date_JSON(
            dimension_value, min_date=min_date, max_date=max_date, info=info
        )
    return JSON


# Last Update data


def send_last_update_date(company, database_source, mongo_connection=None):
    """send last date of update data

    Arguments:
        collection {str} -- user.company.collection
        database_source {str} -- analytics/orders/summaryOrders/summaryAnalytics/analyticsFunnel|

    Keyword Arguments:
        mongo_connection {pymongo.mongo_client.MongoClient} -- db connection (default: {None})
    """
    from sensai.apps.utils.mongo_utils import MakeConsultSM

    filter_sm = {"dimension_value": database_source}
    dbset = {
        "$set": {"last_update": datetime.strftime(datetime.today(), DATE_FORMAT_YMD)}
    }
    MakeConsultSM(company).update(
        filter_sm, dbset, db_reference="company_data", upsert=True
    )


def get_values_DSHOPS(shop, *keys):
    """Return values from D_SHOPS to a specific

    Arguments:
        shop {str} -- company.shop

    Returns:
        tuple -- tuple with values to each key
    """
    return list(jmespath.search(f"{shop}.{key}", D_SHOPS) for key in keys)


def convert_date(date, strftime=True, date_format=DATE_FORMAT_YMD):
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
        date_ = datetime.strftime(date, date_format)
    else:
        date_ = datetime.strptime(date, date_format)
    return date_


def check_status(companies, valid_status=["active", "non_renewing", "in_trial"]):

    from sensai.apps.payment.models import CompanyPlan

    companies_without_valid_plan = []
    for company in companies:
        try:
            if not CompanyPlan.objects.get(company=company.id).status in valid_status:
                companies_without_valid_plan.append(company.id)
        except:
            companies_without_valid_plan.append(company.id)

    companies = companies.exclude(id__in=companies_without_valid_plan)

    return companies


def exclude_companies_w_invalid_plan(
    valid_status=["active", "non_renewing", "in_trial"]
):

    from sensai.apps.payment.models import CompanyPlan
    from sensai.apps.payment.models import Company

    companies = Company.objects.all()
    companies_without_valid_plan = []

    for company in companies:
        try:
            if not CompanyPlan.objects.get(company=company.id).status in valid_status:
                companies_without_valid_plan.append(company.id)
        except:
            companies_without_valid_plan.append(company.id)

    return companies_without_valid_plan

def generate_random_password(length):
    characters = string.ascii_letters + string.digits + string.punctuation
    password = ''.join(random.choice(characters) for i in range(length))
    return password