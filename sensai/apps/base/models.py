""" Sensai Metrics base models """

import logging
import datetime
from django.db import models
from django.contrib.auth.models import AbstractUser
from django_mysql.models import JSONField, Model
from .model_handlers import upload_logo_handler
import json

# Stubs for removed modules (kept for compatibility)
PROCESSES = {}
LOG_ERROR_CLASS = {}
RETRY_PROCESS = []

def send_messages_sqs(msg):
    """Stub function - AWS module removed"""
    pass

DATA_PROCESSES = [
    "get_adwords_data",
]

LOGGER = logging.getLogger("sensai")
# Create your models here.
"""
    Allowed status: ['signedup','registered','paying']
"""


class Company(models.Model):
    name = models.CharField(max_length=50)
    status = models.CharField(max_length=50, default="signedup")
    process_status = models.CharField(max_length=50, blank=True)
    database = models.CharField(max_length=50, default=None, null=True)
    platform = models.CharField(max_length=50, default=None, null=True)
    credentials = models.TextField(blank=True)
    sorting = models.TextField(blank=True)
    collection = models.CharField(max_length=50, unique=True)
    domain = models.CharField(max_length=150, default="www.sample.com")
    comes_from = models.CharField(max_length=50, default="sensaiapp")
    country = models.CharField(max_length=5, default="US")
    currency = models.CharField(max_length=5, default="USD")
    comes_from = models.CharField(max_length=20, default="sensaiapp")
    contact_email = models.CharField(max_length=255, default="sample@sensaimetrics.io")
    timezone = models.CharField(max_length=100, default="UTC")
    process_status = models.CharField(max_length=50, blank=True)
    last_status_change = models.DateTimeField(blank=True, default=datetime.datetime.now)
    excluded_emails = models.TextField(blank=True, default="[]")
    logo = models.ImageField(null=True, upload_to=upload_logo_handler)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "company"
        verbose_name = "company"
        verbose_name_plural = "companies"

    def __unicode__(self):
        return self.name


class CompanyConfig(Model):

    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    section = models.CharField(max_length=100)
    params = JSONField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "company_configuration"
        verbose_name = "Company Configuration"
        verbose_name_plural = "Company Configuration"

    def __unicode__(self):
        return self.section


class CompanyStats(models.Model):
    company = models.OneToOneField(Company, on_delete=models.CASCADE)
    recommended_plan = models.CharField(
        max_length=50, null=True, blank=True, default=""
    )
    current_plan = models.CharField(max_length=50, null=True, blank=True, default="")
    monthly_sessions = models.IntegerField(default=0)
    total_orders = models.IntegerField(default=0)
    has_enhanced_ec = models.BooleanField(default=0)
    paying = models.BooleanField(default=0)
    months_with_orders = models.IntegerField(default=0)
    monthly_revenue = models.IntegerField(default=0)
    has_analytics = models.BooleanField(default=0)
    has_analytics_products = models.BooleanField(default=0)
    has_facebook = models.BooleanField(default=0)
    has_adwords = models.BooleanField(default=0)
    has_funnel_classification = models.BooleanField(default=0)
    mailchimp_tag = models.CharField(max_length=30, blank=True, null=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "company_stats"
        verbose_name = "company stats"
        verbose_name_plural = "companies stats"

    def __unicode__(self):
        return self.company.name


class User(AbstractUser):
    companies = models.ManyToManyField(Company, through="UserCompany")
    company = models.ForeignKey(
        Company,
        on_delete=models.SET_NULL,
        related_name="company",
        blank=True,
        null=True,
        default=None,
    )
    language = models.CharField(max_length=50)
    nl = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "user"
        verbose_name = "SensaiUser"
        verbose_name_plural = "users"

    def __unicode__(self):
        return self.role


class UserCompany(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, default="admin")
    email_confirmed = models.IntegerField(default=0)
    activate_url = models.CharField(max_length=255, default="")
    invitee = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "user_companies"
        verbose_name = "User Companies"
        verbose_name_plural = "User Companies"

    def __unicode__(self):
        return self.role


class CompanyDataRemoval(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    email = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "company_data_removal"
        verbose_name = "Company Data Removal"
        verbose_name_plural = "Company Data Removal"

    def __unicode__(self):
        return self.email


class ProcessStatus(models.Model):
    status = models.CharField(max_length=50, blank=True, unique=True)
    message = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "process_status"
        verbose_name = "process status"
        verbose_name_plural = "process_statuses"

    def __unicode__(self):
        return self.status


class Integration(models.Model):
    TYPE_INTEGRATIONS = (
        ("S", "social"),
        ("M", "mailing"),
        ("P", "platform"),
    )
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    kind = models.CharField(max_length=1, choices=TYPE_INTEGRATIONS)
    credentials = models.TextField(blank=True)

    class Meta:
        db_table = "integration"
        verbose_name = "Integration"
        verbose_name_plural = "integrations"


class Process(models.Model):

    name = models.CharField(max_length=50)
    status = models.ForeignKey(ProcessStatus, on_delete=models.CASCADE)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    triggered_by = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    message = models.CharField(max_length=300, blank=True, null=True)
    owner = models.CharField(max_length=20, blank=True, null=True)

    def start_process(self, name, company=None, user_id=0):
        in_process_status = ProcessStatus.objects.get(status="in_process")
        related_processes = Process.objects.filter(name=name, company=company)
        if related_processes.exists():
            last_process = related_processes.latest("updated_at")
            if last_process.status == in_process_status:
                raise Exception(
                    f"There's another process of the same type running for this company {company.collection}"
                )

        self.name = name
        self.status = in_process_status
        self.company = company
        self.triggered_by = user_id
        # obj, created = self.update_or_create(name=name,
        #                                      company=company,
        #                                      defaults=path)
        return self.save()

    def end_process_successfully(self):
        success_status = ProcessStatus.objects.get(status="success")
        self.status = success_status
        self.save()

    def end_process_unsuccessfully(self, error=None, retry = 0):
        failure_status = ProcessStatus.objects.get(status="failure")
        self.status = failure_status
        self.save()
        if error:
            try:
                self.log_error(error)
            except:
                self.log_unexpected(error)

        self.retry_process(retry)

    def retry_process(self, retry):
        """Retry process - functionality removed with support/aws modules"""
        pass

    def log_unexpected(self, error):
        error = f"raw: {error.__class__.__name__ } : {error}"
        if len(error) > 300:
            error = error[:299]
        self.message = error
        self.owner = "sensai"
        self.save()

    def log_error(self, error):
        """Log error with fallback since support module was removed"""
        self.message = str(error)
        self.owner = "sensai"
        self.save()

    def get_log_class(self):
        """Stub method - support module removed"""
        return None

    @property
    def is_too_recent(self):
        timedelta = datetime.timedelta(hours=24)
        return (
            datetime.datetime.now(datetime.timezone.utc) - self.updated_at
        ) < timedelta

    @property
    def is_too_old(self):
        timedelta = datetime.timedelta(days=25)
        return (
            datetime.datetime.now(datetime.timezone.utc) - self.updated_at
        ) > timedelta

    @property
    def was_successful(self):
        return True if self.status_id == 3 else False

    class Meta:
        db_table = "process"
        verbose_name = "Process"
        verbose_name_plural = "Processes"


class PaidSource(models.Model):

    name = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "paid_source"
        verbose_name = "Paid Source"
        verbose_name_plural = "paid_sources"
