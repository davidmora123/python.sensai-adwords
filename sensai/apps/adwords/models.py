from django.db import models
from datetime import datetime
from django.utils import timezone

# Create your models here.
class Location(models.Model):
    criteria_id = models.IntegerField()
    name = models.CharField(max_length=255)
    canonical_name = models.CharField(max_length=255)
    parent_id = models.IntegerField(null=True, blank=True)
    country_code = models.CharField(max_length=2)
    target_type = models.CharField(max_length=50)
    status = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'adwords_location'
        verbose_name = 'location'
        verbose_name_plural = 'locations'

    def __unicode__(self):
        return self.name