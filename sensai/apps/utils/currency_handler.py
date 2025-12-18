#Built in libraries
from django.db.models import Min
from django.conf import settings
from dataclasses import dataclass
from datetime import datetime

# Modules
from sensai.apps.utils.models import Currency, CurrencyRates

# Third party libraries
import pandas as pd
import requests


@dataclass
class CurrencyHandler():
    start_date: str
    end_date: str
    base_currency: str = "EUR"


    def get_url(self, date):
        return f'http://data.fixer.io/api/{date}?access_key={settings.CURRENCY_API_KEY}&format=1&base={self.base_currency}'

    def get_rates(self, date):
        try:
            data = requests.get(self.get_url(date)).json()
            return data["rates"]
        except Exception as e:
            return []

    def get_period_dates(self):
        start_date = datetime.strptime(self.start_date, "%Y-%m-%d")
        end_date = datetime.strptime(self.end_date, "%Y-%m-%d")
        dates = pd.DataFrame({"date": pd.date_range(start_date, end_date,freq='d').strftime("%Y-%m-%d")})
        return dates
    
    def get_existing_dates(self):
        existing_dates = list(CurrencyRates.objects.filter(currency=1,
                                              date__gte=self.start_date,
                                              date__lte=self.end_date).values_list('date', flat=True))
        existing_dates = [str(date) for date in existing_dates]
        return existing_dates
    
    def get_missing_dates(self):
        existing_dates = self.get_existing_dates()
        required_dates = self.get_period_dates()['date'].to_list()
        missing_dates = list(set(required_dates) - set(existing_dates))
        missing_dates = pd.DataFrame({"date": missing_dates})
        return missing_dates
    
    def fill_missing_dates(self):
        missing_dates = self.get_missing_dates()
        if not missing_dates.empty:
            self.populate_currency_rates(missing_dates)

    def save_rates(self, date):
        rates = self.get_rates(date)
        currencies = list(rates.keys())
        new_currencies = ([CurrencyRates(**{"date": date,
                                            "currency": Currency.objects.get_or_create(name=currency)[0],
                                            "rate": rates[currency]}) for currency in currencies])
        CurrencyRates.objects.bulk_create(new_currencies, ignore_conflicts=True)
        
    def populate_currency_rates(self, dates_set):
        dates_set['date'].apply(lambda date: self.save_rates(date))
    
    def purge_currencies(self):
        currencies = Currency.objects.all().values_list('name', flat=True)
        c = list(currencies)
        c = list(set(c)).sort()
        mins = [Currency.objects.filter(name=c_).aggregate(Min('id'))['id__min'] for c_ in c]
        currencies_to_delete = Currency.objects.exclude(pk__in=mins)
        currencies_to_delete.delete()


