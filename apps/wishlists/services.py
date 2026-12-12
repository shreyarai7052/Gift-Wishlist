import io
import os
import textwrap
from urllib.parse import quote
import qrcode
import qrcode.image.svg
from PIL import Image, ImageDraw, ImageFont
from django.conf import settings
from django.urls import reverse


def _build_wishlist_url(wishlist, request=None):
    """Build the canonical absolute guest URL for a wishlist."""
    relative_url = reverse('gifts:public_wishlist', kwargs={'slug': wishlist.slug})
    if request:
        return request.build_absolute_uri(relative_url)
    domain = getattr(settings, 'SITE_DOMAIN', 'http://localhost:8000').rstrip('/')
    return f"{domain}{relative_url}"


def _build_qr_pil_image(target_url, box_size=10, border=2):
    """Create an espresso-cocoa QR code Pillow image for the given URL."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=box_size,
        border=border,
    )
    qr.add_data(target_url)
    qr.make(fit=True)
    return qr.make_image(fill_color="#4A2C1D", back_color="#ffffff").convert("RGB")


def generate_qr_code_png(wishlist, request=None):
    """
    Generate a PNG QR code for the wishlist URL.
    Returns bytes.
    """
    full_url = _build_wishlist_url(wishlist, request)
    img = _build_qr_pil_image(full_url)
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def generate_qr_code_svg(wishlist, request=None):
    """
    Generate an SVG QR code for the wishlist URL.
    Returns bytes.
    """
    full_url = _build_wishlist_url(wishlist, request)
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


def _load_font(size, bold=False, serif=False):
    """Load a crisp TrueType font across Windows/Linux, falling back safely to Pillow default."""
    candidates = []
    if serif and bold:
        candidates = [
            "C:/Windows/Fonts/georgiab.ttf",
            "C:/Windows/Fonts/timesbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/dejavu/DejaVuSerif-Bold.ttf",
        ]
    elif serif:
        candidates = [
            "C:/Windows/Fonts/georgia.ttf",
            "C:/Windows/Fonts/georgiai.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/dejavu/DejaVuSerif.ttf",
        ]
    elif bold:
        candidates = [
            "C:/Windows/Fonts/arialbd.ttf",
            "C:/Windows/Fonts/segoeui.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
    else:
        candidates = [
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/segoeui.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]

    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue

    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _draw_centered_wrapped(draw, text, center_x, start_y, font, fill, max_chars, max_lines, line_gap=10):
    """Draw word-wrapped centered text and return the bottom y coordinate."""
    lines = textwrap.wrap(text.strip(), width=max_chars)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip()
        if len(lines[-1]) > 3:
            lines[-1] = lines[-1][:-3].rstrip() + "..."

    y = start_y
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_w = bbox[2] - bbox[0]
        line_h = bbox[3] - bbox[1]
        draw.text((center_x - line_w / 2, y), line, font=font, fill=fill)
        y += line_h + line_gap
    return y


def render_invitation_card_png(
    title,
    host_name,
    occasion_label,
    target_url,
    event_date_text="",
    description="",
    is_passcode=False,
    badge_text="YOU ARE CORDIALLY INVITED",
):
    """Render a high-resolution 1080x1440 Coquette Blush-Cocoa invitation card PNG with embedded QR."""
    width, height = 1080, 1440
    canvas = Image.new("RGB", (width, height), "#F7ECE4")
    draw = ImageDraw.Draw(canvas)

    # Soft blush corner accents on outer canvas
    draw.ellipse((-160, -160, 420, 420), fill="#FFE5DC")
    draw.ellipse((width - 420, height - 420, width + 160, height + 160), fill="#FFE5DC")

    # Main card surface + delicate inner double frame
    draw.rounded_rectangle((56, 56, width - 56, height - 56), radius=48, fill="#FFFDFB", outline="#E7D8CE", width=4)
    draw.rounded_rectangle((82, 82, width - 82, height - 82), radius=36, outline="#F3BFB2", width=3)

    cx = width // 2

    # Top invitation pill badge
    f_badge = _load_font(22, bold=True)
    badge_bbox = draw.textbbox((0, 0), badge_text, font=f_badge)
    badge_w = (badge_bbox[2] - badge_bbox[0]) + 72
    draw.rounded_rectangle((cx - badge_w / 2, 132, cx + badge_w / 2, 184), radius=26, fill="#FFE5DC", outline="#F3BFB2", width=2)
    draw.text((cx - (badge_bbox[2] - badge_bbox[0]) / 2, 145), badge_text, font=f_badge, fill="#9E3E2E")

    # Occasion subtitle
    f_occasion = _load_font(26, bold=True)
    occ_text = f"{occasion_label.upper()}  |  GIFT WISHLIST"
    occ_bbox = draw.textbbox((0, 0), occ_text, font=f_occasion)
    draw.text((cx - (occ_bbox[2] - occ_bbox[0]) / 2, 214), occ_text, font=f_occasion, fill="#B85A4B")

    # Event Title
    f_title = _load_font(62, bold=True, serif=True)
    y = _draw_centered_wrapped(draw, title, cx, 272, f_title, "#4A2C1D", max_chars=24, max_lines=3, line_gap=14)

    # Host line
    f_host = _load_font(30, bold=False, serif=True)
    y = _draw_centered_wrapped(draw, f"Hosted by {host_name}", cx, y + 8, f_host, "#6B4A39", max_chars=36, max_lines=1)

    # Date pill if provided
    if event_date_text:
        f_date = _load_font(24, bold=True)
        date_str = f"Celebration Date: {event_date_text}"
        d_bbox = draw.textbbox((0, 0), date_str, font=f_date)
        pill_w = (d_bbox[2] - d_bbox[0]) + 56
        y += 12
        draw.rounded_rectangle((cx - pill_w / 2, y, cx + pill_w / 2, y + 48), radius=24, fill="#FDF8F4", outline="#E7D8CE", width=2)
        draw.text((cx - (d_bbox[2] - d_bbox[0]) / 2, y + 11), date_str, font=f_date, fill="#6B4A39")
        y += 66

    # Optional invite note
    if description:
        f_desc = _load_font(24, bold=False, serif=True)
        y = _draw_centered_wrapped(draw, f'"{description}"', cx, y + 12, f_desc, "#8A6A58", max_chars=52, max_lines=3, line_gap=8)

    # Divider with centered diamond accent
    div_y = max(y + 24, 620)
    draw.line((180, div_y, cx - 28, div_y), fill="#F3BFB2", width=3)
    draw.line((cx + 28, div_y, width - 180, div_y), fill="#F3BFB2", width=3)
    draw.polygon([(cx, div_y - 10), (cx + 10, div_y), (cx, div_y + 10), (cx - 10, div_y)], fill="#D48573")

    # QR Code Frame centered below divider
    qr_box_size = 410
    qr_top = div_y + 38
    frame_left = cx - qr_box_size // 2
    frame_top = qr_top
    draw.rounded_rectangle(
        (frame_left, frame_top, frame_left + qr_box_size, frame_top + qr_box_size),
        radius=32,
        fill="#FFFFFF",
        outline="#D48573",
        width=4,
    )

    qr_img = _build_qr_pil_image(target_url, box_size=12, border=2).resize((354, 354), Image.Resampling.NEAREST)
    canvas.paste(qr_img, (cx - 177, frame_top + 28))

    # Scan instruction + URL below QR code
    after_qr_y = frame_top + qr_box_size + 30
    f_scan = _load_font(28, bold=True)
    after_qr_y = _draw_centered_wrapped(
        draw,
        "Scan QR Code to Open Gift Wishlist",
        cx,
        after_qr_y,
        f_scan,
        "#4A2C1D",
        max_chars=40,
        max_lines=1,
    )

    display_url = target_url.replace("https://", "").replace("http://", "").rstrip("/")
    f_url = _load_font(22, bold=False)
    after_qr_y = _draw_centered_wrapped(draw, display_url, cx, after_qr_y + 6, f_url, "#8A6A58", max_chars=52, max_lines=2)

    if is_passcode:
        f_lock = _load_font(20, bold=True)
        lock_msg = "Passcode Required to View Gifts"
        l_bbox = draw.textbbox((0, 0), lock_msg, font=f_lock)
        lw = (l_bbox[2] - l_bbox[0]) + 44
        draw.rounded_rectangle((cx - lw / 2, after_qr_y + 8, cx + lw / 2, after_qr_y + 46), radius=19, fill="#FEF3C7", outline="#FCD34D", width=2)
        draw.text((cx - (l_bbox[2] - l_bbox[0]) / 2, after_qr_y + 16), lock_msg, font=f_lock, fill="#92400E")

    # Footer brand mark
    f_foot = _load_font(20, bold=True)
    foot_text = "WISHKRO  |  CURATED GIFT REGISTRY"
    foot_bbox = draw.textbbox((0, 0), foot_text, font=f_foot)
    draw.text((cx - (foot_bbox[2] - foot_bbox[0]) / 2, height - 134), foot_text, font=f_foot, fill="#8A6A58")

    buffer = io.BytesIO()
    canvas.save(buffer, format="PNG")
    return buffer.getvalue()


def generate_invitation_card_png(wishlist, request=None):
    """Generate a shareable PNG invitation card with an embedded QR code for a Wishlist."""
    target_url = _build_wishlist_url(wishlist, request)
    date_text = wishlist.event_date.strftime("%B %d, %Y") if wishlist.event_date else ""
    return render_invitation_card_png(
        title=wishlist.title,
        host_name=wishlist.owner.display_name,
        occasion_label=wishlist.get_occasion_display(),
        target_url=target_url,
        event_date_text=date_text,
        description=wishlist.description or "",
        is_passcode=(wishlist.privacy == wishlist.Privacy.PASSCODE),
    )


def build_whatsapp_share_url(title, card_url):
    """Build a prefilled WhatsApp share URL for an invitation card."""
    text = f"You're invited! Open my invitation card & QR wishlist for {title}: {card_url}"
    return f"https://wa.me/?text={quote(text)}"
