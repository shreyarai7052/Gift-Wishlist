from django.http import HttpResponse
from django.urls import reverse
from django.views import View
from django.views.generic import TemplateView
from apps.wishlists.models import Wishlist, Item

class LandingPageView(TemplateView):
    template_name = 'core/landing.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # All wishlists are private to link holders; do not show user wishlists on public landing page
        context['sample_wishlists'] = []
        return context

class PrivacyPolicyView(TemplateView):
    template_name = 'core/privacy_policy.html'

class TermsView(TemplateView):
    template_name = 'core/terms.html'


class GoogleSiteVerificationView(View):
    def get(self, request):
        return HttpResponse(
            'google-site-verification: googlecf71a4831f6f190d.html',
            content_type='text/html'
        )


class RobotsTxtView(View):
    def get(self, request):
        sitemap_url = request.build_absolute_uri(reverse('core:sitemap'))
        lines = [
            "User-agent: *",
            "Allow: /",
            "Disallow: /account/",
            "Disallow: /wishlists/",
            "Disallow: /w/",
            "Disallow: /reservation/",
            "Disallow: /admin/",
            f"Sitemap: {sitemap_url}",
        ]
        return HttpResponse("\n".join(lines), content_type="text/plain")


class SitemapXmlView(View):
    def get(self, request):
        urls = [
            (request.build_absolute_uri(reverse('core:landing')), 'weekly', '1.0'),
            (request.build_absolute_uri(reverse('core:privacy')), 'monthly', '0.6'),
            (request.build_absolute_uri(reverse('core:terms')), 'monthly', '0.6'),
        ]
        items_xml = "\n".join(
            f"""  <url>
    <loc>{loc}</loc>
    <changefreq>{freq}</changefreq>
    <priority>{prio}</priority>
  </url>"""
            for loc, freq, prio in urls
        )
        xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{items_xml}
</urlset>"""
        return HttpResponse(xml, content_type="application/xml")
