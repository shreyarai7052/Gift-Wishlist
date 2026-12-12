from decimal import Decimal
import time
from django.db import OperationalError, connection, models, transaction
from django.core.exceptions import ValidationError
from apps.wishlists.models import Item
from apps.gifts.models import Reservation, Contribution


def _run_atomic_on_item(item_id, fn):
    """
    Execute `fn(item)` inside an atomic transaction with `select_for_update()`.
    Retries transient SQLite table-lock errors so concurrent requests serialize cleanly.
    """
    max_attempts = 10 if connection.vendor == 'sqlite' else 1
    for attempt in range(max_attempts):
        try:
            with transaction.atomic():
                item = Item.objects.select_for_update().get(id=item_id)
                return fn(item)
        except OperationalError as exc:
            if connection.vendor == 'sqlite' and 'locked' in str(exc).lower() and attempt < max_attempts - 1:
                time.sleep(0.05 * (attempt + 1))
                continue
            raise


def make_atomic_reservation(item_id, guest_name, quantity, guest_email="", message=""):
    """
    Safely reserves units of an item using database row locking (select_for_update)
    inside an atomic transaction to prevent double-booking or over-reservation.
    """
    if quantity <= 0:
        raise ValidationError("Quantity reserved must be at least 1.")

    def _reserve(item):
        reserved_count = item.reservations.exclude(status=Reservation.Status.CANCELLED).aggregate(
            total=models.Sum('quantity_reserved')
        )['total'] or 0

        remaining = item.quantity_wanted - reserved_count

        if quantity > remaining:
            raise ValidationError(
                f"Sorry! Only {remaining} {'item is' if remaining == 1 else 'items are'} currently remaining to reserve."
            )

        return Reservation.objects.create(
            item=item,
            guest_name=guest_name.strip(),
            guest_email=guest_email.strip(),
            quantity_reserved=quantity,
            message=message.strip(),
            status=Reservation.Status.RESERVED
        )

    return _run_atomic_on_item(item_id, _reserve)


def make_atomic_contribution(item_id, guest_name, amount, guest_email="", message=""):
    """
    Safely records a partial contribution toward an item's target price.
    Uses select_for_update to guarantee contributions do not exceed target price.
    """
    amount = Decimal(str(amount))
    if amount <= Decimal('0.00'):
        raise ValidationError("Contribution amount must be greater than zero.")

    def _contribute(item):
        if not item.allow_partial_contributions:
            raise ValidationError("This item is not configured for group gifting contributions.")

        current_total = item.contributions.aggregate(
            total=models.Sum('amount')
        )['total'] or Decimal('0.00')

        remaining = item.approximate_price - current_total

        if remaining <= Decimal('0.00'):
            raise ValidationError("This item's group gift goal has already been fully funded! Thank you!")

        if amount > remaining:
            raise ValidationError(f"Contribution exceeds remaining goal. Only ₹{remaining:.2f} is remaining.")

        return Contribution.objects.create(
            item=item,
            guest_name=guest_name.strip(),
            guest_email=guest_email.strip(),
            amount=amount,
            message=message.strip()
        )

    return _run_atomic_on_item(item_id, _contribute)
