from django.conf import settings

def site_settings(request):
    return {
        'SITE_NAME': getattr(settings, 'SITE_NAME', 'GiftWish'),
        'SITE_DOMAIN': getattr(settings, 'SITE_DOMAIN', 'http://localhost:8000'),
    }
