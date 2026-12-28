import io
from django.conf import settings
from django.http import Http404, HttpResponse
from django.urls import reverse
from django.views import View
from django.views.generic import TemplateView
from apps.wishlists.models import Wishlist, Item
from apps.wishlists.services import _build_qr_pil_image, render_invitation_card_png, build_whatsapp_share_url
from apps.accounts.forms import LoginForm, SignUpForm
from .guides_data import get_all_guides, get_guide_by_slug

class LandingPageView(TemplateView):
    template_name = 'core/landing.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # All wishlists are private to link holders; do not show user wishlists on public landing page
        context['sample_wishlists'] = []
        context['login_form'] = LoginForm(auto_id='home_login_%s')
        context['signup_form'] = SignUpForm(auto_id='home_signup_%s')
        return context


class HowItWorksView(TemplateView):
    """Display platform overview, supported occasions, features, and FAQ."""
    template_name = 'core/how_it_works.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['featured_guides'] = get_all_guides()[:3]
        return context

class PrivacyPolicyView(TemplateView):
    template_name = 'core/privacy_policy.html'

class TermsView(TemplateView):
    template_name = 'core/terms.html'

class AboutView(TemplateView):
    template_name = 'core/about.html'

class ContactView(TemplateView):
    template_name = 'core/contact.html'


class GuideListView(TemplateView):
    """Display the public WishKro Gift Ideas & Registry Guides hub."""
    template_name = 'core/guides_list.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        all_guides = get_all_guides()
        selected_category = self.request.GET.get('category', '').strip()
        categories = sorted({g['category'] for g in all_guides})
        if selected_category and selected_category in categories:
            filtered = [g for g in all_guides if g['category'] == selected_category]
        else:
            filtered = all_guides
            selected_category = ''
        context['guides'] = filtered
        context['categories'] = categories
        context['selected_category'] = selected_category
        return context


class GuideDetailView(TemplateView):
    """Display a single rich editorial gift guide article."""
    template_name = 'core/guide_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        slug = self.kwargs.get('slug', '')
        guide = get_guide_by_slug(slug)
        if not guide:
            raise Http404("Gift guide not found.")
        context['guide'] = guide
        context['related_guides'] = [g for g in get_all_guides() if g['slug'] != slug][:3]
        return context


class SampleWishlistView(TemplateView):
    """Render an interactive, login-free demonstration guest wishlist."""
    template_name = 'core/sample_wishlist.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sample_items = [
            {
                'id': 1,
                'title': 'SoundCraft Pro Wireless Headphones',
                'brand': 'SoundCraft Audio',
                'model': 'SC-WH400-BLUSH',
                'price': 12499.00,
                'priority': 'must_have',
                'priority_label': 'Must-Have ⭐',
                'category': 'Tech & Audio',
                'image': '/static/images/sample/headphones.jpg',
                'image_alt': 'Matte sand-blush wireless over-ear headphones on cream linen',
                'description': 'Lightweight over-ear wireless headphones in warm sand-blush finish with cushioned earcups and travel pouch (example gift).',
                'specs': [
                    {'label': 'Driver', 'value': '40mm Dynamic'},
                    {'label': 'Battery', 'value': 'Up to 40 hrs (USB-C)'},
                    {'label': 'Connectivity', 'value': 'Bluetooth 5.3 + 3.5mm'},
                    {'label': 'Noise Control', 'value': 'Active ANC (-38dB)'},
                ],
                'merchant': 'Example Electronics Store',
                'store_url': 'https://example.com/products/soundcraft-sc-wh400',
                'quantity_wanted': 1,
                'reserved_count': 0,
                'is_group_gift': False,
                'contributed': 0.00,
            },
            {
                'id': 2,
                'title': 'BaristaBrew Compact Espresso Machine',
                'brand': 'BaristaBrew',
                'model': 'BB-ES210',
                'price': 32000.00,
                'priority': 'must_have',
                'priority_label': 'Must-Have ⭐',
                'category': 'Kitchen & Coffee',
                'image': '/static/images/sample/espresso.jpg',
                'image_alt': 'Compact stainless steel and cream espresso coffee maker on linen countertop',
                'description': 'Slim stainless-steel espresso maker with built-in steam wand for lattes and cappuccinos — great for group gifting (example gift).',
                'specs': [
                    {'label': 'Pressure', 'value': '15-Bar Pump'},
                    {'label': 'Water Tank', 'value': '1.4L Removable'},
                    {'label': 'Dimensions', 'value': '11.8" × 6.5" × 12.2"'},
                ],
                'merchant': 'Example Home & Kitchen',
                'store_url': 'https://example.com/products/baristabrew-bb-es210',
                'quantity_wanted': 1,
                'reserved_count': 0,
                'is_group_gift': True,
                'contributed': 20800.00,
            },
            {
                'id': 3,
                'title': 'LinenWeave Ceramic Mug & Pour-Over Set',
                'brand': 'LinenWeave Studio',
                'model': 'LW-PO302',
                'price': 3999.00,
                'priority': 'nice_to_have',
                'priority_label': 'Nice-to-Have',
                'category': 'Kitchen & Coffee',
                'image': '/static/images/sample/ceramics.jpg',
                'image_alt': 'Cream speckled stoneware pour-over coffee carafe and two matching mugs',
                'description': 'Hand-finished cream stoneware pour-over dripper with two matching tasting mugs (example gift).',
                'specs': [
                    {'label': 'Material', 'value': 'Matte Glazed Stoneware'},
                    {'label': 'Capacity', 'value': '500ml Carafe + 2 Mugs'},
                    {'label': 'Care', 'value': 'Dishwasher Safe'},
                ],
                'merchant': 'Example Artisan Market',
                'store_url': 'https://example.com/products/linenweave-lw-po302',
                'quantity_wanted': 2,
                'reserved_count': 0,
                'is_group_gift': False,
                'contributed': 0.00,
            },
            {
                'id': 4,
                'title': 'VelvetTravel Weekender Tote Bag',
                'brand': 'VelvetTravel',
                'model': 'VT-BG108',
                'price': 6999.00,
                'priority': 'nice_to_have',
                'priority_label': 'Nice-to-Have',
                'category': 'Travel & Lifestyle',
                'image': '/static/images/sample/tote.jpg',
                'image_alt': 'Structured blush-taupe canvas weekender tote bag with tan leather handles',
                'description': 'Structured blush-taupe travel tote with trolley sleeve and padded laptop pocket — shown pre-reserved to illustrate duplicate prevention.',
                'specs': [
                    {'label': 'Capacity', 'value': '32L Carry-On'},
                    {'label': 'Material', 'value': 'Water-Resistant Canvas'},
                    {'label': 'Laptop Sleeve', 'value': 'Fits up to 16"'},
                ],
                'merchant': 'Example Luggage Co.',
                'store_url': 'https://example.com/products/velvettravel-vt-bg108',
                'quantity_wanted': 1,
                'reserved_count': 1,
                'is_group_gift': False,
                'contributed': 0.00,
            },
        ]
        context['sample_wishlist'] = {
            'title': "Alex's Birthday Wishlist",
            'host_name': 'Alex (Demo Host)',
            'occasion': 'Birthday',
            'event_date': 'May 18, 2027 (Sample Date)',
            'welcome_message': (
                "Welcome to this interactive sample registry! Browse the example gifts below, "
                "inspect product specifications, and test reserving or contributing — no account needed."
            ),
        }
        context['sample_items'] = sample_items
        return context


