""" Module to send emails """
from django.core.mail import EmailMessage
from django.conf import settings
from django.template.loader import render_to_string

DEFAULT_FROM_EMAIL = settings.DEFAULT_FROM_EMAIL


class Transmailing:
    """
    Class to send transactional emails

    Templates route: /templates/transaction/email
    """

    message_templates = {
        "successful_integration": "successful_integration_message.txt",
        "integration_failure": "integration_failure_message.txt",
        "data_retrieval_ended": "data_retrieval_ended_message.txt",
        "new_user_added": "new_user_added_message.txt",
        "chaged_email_notice": "change_email_message.txt",
        "start_recording": "start_recording_message.txt",
        "stop_recording": "stop_recording_message.txt",
        "complete_recording": "complete_recording_message.txt",
        "tracker_stopped": "tracker_stopped_message.txt",
        "tracker_warning": "tracker_warning_message.txt",
        "email_confirmation_reminder": "email_confirmation_reminder_message.txt",
        "email_watchmen_alert": "email_watchmen_alert.txt",
        "facebook_error": "facebook_error_message.txt",

    }
    subject_templates = {
        "successful_integration": 'Successful Integration',
        "integration_failure": 'Oops! Something went wrong integrating',
        "data_retrieval_ended": "Data retrieval process has finished!",
        "new_user_added": "You've been added as a new user!",
        "changed_email_notice": "Your email has been changed!",
        "start_recording": "Sessions recording started!",
        "stop_recording": "Stopped sessions recording!",
        "complete_recording": "Sessions recording completed!",
        "tracker_stopped": "You ran out of sessions!",
        "tracker_warning": "You're running out of sessions!",
        "email_confirmation_reminder": "Remember to confirm your email!",
        "email_watchmen_alert": "Watchmen alert!",
        "facebook_error": 'Oops! Something went wrong integrating facebook',
    }

    prefix = '[Sensai Metrics]'

    def __init__(self, recipients, recipient_name, platform=None, new_user_added=None):
        self.recipients = recipients
        self.recipient_name = recipient_name
        self.platform = platform
        self.new_user_added = new_user_added

    def send_mail(self, placeholder, template):
        """
        Send default sensai transactional email
        """
        content = render_to_string(self.message_templates[template], placeholder)
        message = EmailMessage(to=self.recipients)
        message.subject = "{} {}".format(self.prefix, self.subject_templates[template])
        message.template_id = "default"
        message.esp_extra = {
            'template_content': {
                'header': self.subject_templates[template],
                'main_content': content,
            }
        }
        message.send(fail_silently=False)

    def send_email_template(self, template, content_dict):
        """
        Send an email based on a Mandrill template
        """
        message = EmailMessage(to=self.recipients)
        message.template_id = template
        message.merge_global_data = content_dict
        message.send(fail_silently=False)

    def send_successful_platform_integration_email(self):
        placeholder = {"user": self.recipient_name, "platform": self.platform}
        self.send_mail(placeholder, 'successful_integration')

    def send_retrieval_ended_email(self):
        placeholder = {"user": self.recipient_name}
        self.send_mail(placeholder, 'data_retrieval_ended')

    def send_email_change_email(self):
        placeholder = {"user": self.recipient_name, "platform": self.platform}
        self.send_mail(placeholder, "changed_email_notice")

    def send_new_user_added_email(self):
        placeholder = {"user": self.recipient_name,
                       "new_user": self.new_user_added}
        self.send_mail(placeholder, "new_user_added")

    def send_start_recording_email(self):
        placeholder = {"user": self.recipient_name,
                       "new_user": self.new_user_added}
        self.send_mail(placeholder, "new_user_added")

    def send_registration_reminder_email(self):
        content_dict = {
            "user": self.recipient_name,
            "registration_link": f'{settings.HOST}/registration'
        }
        self.send_email_template('registration-reminder', content_dict)

    def send_stop_recording_email(self, started_date, sessions, actor, stopped_date):
        placeholder = {"user": self.recipient_name, "new_user": self.new_user_added,
                       "started_date": started_date, "sessions": sessions,
                       "stopped_date": stopped_date}
        self.send_mail(placeholder, "new_user_added")

    def send_complete_recording_email(self, started_at, sessions):
        placeholder = {"user": self.recipient_name, "new_user": self.new_user_added,
                       "started_at": started_at, "sessions": sessions}
        self.send_mail(placeholder, "new_user_added")

    def send_tracker_stopped_email(self, stopped_date):
        placeholder = {"user": self.recipient_name, "stopped_date": stopped_date}
        self.send_mail(placeholder, "tracker_stopped")

    def send_tracker_warning_email(self):
        placeholder = {"user": self.recipient_name}
        self.send_mail(placeholder, "tracker_warning")

    def send_watchmen_alert(self, collection, origin, json_error):
        """
        Email to Watchmen alert
        """
        placeholder = {"collection": collection, "json_error": json_error, "origin": origin}
        self.send_mail(placeholder, "email_watchmen_alert")
