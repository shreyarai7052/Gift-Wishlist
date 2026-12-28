import html as html_lib
import pytest
from django.http import Http404
from django.urls import reverse
from apps.core.guides_data import get_all_guides
from apps.core.views import (
    LandingPageView,
    HowItWorksView,
    PrivacyPolicyView,
    TermsView,
    AboutView,
    ContactView,
    GuideListView,
    GuideDetailView,
    SampleWishlistView,
)


@pytest.mark.django_db
def test_seo_and_legal_endpoints(client, rf, settings):
    for view_cls, path, marker in [
        (LandingPageView, '/', 'Step 1'),
        (HowItWorksView, '/how-it-works/', 'id="faq"'),
        (AboutView, '/about/', 'About WishKro'),
        (ContactView, '/contact/', 'support@wishkro.in'),
        (PrivacyPolicyView, '/privacy/', 'Google AdSense'),
        (TermsView, '/terms/', 'Terms &amp; Conditions'),
    ]:
        request = rf.get(path)
        request.user = type('Anon', (), {'is_authenticated': False})()
        resp = view_cls.as_view()(request)
        resp.render()
        assert resp.status_code == 200
        assert marker in resp.content.decode()

    robots_resp = client.get(reverse('core:robots'))
    assert robots_resp.status_code == 200
    robots_body = robots_resp.content.decode()
    assert 'User-agent: Mediapartners-Google' in robots_body
    assert 'Disallow: /w/' in robots_body
    assert 'Sitemap:' in robots_body

    sitemap_resp = client.get(reverse('core:sitemap'))
    assert sitemap_resp.status_code == 200
    assert 'application/xml' in sitemap_resp['Content-Type']
    sitemap_body = sitemap_resp.content.decode()
    assert '/how-it-works/' in sitemap_body
    assert '/guides/' in sitemap_body
    assert '/guides/birthday-gift-ideas-india-by-budget/' in sitemap_body
    assert '/about/' in sitemap_body
    assert '/contact/' in sitemap_body
    assert '/privacy/' in sitemap_body
    assert '/terms/' in sitemap_body

    google_resp = client.get(reverse('core:google_verification'))
    assert google_resp.status_code == 200
    assert google_resp.content.decode().strip() == 'google-site-verification: googlecf71a4831f6f190d.html'

    # ads.txt and AdSense head integration when ADSENSE_CLIENT_ID is configured
    settings.ADSENSE_CLIENT_ID = 'ca-pub-1234567890123456'
    ads_resp = client.get(reverse('core:ads_txt'))
    assert ads_resp.status_code == 200
    assert ads_resp.content.decode().strip() == 'google.com, pub-1234567890123456, DIRECT, f08c47fec0942fa0'

    ad_req = rf.get('/')
    ad_req.user = type('Anon', (), {'is_authenticated': False})()
    ad_resp = LandingPageView.as_view()(ad_req)
    ad_resp.render()
    ad_html = ad_resp.content.decode()
    assert 'meta name="google-adsense-account" content="ca-pub-1234567890123456"' in ad_html
    assert 'pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1234567890123456' in ad_html


@pytest.mark.django_db
def test_landing_has_sample_wishlist_cta_and_sample_page_renders(rf):
    landing_req = rf.get('/')
    landing_req.user = type('Anon', (), {'is_authenticated': False})()
    landing_resp = LandingPageView.as_view()(landing_req)
    landing_resp.render()
    landing_html = landing_resp.content.decode()
    assert 'Create Your Wishlist' in landing_html
    assert 'View a sample wishlist' in landing_html
    assert 'Sign Up' in landing_html
    assert 'Log In' in landing_html
    assert 'Step 1' in landing_html
    assert '/how-it-works/' in landing_html
    assert '/guides/' in landing_html
    assert '/sample-wishlist/' in landing_html
    assert 'id="faq"' not in landing_html
    assert 'WishKro' in landing_html
    assert 'GiftWish' not in landing_html
    assert '<span class="text-pink-600">Wish</span><span class="text-black">Kro</span>' in landing_html
    assert 'flex-row' in landing_html
    assert 'https://www.instagram.com/wishkro_/' in landing_html
    assert '@wishkro_' in landing_html

    sample_req = rf.get('/sample-wishlist/')
    sample_req.user = type('Anon', (), {'is_authenticated': False})()
    sample_resp = SampleWishlistView.as_view()(sample_req)
    sample_resp.render()
    assert sample_resp.status_code == 200
    sample_html = sample_resp.content.decode()
    assert "Alex&#x27;s Birthday Wishlist" in sample_html or "Alex's Birthday Wishlist" in sample_html
    assert 'SoundCraft Pro Wireless Headphones' in sample_html
    assert 'BaristaBrew Compact Espresso Machine' in sample_html
    assert 'SC-WH400-BLUSH' in sample_html
    assert 'https://example.com/products/soundcraft-sc-wh400' in sample_html
    assert 'Group Gift Progress (Demo Data)' in sample_html
    assert 'No Real Reservations' in sample_html
    assert 'Contribute Sample Amount (₹)' in sample_html
    assert '12499.0' in sample_html or '12499' in sample_html
    cleaned = sample_html.replace('${', '').replace('$nextTick', '').replace('$refs', '')
    assert '$' not in cleaned


@pytest.mark.django_db
def test_api_index_remote_db_bootstrap_runs_cleanly(monkeypatch):
    from api import index as vercel_index
    from apps.wishlists.models import Category

    monkeypatch.setenv('DATABASE_URL', 'postgres://dummy')
    vercel_index._ensure_remote_db_ready()
    assert Category.objects.exists()


@pytest.mark.django_db
def test_gift_guides_hub_and_detail_pages(rf):
    anon = type('Anon', (), {'is_authenticated': False})()
    guides = get_all_guides()
    assert len(guides) >= 12

    hub_req = rf.get(reverse('core:guides_list'))
    hub_req.user = anon
    hub_resp = GuideListView.as_view()(hub_req)
    hub_resp.render()
    assert hub_resp.status_code == 200
    hub_html = html_lib.unescape(hub_resp.content.decode())
    assert 'Gift Guides' in hub_html
    assert guides[0]['title'] in hub_html
    assert 'snap-x' in hub_html
    assert 'sm:grid-cols-2' in hub_html
    assert 'lg:grid-cols-3' in hub_html
    assert 'line-clamp-2' in hub_html
    assert 'Read Guide →' in hub_html

    for g in guides:
        url = reverse('core:guide_detail', kwargs={'slug': g['slug']})
        req = rf.get(url)
        req.user = anon
        resp = GuideDetailView.as_view()(req, slug=g['slug'])
        resp.render()
        assert resp.status_code == 200
        page_html = resp.content.decode()
        assert g['title'] in html_lib.unescape(page_html)
        assert '"@type": "Article"' in page_html

    missing_req = rf.get('/guides/non-existent-guide/')
    missing_req.user = anon
    with pytest.raises(Http404):
        GuideDetailView.as_view()(missing_req, slug='non-existent-guide')
