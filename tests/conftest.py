from decimal import Decimal
import pytest
from django.contrib.auth import get_user_model
from apps.wishlists.models import Wishlist, Item, Category
from apps.gifts.models import Reservation, Contribution

User = get_user_model()

@pytest.fixture
def test_user(db):
    user = User.objects.create_user(
        email='testuser@example.com',
        password='TestPassword123!'
    )
    user.profile.primary_name = 'Test'
    user.profile.partner_name = 'Partner'
    user.profile.save()
    return user

@pytest.fixture
def sample_category(db):
    return Category.objects.create(name='Kitchen', slug='kitchen')

@pytest.fixture
def sample_wishlist(db, test_user):
    return Wishlist.objects.create(
        owner=test_user,
        title='Birthday Registry',
        slug='birthday-registry',
        occasion=Wishlist.Occasion.BIRTHDAY,
        privacy=Wishlist.Privacy.PUBLIC
    )

@pytest.fixture
def sample_item(db, sample_wishlist, sample_category):
    return Item.objects.create(
        wishlist=sample_wishlist,
        category=sample_category,
        title='Coffee Grinder',
        approximate_price=Decimal('99.00'),
        quantity_wanted=2
    )

@pytest.fixture
def group_item(db, sample_wishlist, sample_category):
    return Item.objects.create(
        wishlist=sample_wishlist,
        category=sample_category,
        title='Espresso Machine',
        approximate_price=Decimal('500.00'),
        quantity_wanted=1,
        allow_partial_contributions=True
    )
