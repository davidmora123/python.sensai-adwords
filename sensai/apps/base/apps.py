from django.apps import AppConfig


class BaseConfig(AppConfig):
    name = 'sensai.apps.base'

    def ready(self):
        import sensai.apps.base.signals
