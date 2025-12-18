""" Auth related Views """
import json
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status, renderers
from rest_framework.throttling import AnonRateThrottle
from rest_auth.registration.views import RegisterView
from rest_auth.views import LoginView
from rest_auth.utils import jwt_encode
from allauth.account.views import PasswordResetFromKeyView
from allauth.account.forms import ResetPasswordForm, UserTokenForm
from allauth.account.utils import url_str_to_user_pk
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth import authenticate
from sensai.apps.base.models import User, Company, UserCompany
from sensai.apps.base.company_user_permissions import CompanyAdminPermission
from rest_auth.registration.serializers import RegisterSerializer
from sensai.apps.utils.utils import generate_random_password
from rest_auth.app_settings import create_token
from allauth.account.utils import complete_signup
from allauth.account import app_settings as allauth_settings
from django.conf import settings

from allauth.account.views import ConfirmEmailView
from allauth.account.models import EmailConfirmationHMAC
from sensai.apps.sensaiauth.account.adapter import CustomAccountAdapter
import logging
LOGGER = logging.getLogger("sensai")

class VerifyEmailView(APIView):
    """
        Response to email verification
    """
    permission_classes = (permissions.AllowAny,)
    renderer_classes = (renderers.JSONRenderer, )

    def get(self, request):
        user = request.user
        email = user.emailaddress_set.first()
        if email:
            email.verified = True
            email.save()
        # user_company.email_confirmed = 1  # Comentado - UserCompany puede no existir
        # user_company.save()  # Comentado - UserCompany puede no existir
        return Response({'status': 'ok'})

class CustomConfirmEmailView(ConfirmEmailView):
    pass


class LoginViewWithThrottling(LoginView):
    """
        Adds throttling functionality to login view to prevent
        brute force attacks
    """
    throttle_classes = (AnonRateThrottle,)


class RegisterViewWithThrottling(RegisterView):
    """
        Adds throttling functionality to register view to prevent
        brute force attacks
    """
    throttle_classes = (AnonRateThrottle,)


class CustomPasswordChangeView(APIView):

    renderer_classes = (renderers.JSONRenderer, )

    def post(self, request):
        data = json.loads(request.body)
        user = authenticate(username=request.user,
                            password=data['password'])

        if user is not None and data['password1'] == data['password2']:
            user.set_password(data['password1'])
            user.save()
            update_session_auth_hash(request, request.user)
            return Response({"status": "success"})
        else:
            return Response({"status": "failure"}, status=status.HTTP_401_UNAUTHORIZED)

invalid_token_content = {'message': 'Invalid password reset token'}

class CustomPasswordResetView(APIView):

    permission_classes = (permissions.AllowAny,)
    renderer_classes = (renderers.JSONRenderer, )
    throttle_classes = (AnonRateThrottle,)

    def post(self, request):
        data = json.loads(request.body)
        reset_password_form = ResetPasswordForm(data={'email': data['email']})
        if reset_password_form.is_valid():
            reset_password_form.save(request=request)

        return Response({"status": "success"})


class CustomPasswordResetFromKeyView(PasswordResetFromKeyView):

    permission_classes = (permissions.AllowAny,)
    renderer_classes = (renderers.JSONRenderer, )
    throttle_classes = (AnonRateThrottle,)

    INTERNAL_RESET_URL_KEY = "set-password"
    INTERNAL_RESET_SESSION_KEY = "_password_reset_key"

    def dispatch(self, request, uidb36, key, **kwargs):
        self.request = request
        self.key = key
        token_form = UserTokenForm(data={'uidb36': uidb36, 'key': self.key})
        if token_form.is_valid():
            return self.drt_response({'uidb36': uidb36, 'key': self.key})
        return self.drt_response(invalid_token_content, status=status.HTTP_400_BAD_REQUEST)

    @staticmethod
    def drt_response(response_data, **kwargs):
        """
        Returns a django-rest-framework like response.

        Fix issues with parent class renderers.
        """
        response = Response(response_data, **kwargs)
        response.accepted_renderer = renderers.JSONRenderer()
        response.accepted_media_type = "application/json"
        response.renderer_context = {}
        return response


class CustomPasswordReset(APIView):

    permission_classes = (permissions.AllowAny,)
    throttle_classes = (AnonRateThrottle,)

    def post(self, request):
        data = json.loads(request.body)

        token_form = UserTokenForm(data={'uidb36': data['uidb36'], 'key': data['key']})
        if token_form.is_valid():
            user_id = url_str_to_user_pk(data['uidb36'])
            user = User.objects.get(pk=user_id)
            if user is not None and data['password1'] == data['password2']:
                user.set_password(data['password1'])
                user.save()
                update_session_auth_hash(request, request.user)
                return Response({"status": "success"})
        return Response(invalid_token_content, status=status.HTTP_400_BAD_REQUEST)

class AccountInviteView(APIView):
    
    permission_classes = (permissions.AllowAny, )

    def post(self, request):

        data = json.loads(request.body)
        token_response = data['tokenResponse']
        pwd1 = data["password1"]
        pwd2 = data["password2"]

        try:
            user_id = EmailConfirmationHMAC.from_key(token_response).email_address.user_id
            user = User.objects.get(pk=user_id)
        except Exception:
            return Response("User not found", status=status.HTTP_400_BAD_REQUEST)

        if pwd1 == pwd2:
            user.set_password(pwd1)
            user.save()
        else:
            return Response("Passwords don't match", status=status.HTTP_400_BAD_REQUEST)

        return Response("Success", status=status.HTTP_202_ACCEPTED)

class CompanySelectionResetView(APIView):

    permission_classes = (permissions.IsAuthenticated, )

    def post(self, request):
        user = request.user
        user.company = None
        user.save()
        return Response("User company selection reset")

class CompanySelectionView(APIView):

    permission_classes = (permissions.IsAuthenticated, )

    def post(self, request):
        """
        Change company for one user.

        It validates that user really owns that company.
        """
        user = request.user
        data = json.loads(request.body)
        company_id = data.get('company_id', None)
        try:
            company = user.companies.get(id=company_id)
        except Company.DoesNotExist:
            return Response(status=status.HTTP_401_UNAUTHORIZED)
        user.company = company
        user.save()
        token = jwt_encode(user)
        return Response({"token": token})
