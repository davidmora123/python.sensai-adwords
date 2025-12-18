import json
from sensai.apps.base.models import Integration
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Q


def get_mailchimp_token(company):
    try:
        data = Integration.objects.get(Q(company=company), Q(name='mailchimp'))
        credentials = json.loads(data.credentials)
        access_token = credentials['access_token']
        return access_token
    except ObjectDoesNotExist:
        return False
