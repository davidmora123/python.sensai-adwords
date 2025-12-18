""" Sensai Auth
    App for customizing Drf authentication
"""
from django.apps import AppConfig

class ApiConfig(AppConfig):
    """ Set app name (can't use 'auth' cause is reserved) """
    name = 'sensai.apps.sensaiauth'
