import pytest
from django.urls import reverse
from apps.core.views import LandingPageView, PrivacyPolicyView, TermsView


@pytest.mark.django_db
def test_seo_and_legal_endpoints(client, rf):
    for view_cls, path, marker in [
        (LandingPageView, '/', 'id="faq"'),
        (PrivacyPolicyView, '/privacy/', 'Privacy Policy'),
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
    assert 'Disallow: /w/' in robots_body
    assert 'Sitemap:' in robots_body

    sitemap_resp = client.get(reverse('core:sitemap'))
    assert sitemap_resp.status_code == 200
    assert 'application/xml' in sitemap_resp['Content-Type']
    sitemap_body = sitemap_resp.content.decode()
    assert '/privacy/' in sitemap_body
    assert '/terms/' in sitemap_body

    google_resp = client.get(reverse('core:google_verification'))
    assert google_resp.status_code == 200
    assert google_resp.content.decode().strip() == 'google-site-verification: googlecf71a4831f6f190d.html'
