from django.urls import path
from .views import (
    LandingPageView,
    PrivacyPolicyView,
    TermsView,
    SampleWishlistView,
    SampleInvitationCardView,
    SampleInvitationCardPngView,
    SampleQrPngView,
    GoogleSiteVerificationView,
    RobotsTxtView,
    SitemapXmlView,
)

app_name = 'core'

urlpatterns = [
    path('', LandingPageView.as_view(), name='landing'),
    path('sample-wishlist/', SampleWishlistView.as_view(), name='sample_wishlist'),
    path('sample-wishlist/card/', SampleInvitationCardView.as_view(), name='sample_invitation_card'),
    path('sample-wishlist/card.png', SampleInvitationCardPngView.as_view(), name='sample_invitation_card_png'),
    path('sample-wishlist/qr.png', SampleQrPngView.as_view(), name='sample_qr_png'),
    path('privacy/', PrivacyPolicyView.as_view(), name='privacy'),
    path('terms/', TermsView.as_view(), name='terms'),
    path('robots.txt', RobotsTxtView.as_view(), name='robots'),
    path('sitemap.xml', SitemapXmlView.as_view(), name='sitemap'),
    path('googlecf71a4831f6f190d.html', GoogleSiteVerificationView.as_view(), name='google_verification'),
]
