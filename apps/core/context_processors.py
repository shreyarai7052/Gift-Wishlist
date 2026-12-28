from django.conf import settings

def site_settings(request):
    return {
        'SITE_NAME': getattr(settings, 'SITE_NAME', 'WishKro'),
        'SITE_DOMAIN': getattr(settings, 'SITE_DOMAIN', 'http://localhost:8000'),
        'ADSENSE_CLIENT_ID': getattr(settings, 'ADSENSE_CLIENT_ID', ''),
        'INSTAGRAM_HANDLE': 'wishkro_',
        'INSTAGRAM_URL': 'https://www.instagram.com/wishkro_/',
    }
