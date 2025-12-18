# Built in libraries
from django.conf import settings
from dataclasses import dataclass

# Modules
from sensai.apps.utils.mongo_utils import MakeConsultSM
from sensai.apps.utils.utils import D_SHOPS as stores
from sensai.apps.base.models import Company
from sensai.apps.utils.models import Currency, CurrencyRates
from sensai.apps.utils.currency_handler import CurrencyHandler

# Third party libraries
from pymongo import UpdateOne
import pandas as pd
import numpy as np
import requests
import datetime


@dataclass
class SourceCurrencyConverter(MakeConsultSM):

    company: None
    source: str
    limit: int = 2000

    @property
    def collection(self):
        return self.company.collection

    @property
    def database(self):
        return self.company.database

    @property
    def new_currency(self):
        return self.company.currency

    @property
    def fields(self):
        return self.currency_fields[self.source]

    @property
    def currency_fields(self):
        fields = {
            "adwords": {
                "db_reference": "adwords_account",
                "date_field": "date",
                "date_split": " ",
                "currency_field": "currency",
                "currency_field_source": "adwords_account",
                "conversion_fields": {
                    "simple": ["spend"],
                    "composed": {"conversion": ["conversion_value"]},
                    "composed_filterable": {},
                },
                "projection": {"currency": 1, "conversion": 1, "date": 1, "spend": 1},
            },
            "facebook": {
                "db_reference": "facebook_ad_account",
                "date_field": "date_start",
                "date_split": " ",
                "currency_field": "account_currency",
                "currency_field_source": "facebook_adset",
                "conversion_fields": {
                    "simple": ["spend"],
                    "composed": {},
                    "composed_filterable": {
                        "action_values": {
                            "filter": "offsite_conversion.fb_pixel_purchase",
                            "filterable_field": "action_type",
                            "convert_field": "value",
                        }
                    },
                },
                "projection": {
                    "account_currency": 1,
                    "date_start": 1,
                    "action_values": 1,
                    "spend": 1,
                },
            },
            "orders": {
                "db_reference": f"{self.database}_orders",
                "date_field": stores[self.database]["created_at"],
                "currency_field": "currency",
                "currency_field_source": f"{self.database}_orders",
                "date_split": stores[self.database]["date_split"],
                "conversion_fields": {
                    "simple": [
                        stores[self.database]["total_unconverted"],
                        stores[self.database]["subtotal_unconverted"],
                        stores[self.database]["total_discount_unconverted"],
                    ],
                    "composed": {
                        "line_items": [
                            "price",
                            stores[self.database]["line_items_subtotal"],
                        ],
                        "shipping_lines": [
                            stores[self.database]["shipping_total_unconverted"],
                            stores[self.database]["shipping_discount"],
                        ],
                        "discount_applications": ["value"],
                        "discount_codes": ["amount"],
                        "coupon_lines": ["discount"],
                    },
                    "composed_filterable": {},
                },
                "projection": {
                    "currency": 1,
                    "date": 1,
                    "line_items": 1,
                    "shipping_lines": 1,
                    "discount_applications": 1,
                    "discount_codes": 1,
                    "coupon_lines": 1,
                    stores[self.database]["created_at"]: 1,
                    stores[self.database]["total_unconverted"]: 1,
                    stores[self.database]["subtotal_unconverted"]: 1,
                    stores[self.database]["total_discount_unconverted"]: 1,
                },
            },
        }
        return fields

    def get_frequent_currency(self):
        """Calculate highest frequency currency."""

        pipeline = [
            {"$match": {f"{self.fields['currency_field']}": {"$exists": True}}},
            {
                "$group": {
                    "_id": f"${self.fields['currency_field']}",
                    "count": {"$sum": 1},
                }
            },
            {"$sort": {"count": -1}},
            {"$limit": 1},
        ]
        orders_current_currency = self.aggregate(
            pipeline=pipeline,
            db_reference=self.fields["currency_field_source"],
            output_format="list",
        )[0]
        return orders_current_currency["_id"]

    def get_current_currencies(self, data):
        if self.fields["currency_field"] in list(data.columns):
            rates = data[self.fields["currency_field"]].unique()
        else:
            rates = [self.get_frequent_currency()]
        return rates

    def set_majority_currency(self, data):
        """Set highest frequency currency as source."""
        if self.fields["currency_field"] in list(data.columns):
            if not data[data[self.fields["currency_field"]].isnull()].empty:
                data[self.fields["currency_field"]] = data[
                    self.fields["currency_field"]
                ].fillna(self.get_frequent_currency())
        else:
            data[self.fields["currency_field"]] = self.get_frequent_currency()
        return data

    def get_source_data(self):
        """Get source data from db."""

        project = {k: v for k, v in self.fields["projection"].items() if k is not None}
        data = self.find(
            filter_sm={
                "$or": [
                    {f"new_{self.fields['currency_field']}": {"$exists": False}},
                    {
                        f"new_{self.fields['currency_field']}": {
                            "$ne": self.new_currency
                        }
                    },
                ]
            },
            project=project,
            db_reference=self.fields["db_reference"],
            sort=(self.fields["date_field"], 1),
            limit=self.limit,
            _id=True,
            output_format="df",
        )
        return data

    def format_date_field(self, data):
        data[self.fields["date_field"]] = data[self.fields["date_field"]].str.split(
            self.fields["date_split"]
        )
        data[self.fields["date_field"]] = data[self.fields["date_field"]].str[0]
        return data

    def convert_source_data(self, currency, val, rate, new_rate):
        """Perform conversion ops to value."""

        if currency == self.new_currency or val == 0:
            new_val = val
        else:
            new_val = round((float(val) / float(rate)) * float(new_rate), 2)
        return new_val

    def convert_composed_fields(self, currency, column, column_fields, rate, new_rate):
        """Convert list and dict fields in data source."""
        if isinstance(column, list):
            for item in column:
                for field in list(filter(None, column_fields)):
                    item[field] = self.convert_source_data(
                        currency, item[field], rate, new_rate
                    )
        elif isinstance(column, dict):
            for field in list(filter(None, column_fields)):
                column[field] = self.convert_source_data(
                    currency, column[field], rate, new_rate
                )
        return column

    def convert_composed_filterable_fields(
        self, currency, column, convert_field, filterable_field, filter_, rate, new_rate
    ):
        if isinstance(column, list):
            res = [
                (idx, action)
                for idx, action in enumerate(column)
                if action[filterable_field] == filter_
            ]
            if res:
                res = res[0]
                idx = res[0]
                value = res[1][convert_field]
                new_value = self.convert_source_data(currency, value, rate, new_rate)
                column[idx][convert_field] = new_value
        return column

    def get_min_max_dates(self, data, date_field):
        """Get period dates."""

        min_date = data[date_field].min()
        max_date = data[date_field].max()
        return min_date, max_date

    def get_currency_rates(self, start_date, end_date, currencies, suffix=""):
        """Get currency rates in period."""

        # Fill missing dates before updating
        CurrencyHandler(start_date, end_date).fill_missing_dates()

        currency_rec = Currency.objects.filter(name__in=currencies)
        currency_rates = CurrencyRates.objects.filter(
            currency__in=currency_rec, date__gte=start_date, date__lte=end_date
        )
        rates = list(currency_rates)
        rates_obj = [
            {
                f"{suffix}rate": c.rate,
                self.fields["date_field"]: str(c.date),
                f"{suffix}{self.fields['currency_field']}": c.currency.name,
            }
            for c in rates
        ]
        rates_df = pd.DataFrame(rates_obj)
        return rates_df

    def build_all_df(self, data, start_date, end_date):
        """Build conversion dataframe with period rates."""
        rates_to = self.get_currency_rates(
            start_date, end_date, [self.new_currency], suffix="new_"
        )
        rates_from = self.get_currency_rates(
            start_date, end_date, self.get_current_currencies(data)
        )
        data = pd.merge(
            data,
            rates_from,
            on=[self.fields["date_field"], self.fields["currency_field"]],
        )
        data = pd.merge(
            data,
            rates_to,
            on=[self.fields["date_field"], f"new_{self.fields['currency_field']}"],
        )
        return data

    def currencies_pipeline(self, data):
        """Process data to conversion."""

        # Split date field if required
        data = self.format_date_field(data)

        # Add new currency field
        data[f"new_{self.fields['currency_field']}"] = self.new_currency

        # Fill NAN or absent currency field
        data = self.set_majority_currency(data)

        # Get min max dates from source data
        start_date, end_date = self.get_min_max_dates(data, self.fields["date_field"])

        # Build whole rate dataframe
        data = self.build_all_df(data, start_date, end_date)

        # Apply conversion to simple fields dataframe
        simple_fields = list(filter(None, self.fields["conversion_fields"]["simple"]))
        [self.convert_simple_fields_wrapper(field, data) for field in simple_fields]

        # Apply conversion to composed fields
        composed_fields = self.fields["conversion_fields"]["composed"].keys()
        [self.convert_composed_fields_wrapper(field, data) for field in composed_fields]

        # Apply conversion to composed filterable fields
        composed_filterable_fields = self.fields["conversion_fields"][
            "composed_filterable"
        ].keys()
        [
            self.convert_composed_filterable_fields_wrapper(field, data)
            for field in composed_filterable_fields
        ]

        return data

    def convert_composed_filterable_fields_wrapper(self, field, data):
        if field not in data.columns:
            data[field] = np.nan
        c_field = self.fields["conversion_fields"]["composed_filterable"][field]
        data[f"new_{field}"] = data.apply(
            lambda row: self.convert_composed_filterable_fields(
                row["account_currency"],
                row[field],
                c_field["convert_field"],
                c_field["filterable_field"],
                c_field["filter"],
                row["rate"],
                row["new_rate"],
            ),
            axis=1,
        )
        return None

    def convert_simple_fields_wrapper(self, field, data):
        data[f"new_{field}"] = data.apply(
            lambda row: self.convert_source_data(
                row[self.fields["currency_field"]],
                row[field],
                row["rate"],
                row["new_rate"],
            ),
            axis=1,
        )
        return None

    def convert_composed_fields_wrapper(self, field, data):
        if field not in data.columns:
            data[field] = np.nan
        data[f"new_{field}"] = data.apply(
            lambda row: self.convert_composed_fields(
                row[self.fields["currency_field"]],
                row[field],
                self.fields["conversion_fields"]["composed"][field],
                row["rate"],
                row["new_rate"],
            ),
            axis=1,
        )
        return None

    def get_operational_fields(self):
        convertable_fields = (
            self.fields["conversion_fields"]["simple"]
            + list(self.fields["conversion_fields"]["composed"].keys())
            + list(self.fields["conversion_fields"]["composed_filterable"].keys())
        )
        convertable_fields = list(filter(None, convertable_fields))
        keepable_fields = [f"new_{field}" for field in convertable_fields]
        keepable_fields = ["_id"] + keepable_fields
        return convertable_fields, keepable_fields

    def get_update_ops(self, data):
        """Build bulk update operations."""

        convertable_fields, keepable_fields = self.get_operational_fields()
        data = data[keepable_fields]
        data = data.to_dict(orient="rows")
        currency_step = {f"new_{self.fields['currency_field']}": self.new_currency}
        update_ops = [
            UpdateOne(
                {"_id": data["_id"]},
                {
                    "$set": {
                        **currency_step,
                        **{
                            f"new_{field}": data[f"new_{field}"]
                            for field in convertable_fields
                        },
                    }
                },
            )
            for data in data
        ]
        return update_ops

    def update_source(self):
        """Perform data updates after conversion."""

        data = self.get_source_data()
        while not data.empty:
            data = self.currencies_pipeline(data)
            ops = self.get_update_ops(data)
            self.bulk_write(requests=ops, db_reference=self.fields["db_reference"])
            data = self.get_source_data()
