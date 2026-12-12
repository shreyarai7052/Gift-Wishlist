from django.urls import path
from .views import (
    LandingPageView,
    PrivacyPolicyView,
    TermsView,
    SampleWishlistView,
    GoogleSiteVerificationView,
    RobotsTxtView,
    SitemapXmlView,
)

app_name = 'core'

urlpatterns = [
    path('', LandingPageView.as_view(), name='landing'),
    path('sample-wishlist/', SampleWishlistView.as_view(), name='sample_wishlist'),
    path('privacy/', PrivacyPolicyView.as_view(), name='privacy'),
    path('terms/', TermsView.as_view(), name='terms'),
    path('robots.txt', RobotsTxtView.as_view(), name='robots'),
    path('sitemap.xml', SitemapXmlView.as_view(), name='sitemap'),
    path('googlecf71a4831f6f190d.html', GoogleSiteVerificationView.as_view(), name='google_verification'),
]
