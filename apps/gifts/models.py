import uuid
from decimal import Decimal
from django.db import models
from apps.wishlists.models import Item

class Reservation(models.Model):
    class Status(models.TextChoices):
        RESERVED = 'reserved', 'Reserved ("I will buy this")'
        PURCHASED = 'purchased', 'Purchased'
        CANCELLED = 'cancelled', 'Cancelled'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='reservations')
    guest_name = models.CharField(max_length=120)
    guest_email = models.EmailField(blank=True, help_text="Optional: Used to send a secret cancellation/management link")
    quantity_reserved = models.PositiveIntegerField(default=1)
    message = models.TextField(blank=True, max_length=500, help_text="Personal greeting or note to the host")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RESERVED)
    
    # Secret token to manage reservation without user account
    management_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['item', 'status']),
            models.Index(fields=['management_token']),
        ]

    def __str__(self):
        return f"{self.guest_name} reserved {self.quantity_reserved}x {self.item.title}"


class Contribution(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='contributions')
    guest_name = models.CharField(max_length=120)
    guest_email = models.EmailField(blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, help_text="Contribution amount towards the gift")
    message = models.TextField(blank=True, max_length=500)
    
    # Secret token to manage contribution
    management_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['item']),
            models.Index(fields=['management_token']),
        ]

    def __str__(self):
        return f"${self.amount} from {self.guest_name} for {self.item.title}"
