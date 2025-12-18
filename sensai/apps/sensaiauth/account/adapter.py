""" allauth custom adapter  """

from allauth.account.adapter import DefaultAccountAdapter
from django.urls import reverse
from django.core.mail import EmailMessage
from sensai.apps.base.models import Company, User, UserCompany
from sensai.apps.utils.utils import generate_random_password
from rest_auth.utils import jwt_encode

TEMPLATE_PROFIX_TO_MANDRILL_TEMPLATE = {
    "account/email/email_confirmation_signup": "email-confirmation",
    "account/email/email_confirmation": "email-confirmation",
    "account/email/password_reset_key": "password-reset",
    "account/email/email_confirmation_invite_signup": "invite-email-confirmation",
    "vtex-app": "email-confirmation-vtex",
    "vtex-exists": "vtex-account-exists"
}

class CustomAccountAdapter(DefaultAccountAdapter):
    """
    Extends default account adapter for allauth
    """
    def send_mail(self, template_prefix, email, context):
        if template_prefix == "vtex-exists":
            msg = EmailMessage(to=[email])
            msg.template_id = TEMPLATE_PROFIX_TO_MANDRILL_TEMPLATE[template_prefix]
            msg.merge_global_data = {
                "username": email
            }
            return msg.send(fail_silently=False)

        user = User.objects.get(email=email)
        user_company = UserCompany.objects.get(user=user, company=user.company)
        company = Company.objects.get(id=user_company.company_id)
        if "activate_url" in context:
            user_company.activate_url = context["activate_url"]
            user_company.save()
            template_prefix = "account/email/email_confirmation_signup"
            if company.comes_from == "vtex":
                temporal_pass = generate_random_password(10)
                user.set_password(temporal_pass)
                user.save()
                user.get_session_auth_hash()
                template_prefix = "vtex-app"
        if user_company.invitee and not 'password_reset_url' in context:
            template_prefix = "account/email/email_confirmation_invite_signup"
        msg = EmailMessage(to=[email])
        msg.template_id = TEMPLATE_PROFIX_TO_MANDRILL_TEMPLATE[template_prefix]
        msg.merge_global_data = {
            "username": user.username,
            **self.get_extra_content(context)
        }
        if company.comes_from == "vtex" and template_prefix == "vtex-app":
            msg.merge_global_data.update({"password": temporal_pass})
        msg.send(fail_silently=False)

    @staticmethod
    def get_extra_content(context):
        """
        Extract string elements from context
        """
        extra_content = dict()
        for element in context:
            if isinstance(context[element], str):
                extra_content[element] = context[element]
        return extra_content

    def new_user(self, request):
        user = DefaultAccountAdapter.new_user(self, request)
        invite = request.data.get('invite', False)
        if invite:
            user.set_unusable_password()
            user.company = request.user.company
            user.nl = 0
            user.save()
            UserCompany.objects.create(
                user=user, company=request.user.company, invitee=True, role=request.data['role'])
        else:
            user.nl = 1 if request.data['newsletter'] else 0
            user.role = 'admin'
        return user

    def get_email_confirmation_url(self, request, emailconfirmation):
        """Constructs the email confirmation (activation) url.
        Note that if you have architected your system such that email
        confirmations are sent outside of the request context `request`
        can be `None` here.
        """
        user = emailconfirmation.email_address.user
        user_company = UserCompany.objects.get(user=user, company=user.company)
        url = reverse(
            "account_confirm_email",
            args=[emailconfirmation.key])
        url = '/api' + url
        ret = request.build_absolute_uri(url)
        if user_company.invitee:
            ret = f'{ret}?invitee=True'
        return ret
