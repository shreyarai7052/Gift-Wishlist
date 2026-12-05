import io
import qrcode
import qrcode.image.svg
from django.conf import settings
from django.urls import reverse

def generate_qr_code_png(wishlist, request=None):
    """
    Generate a PNG QR code for the wishlist URL.
    Returns bytes.
    """
    relative_url = reverse('gifts:public_wishlist', kwargs={'slug': wishlist.slug})
    if request:
        full_url = request.build_absolute_uri(relative_url)
    else:
        domain = getattr(settings, 'SITE_DOMAIN', 'http://localhost:8000').rstrip('/')
        full_url = f"{domain}{relative_url}"

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=2,
    )
    qr.add_data(full_url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="#4A2C1D", back_color="#ffffff") # Espresso cocoa themed QR
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def generate_qr_code_svg(wishlist, request=None):
    """
    Generate an SVG QR code for the wishlist URL.
    Returns string or bytes.
    """
    relative_url = reverse('gifts:public_wishlist', kwargs={'slug': wishlist.slug})
    if request:
        full_url = request.build_absolute_uri(relative_url)
    else:
        domain = getattr(settings, 'SITE_DOMAIN', 'http://localhost:8000').rstrip('/')
        full_url = f"{domain}{relative_url}"

    factory = qrcode.image.svg.SvgPathImage
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=2,
        image_factory=factory
    )
    qr.add_data(full_url)
    qr.make(fit=True)

    img = qr.make_image(attrib={'class': 'qr-code-svg'})
    buffer = io.BytesIO()
    img.save(buffer)
    return buffer.getvalue()
