from decimal import Decimal
import pytest
from django.urls import reverse
from apps.gifts.models import Reservation, Contribution
from apps.gifts.services import make_atomic_reservation, make_atomic_contribution

@pytest.mark.django_db
def test_guest_reservation_and_cancellation(client, sample_item):
    assert sample_item.remaining_quantity == 2

    # Guest reserves 1 unit
    res = make_atomic_reservation(
        item_id=sample_item.id,
        guest_name='Alice Guest',
        quantity=1,
        guest_email='alice@example.com',
        message='Congrats!'
    )
    assert res.status == Reservation.Status.RESERVED
    assert sample_item.remaining_quantity == 1

    # Guest cancels reservation via management token
    client.post(reverse('gifts:manage_reservation', kwargs={'token': res.management_token}), {
        'action': 'cancel'
    })
    res.refresh_from_db()
    assert res.status == Reservation.Status.CANCELLED
    assert sample_item.remaining_quantity == 2

@pytest.mark.django_db
def test_group_gifting_contribution(client, group_item):
    assert group_item.total_contributed_amount == Decimal('0.00')

    # Contributor 1
    make_atomic_contribution(
        item_id=group_item.id,
        guest_name='Bob',
        amount=Decimal('200.00'),
    )
    assert group_item.total_contributed_amount == Decimal('200.00')
    assert group_item.contribution_percentage == 40

    # Contributor 2 finishes the funding
    make_atomic_contribution(
        item_id=group_item.id,
        guest_name='Carol',
        amount=Decimal('300.00'),
    )
    assert group_item.is_fully_reserved is True
    assert group_item.contribution_percentage == 100


@pytest.mark.django_db
def test_inr_currency_rendering_and_budget_filter(rf, sample_wishlist):
    from apps.wishlists.models import Item
    from apps.gifts.views import PublicWishlistView

    Item.objects.create(
        wishlist=sample_wishlist,
        title='Tea Infuser Mug',
        approximate_price=Decimal('750.00'),
        quantity_wanted=1,
    )
    Item.objects.create(
        wishlist=sample_wishlist,
        title='Espresso Set',
        approximate_price=Decimal('6500.00'),
        quantity_wanted=1,
    )

    url = reverse('gifts:public_wishlist', kwargs={'slug': sample_wishlist.slug})
    anon = type('Anon', (), {'is_authenticated': False})()

    req = rf.get(url)
    req.user = anon
    resp = PublicWishlistView.as_view()(req, slug=sample_wishlist.slug)
    assert resp.status_code == 200
    html = resp.content.decode()
    assert '₹750.00' in html
    assert 'Under ₹1,000' in html
    assert '($)' not in html

    filtered_req = rf.get(url, {'budget': 'under_1000'})
    filtered_req.user = anon
    filtered = PublicWishlistView.as_view()(filtered_req, slug=sample_wishlist.slug)
    assert filtered.status_code == 200
    filtered_html = filtered.content.decode()
    assert 'Tea Infuser Mug' in filtered_html
    assert 'Espresso Set' not in filtered_html
