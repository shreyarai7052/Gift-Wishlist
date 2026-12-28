from django.urls import path
from .views import (
    LandingPageView,
    HowItWorksView,
    PrivacyPolicyView,
    TermsView,
    AboutView,
    ContactView,
    GuideListView,
    GuideDetailView,
    SampleWishlistView,
    SampleInvitationCardView,
    SampleInvitationCardPngView,
    SampleQrPngView,
    GoogleSiteVerificationView,
    RobotsTxtView,
    AdsTxtView,
    SitemapXmlView,
)

app_name = 'core'

urlpatterns = [
    path('', LandingPageView.as_view(), name='landing'),
    path('how-it-works/', HowItWorksView.as_view(), name='how_it_works'),
    path('about/', AboutView.as_view(), name='about'),
    path('contact/', ContactView.as_view(), name='contact'),
    path('guides/', GuideListView.as_view(), name='guides_list'),
    path('guides/<slug:slug>/', GuideDetailView.as_view(), name='guide_detail'),
    path('sample-wishlist/', SampleWishlistView.as_view(), name='sample_wishlist'),
    path('sample-wishlist/card/', SampleInvitationCardView.as_view(), name='sample_invitation_card'),
    path('sample-wishlist/card.png', SampleInvitationCardPngView.as_view(), name='sample_invitation_card_png'),
    path('sample-wishlist/qr.png', SampleQrPngView.as_view(), name='sample_qr_png'),
    path('privacy/', PrivacyPolicyView.as_view(), name='privacy'),
    path('terms/', TermsView.as_view(), name='terms'),
    path('robots.txt', RobotsTxtView.as_view(), name='robots'),
    path('ads.txt', AdsTxtView.as_view(), name='ads_txt'),
    path('sitemap.xml', SitemapXmlView.as_view(), name='sitemap'),
    path('googlecf71a4831f6f190d.html', GoogleSiteVerificationView.as_view(), name='google_verification'),
]
