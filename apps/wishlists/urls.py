from django.urls import path
from .views import (
    DashboardView,
    WishlistCreateView,
    WishlistUpdateView,
    WishlistDeleteView,
    WishlistItemsManageView,
    ItemCreateView,
    ItemUpdateView,
    ItemDeleteView,
    ItemReorderView,
    WishlistShareView,
    DownloadQrCodePngView,
    DownloadQrCodeSvgView,
)

app_name = 'wishlists'

urlpatterns = [
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('new/', WishlistCreateView.as_view(), name='create'),
    path('<slug:slug>/edit/', WishlistUpdateView.as_view(), name='edit'),
    path('<slug:slug>/delete/', WishlistDeleteView.as_view(), name='delete'),
    path('<slug:slug>/items/', WishlistItemsManageView.as_view(), name='manage_items'),
    path('<slug:slug>/items/add/', ItemCreateView.as_view(), name='add_item'),
    path('<slug:slug>/items/<int:item_id>/edit/', ItemUpdateView.as_view(), name='edit_item'),
    path('<slug:slug>/items/<int:item_id>/delete/', ItemDeleteView.as_view(), name='delete_item'),
    path('<slug:slug>/items/reorder/', ItemReorderView.as_view(), name='reorder_items'),
    path('<slug:slug>/share/', WishlistShareView.as_view(), name='share'),
    path('<slug:slug>/qr/png/', DownloadQrCodePngView.as_view(), name='qr_png'),
    path('<slug:slug>/qr/svg/', DownloadQrCodeSvgView.as_view(), name='qr_svg'),
]
