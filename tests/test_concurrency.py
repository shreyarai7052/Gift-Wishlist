import threading
from decimal import Decimal
import pytest
from django.db import connection
from django.core.exceptions import ValidationError
from apps.wishlists.models import Wishlist, Item
from apps.gifts.models import Reservation
from apps.gifts.services import make_atomic_reservation

@pytest.mark.django_db(transaction=True)
def test_concurrent_reservations_prevent_double_booking(test_user, sample_category):
    """
    Spawns multiple simultaneous threads attempting to reserve the exact last unit
    of a single item. Ensures row locking (select_for_update) guarantees
    exactly 1 succeeds and the rest raise ValidationError, with zero over-reservation.
    """
    wishlist = Wishlist.objects.create(
        owner=test_user,
        title='Rare Item Wishlist',
        slug='rare-item-wishlist',
        privacy=Wishlist.Privacy.PUBLIC
    )
    # Item with quantity 1
    item = Item.objects.create(
        wishlist=wishlist,
        category=sample_category,
        title='One-Of-A-Kind Antique Vase',
        quantity_wanted=1
    )

    success_count = []
    failure_count = []

    def attempt_reservation(guest_name):
        # Open separate database connection for thread
        connection.close()
        try:
            make_atomic_reservation(
                item_id=item.id,
                guest_name=guest_name,
                quantity=1
            )
            success_count.append(guest_name)
        except ValidationError:
            failure_count.append(guest_name)
        finally:
            connection.close()

    threads = [
        threading.Thread(target=attempt_reservation, args=(f"Guest-{i}",))
        for i in range(5)
    ]

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # Verify exactly 1 succeeded
    assert len(success_count) == 1
    assert len(failure_count) == 4

    # Verify item status and count
    item.refresh_from_db()
    assert item.total_reserved_quantity == 1
    assert item.remaining_quantity == 0
    assert item.is_fully_reserved is True
