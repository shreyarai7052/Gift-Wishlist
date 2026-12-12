import os
import uuid
from decimal import Decimal
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.utils.text import slugify
from django.contrib.auth.hashers import make_password, check_password
from PIL import Image

class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=70, unique=True)
    icon = models.CharField(max_length=50, blank=True, default='gift', help_text="Lucide or Heroicon name")
    description = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Wishlist(models.Model):
    class Occasion(models.TextChoices):
        BIRTHDAY = 'birthday', 'Birthday'
        WEDDING = 'wedding', 'Wedding'
        BABY_SHOWER = 'baby_shower', 'Baby Shower'
        HOUSEWARMING = 'housewarming', 'Housewarming'
        ANNIVERSARY = 'anniversary', 'Anniversary'
        HOLIDAY = 'holiday', 'Holiday / Christmas'
        GRADUATION = 'graduation', 'Graduation'
        OTHER = 'other', 'Special Occasion'

    class Privacy(models.TextChoices):
        PUBLIC = 'public', 'Public Link'
        PASSCODE = 'passcode', 'Protected by Passcode'

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='wishlists')
    title = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True, db_index=True)
    occasion = models.CharField(max_length=30, choices=Occasion.choices, default=Occasion.BIRTHDAY)
    event_date = models.DateField(blank=True, null=True, help_text="Optional date of the celebration")
    description = models.TextField(blank=True, help_text="A friendly message or instructions for guests")
    cover_image = models.ImageField(upload_to='wishlist_covers/%Y/%m/', blank=True, null=True)

    privacy = models.CharField(max_length=20, choices=Privacy.choices, default=Privacy.PUBLIC)
    passcode_hash = models.CharField(max_length=128, blank=True, help_text="Hashed passcode if privacy is passcode-protected")

    hide_reserver_identity = models.BooleanField(
        default=False,
        help_text="Keep gifts a surprise! If enabled, guest names and messages are hidden from the owner."
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_occasion_display()})"

    def set_passcode(self, raw_passcode):
        if raw_passcode:
            self.passcode_hash = make_password(raw_passcode)
        else:
            self.passcode_hash = ''

    def check_passcode(self, raw_passcode):
        if not self.passcode_hash:
            return True
        return check_password(raw_passcode, self.passcode_hash)

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title) or 'registry'
            unique_slug = base_slug
            counter = 1
            while Wishlist.objects.filter(slug=unique_slug).exclude(pk=self.pk).exists():
                unique_slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = unique_slug
        super().save(*args, **kwargs)

    @property
    def occasion_greeting(self):
        """Return a warm congratulatory greeting tailored to the wishlist occasion and date."""
        name = self.owner.display_name
        greetings = {
            self.Occasion.BIRTHDAY: (
                "🎂",
                f"Happy Upcoming Birthday, {name}!",
                f"Happy Birthday, {name}!",
                "Wishing you a year full of joy, love, and all the little luxuries on your wishlist!",
            ),
            self.Occasion.WEDDING: (
                "💍",
                f"Congratulations on Your Upcoming Wedding, {name}!",
                f"Happy Wedding Day, {name}!",
                "Here's to a lifetime of love, laughter, and beautiful memories together!",
            ),
            self.Occasion.BABY_SHOWER: (
                "🍼",
                f"Congratulations on Your Little Bundle of Joy, {name}!",
                f"Celebrating Baby Today, {name}!",
                "Wishing your growing family endless cuddles, sweet dreams, and happy moments!",
            ),
            self.Occasion.HOUSEWARMING: (
                "🏡",
                f"Congratulations on Your New Home, {name}!",
                f"Welcome Home, {name}!",
                "May your new space be filled with warmth, laughter, and cozy gatherings!",
            ),
            self.Occasion.ANNIVERSARY: (
                "🥂",
                f"Happy Upcoming Anniversary, {name}!",
                f"Happy Anniversary, {name}!",
                "Celebrating your beautiful journey together — cheers to many more wonderful years!",
            ),
            self.Occasion.HOLIDAY: (
                "✨",
                f"Happy Upcoming Holidays, {name}!",
                f"Happy Holidays, {name}!",
                "Wishing you a magical season filled with warmth, sparkle, and thoughtful gifts!",
            ),
            self.Occasion.GRADUATION: (
                "🎓",
                f"Congratulations on Your Upcoming Graduation, {name}!",
                f"Happy Graduation, {name}!",
                "So proud of your hard work — wishing you bright adventures ahead!",
            ),
        }
        emoji, upcoming_title, today_title, subtext = greetings.get(
            self.occasion,
            (
                "🎀",
                f"Congratulations on Your Special Day, {name}!",
                f"Happy Celebration Day, {name}!",
                "Wishing you an unforgettable celebration surrounded by the people you love!",
            ),
        )

        countdown = ""
        title = upcoming_title
        if self.event_date:
            today = timezone.localdate()
            days_until = (self.event_date - today).days
            if days_until == 0:
                title = today_title
                countdown = "Today is the big day!"
            elif days_until == 1:
                countdown = "Only 1 day to go!"
            elif days_until > 1:
                countdown = f"Only {days_until} days to go ({self.event_date.strftime('%b %d, %Y')})!"

        return {
            "emoji": emoji,
            "headline": title,
            "subtext": subtext,
            "countdown": countdown,
        }

    @property
    def total_items_count(self):
        return self.items.count()

    @property
    def fully_reserved_items_count(self):
        count = 0
        for item in self.items.all():
            if item.is_fully_reserved:
                count += 1
        return count


