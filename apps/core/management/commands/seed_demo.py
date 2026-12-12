from decimal import Decimal
import datetime
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.wishlists.models import Wishlist, Item, Category
from apps.gifts.models import Reservation, Contribution

User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds database with realistic demo categories, users, registries, items, and reservations'

    def handle(self, *args, **options):
        self.stdout.write("Seeding Wishlist demo data...")

        # 1. Categories
        categories_data = [
            ("Kitchen & Dining", "kitchen", "Essential cookware, gadgets, and tableware"),
            ("Home & Decor", "home-decor", "Comfortable bedding, lighting, and art"),
            ("Experiences & Travel", "experiences", "Honeymoon dining, museum passes, and weekend getaways"),
            ("Tech & Electronics", "tech", "Smart home, sound, and entertainment gadgets"),
            ("Baby & Kids", "baby-kids", "Strollers, toys, nursery, and care essentials"),
        ]
        cat_objs = {}
        for name, slug, desc in categories_data:
            cat, _ = Category.objects.get_or_create(slug=slug, defaults={'name': name, 'description': desc})
            cat_objs[slug] = cat

        # 2. Demo User / Couple
        user, created = User.objects.get_or_create(
            email='maya.leo@example.com',
            defaults={'is_active': True}
        )
        if created:
            user.set_password('Password123!')
            user.save()
            user.profile.primary_name = "Maya"
            user.profile.partner_name = "Leo"
            user.profile.bio = "We are so excited to celebrate our wedding with our favorite people! Thank you for thinking of us."
            user.profile.save()

        # 3. Demo Wedding Registry
        wedding_wishlist, _ = Wishlist.objects.get_or_create(
            slug='maya-and-leo-wedding',
            defaults={
                'owner': user,
                'title': 'Maya & Leo’s Wedding Registry',
                'occasion': Wishlist.Occasion.WEDDING,
                'event_date': datetime.date.today() + datetime.timedelta(days=60),
                'description': 'We cannot wait to celebrate our union in July! Your presence is the greatest gift, but if you wish to contribute to our home, here are items we cherish.',
                'privacy': Wishlist.Privacy.PUBLIC,
                'hide_reserver_identity': False
            }
        )

        # 4. Items for Wedding Registry
        items_data = [
            {
                'title': 'Le Creuset Dutch Oven 5.5 Qt (Cerise Red)',
                'category': cat_objs['kitchen'],
                'approximate_price': Decimal('34999.00'),
                'quantity_wanted': 1,
                'priority': Item.Priority.MUST_HAVE,
                'product_url': 'https://www.lecreuset.com',
                'description': 'Cast iron enamel dutch oven for slow cooking and sourdough baking.',
                'allow_partial_contributions': True,
            },
            {
                'title': 'KitchenAid 5-Quart Stand Mixer',
                'category': cat_objs['kitchen'],
                'approximate_price': Decimal('31999.00'),
                'quantity_wanted': 1,
                'priority': Item.Priority.MUST_HAVE,
                'product_url': 'https://www.kitchenaid.com',
                'description': 'Color: Matte Charcoal or Pistachio.',
                'allow_partial_contributions': True,
            },
            {
                'title': 'Brooklinen Luxe Sateen Sheet Set (King)',
                'category': cat_objs['home-decor'],
                'approximate_price': Decimal('14999.00'),
                'quantity_wanted': 2,
                'priority': Item.Priority.NICE_TO_HAVE,
                'product_url': 'https://www.brooklinen.com',
                'description': 'Warm white or cream, 480 thread count.',
                'allow_partial_contributions': False,
            },
            {
                'title': 'Sonos Era 100 Smart Speaker',
                'category': cat_objs['tech'],
                'approximate_price': Decimal('21999.00'),
                'quantity_wanted': 2,
                'priority': Item.Priority.NICE_TO_HAVE,
                'product_url': 'https://www.sonos.com',
                'description': 'Black color for living room sound system.',
                'allow_partial_contributions': False,
            },
            {
                'title': 'Romantic Sunset Dinner in Amalfi',
                'category': cat_objs['experiences'],
                'approximate_price': Decimal('16500.00'),
                'quantity_wanted': 1,
                'priority': Item.Priority.MUST_HAVE,
                'description': 'Honeymoon dinner on the cliffside overlooking the Mediterranean sea.',
                'allow_partial_contributions': True,
            },
        ]

        for item_info in items_data:
            item, item_created = Item.objects.get_or_create(
                wishlist=wedding_wishlist,
                title=item_info['title'],
                defaults=item_info
            )

        # 5. Seed some sample reservations & contributions
        dutch_oven = Item.objects.get(wishlist=wedding_wishlist, title__contains='Le Creuset')
        if not dutch_oven.contributions.exists():
            Contribution.objects.create(
                item=dutch_oven,
                guest_name='Aunt Sarah',
                guest_email='sarah@example.com',
                amount=Decimal('12500.00'),
                message='Wishing you both countless cozy Sunday dinners together!'
            )
            Contribution.objects.create(
                item=dutch_oven,
                guest_name='Dave & Chloe',
                amount=Decimal('8500.00'),
                message='So happy for you two!'
            )

        sheets = Item.objects.get(wishlist=wedding_wishlist, title__contains='Brooklinen')
        if not sheets.reservations.exists():
            Reservation.objects.create(
                item=sheets,
                guest_name='Cousin Marcus',
                guest_email='marcus@example.com',
                quantity_reserved=1,
                message='Cannot wait for the party! See you on the dance floor.',
                status=Reservation.Status.RESERVED
            )

        self.stdout.write(self.style.SUCCESS(f"Successfully seeded database with demo registry: /w/{wedding_wishlist.slug}"))
        self.stdout.write(self.style.SUCCESS("Demo Owner: maya.leo@example.com / Password123!"))
