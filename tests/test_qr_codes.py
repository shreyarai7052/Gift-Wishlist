import pytest
from django.urls import reverse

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