class Item(models.Model):
    class Priority(models.TextChoices):
        MUST_HAVE = 'must_have', 'Must-Have ⭐'
        NICE_TO_HAVE = 'nice_to_have', 'Nice-to-Have'

    wishlist = models.ForeignKey(Wishlist, on_delete=models.CASCADE, related_name='items')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='items')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='item_images/%Y/%m/', blank=True, null=True)
    image_url = models.URLField(blank=True, help_text="Direct link to external item image if no file upload")
    product_url = models.URLField(blank=True, help_text="Where guests can purchase this online")
    approximate_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), help_text="Estimated price in INR (₹)")
    quantity_wanted = models.PositiveIntegerField(default=1)
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.NICE_TO_HAVE)
    sort_order = models.PositiveIntegerField(default=0)

    allow_partial_contributions = models.BooleanField(
        default=False,
        help_text="Allow multiple guests to contribute funds towards high-value items"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['sort_order', '-priority', 'created_at']

    def __str__(self):
        return f"{self.title} (Wanted: {self.quantity_wanted})"

    @property
    def display_image(self):
        if self.image:
            return self.image.url
        if self.image_url:
            return self.image_url
        return None

    @property
    def total_reserved_quantity(self):
        # Excludes cancelled reservations
        from apps.gifts.models import Reservation
        agg = self.reservations.exclude(status=Reservation.Status.CANCELLED).aggregate(total=models.Sum('quantity_reserved'))
        return agg['total'] or 0

    @property
    def remaining_quantity(self):
        remaining = self.quantity_wanted - self.total_reserved_quantity
        return max(0, remaining)

    @property
    def is_fully_reserved(self):
        if self.allow_partial_contributions and self.approximate_price > 0:
            return self.total_contributed_amount >= self.approximate_price
        return self.remaining_quantity <= 0

    @property
    def total_contributed_amount(self):
        from apps.gifts.models import Contribution
        agg = self.contributions.aggregate(total=models.Sum('amount'))
        return agg['total'] or Decimal('0.00')

    @property
    def contribution_percentage(self):
        if self.approximate_price <= 0:
            return 0
        pct = (self.total_contributed_amount / self.approximate_price) * 100
        return min(100, int(round(pct)))

    @property
    def remaining_contribution_amount(self):
        if self.approximate_price <= 0:
            return Decimal('0.00')
        remaining = self.approximate_price - self.total_contributed_amount
        return max(Decimal('0.00'), remaining)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.image:
            try:
                image_path = self.image.path
            except NotImplementedError:
                image_path = None
            if image_path and os.path.exists(image_path):
                try:
                    img = Image.open(image_path)
                    if img.height > 800 or img.width > 800:
                        img.thumbnail((800, 800))
                        img.save(image_path)
                except Exception:
                    pass
