import io
import pytest
from PIL import Image
from django.urls import reverse
from apps.gifts.views import InvitationCardView
from apps.core.views import SampleInvitationCardView


@pytest.mark.django_db
def test_qr_code_endpoints(client, sample_wishlist):
    # PNG endpoint
    png_url = reverse('wishlists:qr_png', kwargs={'slug': sample_wishlist.slug})
    png_resp = client.get(png_url)
    assert png_resp.status_code == 200
    assert png_resp['Content-Type'] == 'image/png'
    assert png_resp.content.startswith(b'\x89PNG')

    # SVG endpoint
    svg_url = reverse('wishlists:qr_svg', kwargs={'slug': sample_wishlist.slug})
    svg_resp = client.get(svg_url)
    assert svg_resp.status_code == 200
    assert 'image/svg+xml' in svg_resp['Content-Type']
    assert b'<svg' in svg_resp.content


@pytest.mark.django_db
def test_shareable_invitation_card_page_and_png(client, rf, sample_wishlist):
    # Public invitation card HTML view
    card_url = reverse('gifts:invitation_card', kwargs={'slug': sample_wishlist.slug})
    req = rf.get(card_url)
    req.user = type('Anon', (), {'is_authenticated': False})()
    resp = InvitationCardView.as_view()(req, slug=sample_wishlist.slug)
    assert resp.status_code == 200
    html = resp.content.decode()
    assert sample_wishlist.title in html
    assert 'Share as Card' in html
    assert 'Download Card (PNG)' in html
    assert reverse('wishlists:qr_png', kwargs={'slug': sample_wishlist.slug}) in html
    assert 'property="og:image"' in html

    # Full PNG invitation card endpoint (inline + download)
    card_png_url = reverse('gifts:invitation_card_png', kwargs={'slug': sample_wishlist.slug})
    png_resp = client.get(card_png_url)
    assert png_resp.status_code == 200
    assert png_resp['Content-Type'] == 'image/png'
    assert 'inline;' in png_resp['Content-Disposition']
    with Image.open(io.BytesIO(png_resp.content)) as im:
        assert im.size == (1080, 1440)

    dl_resp = client.get(f"{card_png_url}?download=1")
    assert dl_resp.status_code == 200
    assert 'attachment;' in dl_resp['Content-Disposition']


@pytest.mark.django_db
def test_sample_invitation_card_and_png(client, rf):
    sample_card_req = rf.get(reverse('core:sample_invitation_card'))
    sample_card_req.user = type('Anon', (), {'is_authenticated': False})()
    sample_card_resp = SampleInvitationCardView.as_view()(sample_card_req)
    sample_card_resp.render()
    assert sample_card_resp.status_code == 200
    html = sample_card_resp.content.decode()
    assert "Alex&#x27;s Birthday Wishlist" in html or "Alex's Birthday Wishlist" in html
    assert 'Share as Card' in html

    qr_resp = client.get(reverse('core:sample_qr_png'))
    assert qr_resp.status_code == 200
    assert qr_resp['Content-Type'] == 'image/png'

    png_resp = client.get(reverse('core:sample_invitation_card_png'))
    assert png_resp.status_code == 200
    assert png_resp['Content-Type'] == 'image/png'
    with Image.open(io.BytesIO(png_resp.content)) as im:
        assert im.size == (1080, 1440)