class SampleInvitationCardView(TemplateView):
    """Render an interactive, login-free demonstration QR invitation card."""
    template_name = 'core/sample_invitation_card.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        public_url = self.request.build_absolute_uri(reverse('core:sample_wishlist'))
        card_url = self.request.build_absolute_uri(reverse('core:sample_invitation_card'))
        card_image_url = self.request.build_absolute_uri(reverse('core:sample_invitation_card_png'))
        context.update({
            'card_title': "Alex's Birthday Wishlist",
            'host_name': 'Alex (Demo Host)',
            'occasion_display': 'Birthday',
            'event_date_text': 'May 18, 2027 (Sample Date)',
            'description': "Join us to celebrate Alex's birthday! Scan the QR code to explore sample gifts.",
            'public_url': public_url,
            'card_url': card_url,
            'card_image_url': card_image_url,
            'card_download_url': f"{reverse('core:sample_invitation_card_png')}?download=1",
            'qr_png_url': reverse('core:sample_qr_png'),
            'whatsapp_share_url': build_whatsapp_share_url("Alex's Birthday Wishlist", card_url),
        })
        return context


class SampleQrPngView(View):
    """Serve the QR code PNG pointing to the demo sample wishlist."""
    def get(self, request):
        target_url = request.build_absolute_uri(reverse('core:sample_wishlist'))
        img = _build_qr_pil_image(target_url)
        buf = io.BytesIO()
        img.save(buf, format='PNG')
        return HttpResponse(buf.getvalue(), content_type='image/png')


class SampleInvitationCardPngView(View):
    """Serve the full 1080x1440 demonstration QR invitation card PNG."""
    def get(self, request):
        target_url = request.build_absolute_uri(reverse('core:sample_wishlist'))
        png_data = render_invitation_card_png(
            title="Alex's Birthday Wishlist",
            host_name="Alex (Demo Host)",
            occasion_label="Birthday",
            target_url=target_url,
            event_date_text="May 18, 2027 (Sample Date)",
            description="Join us to celebrate Alex's birthday! Scan the QR code to explore sample gifts.",
            is_passcode=False,
            badge_text="SAMPLE INVITATION CARD",
        )
        disposition = 'attachment' if request.GET.get('download') == '1' else 'inline'
        response = HttpResponse(png_data, content_type='image/png')
        response['Content-Disposition'] = f'{disposition}; filename="alex-birthday-invitation-card.png"'
        return response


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
            "User-agent: Mediapartners-Google",
            "Allow: /",
            "",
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


class AdsTxtView(View):
    """Serve /ads.txt for Google AdSense publisher verification."""
    def get(self, request):
        client_id = getattr(settings, 'ADSENSE_CLIENT_ID', '').strip()
        if client_id:
            pub_id = client_id.replace('ca-', '', 1) if client_id.startswith('ca-') else client_id
            body = f"google.com, {pub_id}, DIRECT, f08c47fec0942fa0\n"
        else:
            body = "# Set ADSENSE_CLIENT_ID=ca-pub-XXXXXXXXXXXXXXXX in environment variables to publish your Google AdSense record.\n"
        return HttpResponse(body, content_type="text/plain")


class SitemapXmlView(View):
    def get(self, request):
        urls = [
            (request.build_absolute_uri(reverse('core:landing')), 'weekly', '1.0'),
            (request.build_absolute_uri(reverse('core:how_it_works')), 'monthly', '0.9'),
            (request.build_absolute_uri(reverse('core:guides_list')), 'weekly', '0.9'),
            *[
                (request.build_absolute_uri(reverse('core:guide_detail', kwargs={'slug': g['slug']})), 'monthly', '0.8')
                for g in get_all_guides()
            ],
            (request.build_absolute_uri(reverse('core:about')), 'monthly', '0.8'),
            (request.build_absolute_uri(reverse('core:contact')), 'monthly', '0.7'),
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
