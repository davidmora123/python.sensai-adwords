""" Base serializers """
import json
from rest_framework import serializers
from sensai.apps.base.models import (User,
                                     Company,
                                     Integration,
                                     PaidSource,
                                     UserCompany,
                                     CompanyConfig,)
# from sensai.apps.tracker.models import Tracker  # Comentado - no disponible
# from sensai.apps.customer_journey.models import CompanyUrlpath  # Comentado - no disponible
# from sensai.apps.payment.models import CompanyPlan  # Comentado - no disponible
# from sensai.apps.analyticsV4.utils_analytics_v4 import UtilsAnalyticsV4  # Comentado - no disponible
# from .triggers import SummaryTrigger  # Comentado - no disponible


class UserSerializer(serializers.ModelSerializer):
    """
    Default User serializer, used for de admin api
    """
    class Meta:
        model = User
        fields = '__all__'

class UserInCompanySerializer(serializers.ModelSerializer):
    """
    Default User serializer, used for de admin api
    """

    is_verified = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ('id', 'email', 'is_verified',)

    def get_is_verified(self, obj):
        email = obj.emailaddress_set.first()
        is_verified = email.verified
        return is_verified


class CompanySerializer(serializers.ModelSerializer):
    """
    Default Company serializer, used for de admin api
    """
    class Meta:
        model = Company
        exclude = ('credentials', 'excluded_emails', 'last_status_change', )

class PaidSourceSerializer(serializers.ModelSerializer):
    """
    Default PaidSource serializer, used for de admin api
    """
    class Meta:
        model = PaidSource
        fields = '__all__'

class CompanyDetailsSerializer(serializers.ModelSerializer):
    """
    Company serializer for the frontend
    """
    integrations = serializers.SerializerMethodField('company_integrations')
    with_paths = serializers.SerializerMethodField()
    with_summaries = serializers.SerializerMethodField()
    has_triggered_summaries = serializers.SerializerMethodField()
    payment_processor = serializers.SerializerMethodField()
    role = serializers.SerializerMethodField()

    def company_integrations(self, company):
        integrations = list()
        
        if company.credentials != '':
            credentials = json.loads(company.credentials)
            if 'shop' in credentials and 'type' in credentials['shop']:
                integrations.append(credentials['shop']['type'])
            else:
                integrations = integrations + list(credentials.keys())
        if Integration.objects.values('name').filter(company__pk=company.id).exists():
            other_ints = Integration.objects.values_list('name', flat=True).filter(company__pk=company.id)
            integrations = integrations + self.check_integrations(company, list(other_ints))
        # if Tracker.objects.filter(company=company, is_base=1).exists():  # Comentado - Tracker no disponible
        #     tracker = Tracker.objects.get(company=company, is_base=1)
        #     if tracker.status == 'recording':
        #         integrations = integrations + list(['tracker'])

        return integrations

    def get_with_summaries(self, company):
        # try:  # Comentado - SummaryTrigger no disponible
        #     return SummaryTrigger(company, '').has_completed_processes()
        # except Exception:
        return False
    
    def get_has_triggered_summaries(self, company):
        try:
            return company.process_set.filter(name="make_all_summaries").exists()
        except Exception:
            return False
    
    def get_with_paths(self, company):
        # return CompanyUrlpath.objects.filter(company=company).exists()  # Comentado - CompanyUrlpath no disponible
        return False

    def get_payment_processor(self, company):
        # try:  # Comentado - CompanyPlan no disponible
        #     company_plan = CompanyPlan.objects.get(company=company)
        #     return company_plan.payment_processor
        # except CompanyPlan.DoesNotExist:
        #     pass
        return None

    def get_role(self, company):
        try:
            user = self.context['request'].user
            user_role = UserCompany.objects.get(user=user, company=company).role
        except Exception:
            user_role = ''
        return user_role

    @staticmethod
    def check_integrations(company, integrations_list):
        # if 'facebook' in integrations_list:  # Comentado - facebook no disponible
        #     facebook = Integration.objects.get(company_id=company.id, name='facebook')
        #     facebook_credentials = json.loads(facebook.credentials)
        #     if  'ac_id' not in facebook_credentials:
        #         integrations_list.remove('facebook')
        # if 'analytics' in integrations_list:  # Comentado - analytics no disponible
        #     analytics = Integration.objects.get(company_id=company.id, name='analytics')
        #     analytics_credentials = json.loads(analytics.credentials)
        #     if  'view_id' not in analytics_credentials:
        #         integrations_list.remove('analytics')
        if 'adwords' in integrations_list:
            adwords = Integration.objects.get(company_id=company.id, name='adwords')
            adwords_credentials = json.loads(adwords.credentials)
            if  'customer_id' not in adwords_credentials:
                integrations_list.remove('adwords')
        return integrations_list

    class Meta:
        model = Company
        fields = ('id', 'name', 'domain', 'status', 'process_status', 'collection',
                  'integrations', 'timezone', 'with_paths', 'with_summaries',
                  'has_triggered_summaries', 'payment_processor', 'role', 'country', 'currency', 'comes_from',)

class CompanyIdsSerializer(serializers.ModelSerializer):
    """
    Default Company serializer, used for de admin api
    """
    class Meta:
        model = Company
        fields = ('id', 'name')

class UserDetailsSerializer(serializers.ModelSerializer):
    """
    User serializer for the frontend
    """
    companies = CompanyDetailsSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = ('id', 'first_name', 'last_name', 'email',
                  'is_active', 'groups',
                  'created_at', 'companies', 'company_id')

class ProcessStatusSerializer(serializers.ModelSerializer):
    """
    Company serializer to get or change the current process status
    """
    class Meta:
        model = Company
        fields = ('process_status',)

class UserDetailsCompanySerializer(serializers.ModelSerializer):
    """
    User serializer for the frontend
    """
    user_companies = CompanyDetailsSerializer(many=True, read_only=True)
    class Meta:
        model = User
        exclude = ('companies', 'password', 
                    'created_at', 'updated_at', 
                    'language', 'first_name',
                    'last_name', 'last_login',
                    'date_joined')

class UserCompaniesSerializer(serializers.ModelSerializer):
    """
    User companies serializer.
    """

    user = UserInCompanySerializer()
    class Meta:
        model = UserCompany
        fields = ('user', 'role',)

class CompanyConfigSerializer(serializers.ModelSerializer):
    """
    Company configuration serializer.
    """

    class Meta:
        model = CompanyConfig
        exclude = ('created_at', 'updated_at', )

class UpdateableResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField(required=True)
    link = serializers.BooleanField(default=True)


class UpdateableOrdersSerializer(serializers.Serializer):
    id = serializers.IntegerField(required=True)
    action = serializers.CharField(default="update_orders_data")
    link = serializers.BooleanField(default=True)
    retry = serializers.IntegerField(default=0)
    days = serializers.IntegerField(required=False, default=0)
    process_info = serializers.DictField(required=False, default={})


class UpdateableAnalitycs4Serializer(serializers.Serializer):
    id = serializers.IntegerField(required=True)
    action = serializers.CharField(default="update_analytics4_data")
    link = serializers.BooleanField(default=True)
    retry = serializers.IntegerField(default=0)
    days = serializers.IntegerField(required=False, default=0)
