from django.urls import path
from .views import (
    PublicWishlistView,
    ItemPollQuantityView,
    ReserveItemModalView,
    ContributeItemModalView,
    ManageReservationView,
    InvitationCardView,
    InvitationCardPngView,
)

app_name = 'gifts'

urlpatterns = [
    path('w/<slug:slug>/', PublicWishlistView.as_view(), name='public_wishlist'),
    path('w/<slug:slug>/card/', InvitationCardView.as_view(), name='invitation_card'),
    path('w/<slug:slug>/card.png', InvitationCardPngView.as_view(), name='invitation_card_png'),
    path('item/<int:item_id>/poll-status/', ItemPollQuantityView.as_view(), name='item_poll_status'),
    path('item/<int:item_id>/reserve/', ReserveItemModalView.as_view(), name='reserve_item'),
    path('item/<int:item_id>/contribute/', ContributeItemModalView.as_view(), name='contribute_item'),
    path('reservation/<uuid:token>/', ManageReservationView.as_view(), name='manage_reservation'),
]
