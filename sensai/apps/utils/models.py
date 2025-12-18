from django.db import models


class Currency(models.Model):
    name = models.CharField(max_length=3, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "currency"
        verbose_name = "Currency"
        verbose_name_plural = "Currencies"


class CurrencyRates(models.Model):
    currency = models.ForeignKey(Currency, on_delete=models.CASCADE)
    date = models.DateField(null=False)
    rate = models.DecimalField(decimal_places=10, max_digits=50, default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "currency_rates"
        verbose_name = "Currency Rate"
        verbose_name_plural = "Currency Rates"
        unique_together = (("currency", "date"),)
