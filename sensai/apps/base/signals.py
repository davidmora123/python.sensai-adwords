""" File to register django signals """
from django.db.models.signals import post_save, post_delete, pre_save
from django.dispatch import receiver
from django.conf import settings
from django.core.mail import send_mail

# from sensai.apps.insights.models import CustomInsight  # Comentado - no disponible
# from .triggers import SummaryTrigger  # Comentado - no disponible
from .models import Process, Company, User, UserCompany, Process
from sensai.apps.utils.mongo_utils import dbs_reference, MakeConsultSM
from sensai.apps.utils.currency_source_converter import SourceCurrencyConverter
# from sensai.apps.marketing.product_name_mapper import ProductNameMapper  # Comentado - no disponible

import threading

class CurrencyThread(threading.Thread):
    def __init__(self, company, **kwargs):
        self.company = company
        super(CurrencyThread, self).__init__(**kwargs)

    def run(self):
        process_instance = Process()
        process_instance.start_process('currency_conversion', company=self.company)
        try:
            # SourceCurrencyConverter(self.company, 'orders', 2000).update_source()  # Comentado - orders no disponible
            SourceCurrencyConverter(self.company, 'adwords', 2000).update_source()
            # SourceCurrencyConverter(self.company, 'facebook', 2000).update_source()  # Comentado - facebook no disponible
            # MakeConsultSM(self.company).update(filter_sm={},  # Comentado - orders no disponible
            #                                    set_update={"$unset": {"sensai_line_items": ""}},
            #                                    db_reference=f'{self.company.database}_orders')
            #
            # ProductNameMapper(company=self.company).update_orders()  # Comentado - ProductNameMapper no disponible
        except Exception:
            process_instance.end_process_unsuccessfully()
        process_instance.end_process_successfully()
        


# @receiver(post_save, sender=Process)  # Comentado - depende de SummaryTrigger
# def notify_trigger(sender, instance, **kwargs): # pylint: disable=unused-argument
#     """
#     Receives process and get info from it
#     """
#     process = instance
#     if process.was_successful:
#         company = process.company
#         SummaryTrigger(company, process.name).main()

def generate_unique_random_collection():
    while True:
        random_collection = User.objects.make_random_password(length=6)
        if not Company.objects.filter(collection=random_collection).exists():
            return random_collection

@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_company(sender, instance=None, created=False, **kwargs): # pylint: disable=unused-argument
    if created:
        if not instance.company:
            company = Company.objects.create(collection=generate_unique_random_collection())
            instance.company = company
            UserCompany.objects.create(user=instance, company=company, role='admin', invitee=False)
            instance.save()
            # insight = [  # Comentado - CustomInsight no disponible
            #     {
            #         "a_user_who": {
            #             "metric": "comes_from",
            #             "metric_value": "sm:sessions",
            #             "dimension": "sm:source",
            #             "dimension_value": "facebook",
            #             "exact_param": False
            #         },
            #         "more_likely": {
            #             "metric": "buys",
            #             "metric_value": "sm:transactions",
            #             "dimension": "sm:totals",
            #             "dimension_value": "totals",
            #             "exact_param": False,
            #             "same_session": "all"
            #         },
            #         "vs": {
            #             "all": False,
            #             "metric": "comes_from",
            #             "metric_value": "sm:sessions",
            #             "dimension": "sm:source",
            #             "dimension_value": "google",
            #             "exact_param": False
            #         }
            #     }
            # ]
        # try:  # Comentado - CustomInsight no disponible
        #     ci = CustomInsight(company=instance.company, insight=insight)
        #     ci.save()
        # except Exception:
        #     pass
        content = f"New user created : {instance.email}, collection: {instance.company.collection}"
        send_mail(
            "[Sensai Metrics] New user created",
            content,
            settings.DEFAULT_FROM_EMAIL,
            settings.DAILY_ERROR_REPORT_RECIPIENTS,
            fail_silently=True,
        )

@receiver(post_delete, sender=Company, dispatch_uid='remove_user_company')
def remove_user_company(sender, instance, using, **kwargs):
    collection = instance.collection
    for db in list(dbs_reference.keys()):
        try:
            conn = MakeConsultSM(collection)
            conn.drop_database(db_reference=db)
        except:
            pass


@receiver(pre_save, sender=Company)
def update_currency(sender, instance, *args, **kwargs):
    if not instance._state.adding:
        _obj = Company.objects.get(id=instance.id)
        pre_save.disconnect(update_currency, sender=Company)
        if _obj.currency != instance.currency:
            instance.save()
            CurrencyThread(instance).start()

        pre_save.connect(update_currency, sender=Company)
