from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.core.urls', namespace='core')),
    path('account/', include('apps.accounts.urls', namespace='accounts')),
    path('wishlists/', include('apps.wishlists.urls', namespace='wishlists')),
    path('', include('apps.gifts.urls', namespace='gifts')), # mounts /w/<slug> directly
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
