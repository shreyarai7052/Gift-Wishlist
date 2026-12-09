from django.urls import path
from .views import (
    LandingPageView,
    PrivacyPolicyView,
    TermsView,
    GoogleSiteVerificationView,
)

app_name = 'core'

urlpatterns = [
    path('', LandingPageView.as_view(), name='landing'),
    path('privacy/', PrivacyPolicyView.as_view(), name='privacy'),
    path('terms/', TermsView.as_view(), name='terms'),
    path('googlecf71a4831f6f190d.html', GoogleSiteVerificationView.as_view(), name='google_verification'),
]
