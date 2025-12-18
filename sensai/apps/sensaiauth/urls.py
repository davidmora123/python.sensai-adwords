""" User authentication endpoints """
from django.urls import path, include, re_path
from django.conf.urls import url
from allauth.account.views import confirm_email as allauthemailconfirmation
from sensai.apps.sensaiauth.views import (VerifyEmailView, CustomPasswordChangeView,
                                          CustomPasswordResetView, CustomPasswordResetFromKeyView,
                                          CustomPasswordReset, LoginViewWithThrottling,
                                          RegisterViewWithThrottling, AccountInviteView,
                                          CompanySelectionResetView, CompanySelectionView)
                                          # RegisterViewVtexApp)  # Comentado - clase comentada

urlpatterns = [
    path('user/login/', LoginViewWithThrottling.as_view()),
    path('registration/', RegisterViewWithThrottling.as_view()),
    # path('registration-vtex-app/', RegisterViewVtexApp.as_view()),  # Comentado - clase comentada
    url(r'registration/account-confirm-email/(?P<key>[-:\w]+)/$', allauthemailconfirmation, name="account_confirm_email"),
    path('registration/', include('rest_auth.registration.urls')),
    re_path(r'^account-confirm-email/', VerifyEmailView.as_view(), name='account_email_verification_sent'),
    url('password_change/', CustomPasswordChangeView.as_view()),
    url('password_reset/', CustomPasswordResetView.as_view()),
    url(r'^accounts/password/reset/key/(?P<uidb36>[0-9A-Za-z]+)-(?P<key>.+)/$', CustomPasswordResetFromKeyView.as_view()),
    url('password/reset/form/', CustomPasswordReset.as_view()),
    url('invite/set-password/', AccountInviteView.as_view()),
    url(r'^accounts/', include('allauth.urls')),
    path('accounts/', include('django.contrib.auth.urls')),
    path('reset-select-shop/', CompanySelectionResetView.as_view()),
    path('select-company/', CompanySelectionView.as_view())
    #url(r'^invite/', AccountInviteView.as_view()),
]
