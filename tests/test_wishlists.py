import pytest
from decimal import Decimal
from django.urls import reverse
from apps.wishlists.models import Wishlist, Item

@pytest.mark.django_db
def test_create_wishlist_and_unique_slug(client, test_user):
    client.force_login(test_user)
    
    # 1. First wishlist
    client.post(reverse('wishlists:create'), {
        'title': 'Baby Shower Celebration',
        'occasion': 'baby_shower',
        'privacy': 'public',
    })
    w1 = Wishlist.objects.get(title='Baby Shower Celebration')
    assert w1.slug == 'baby-shower-celebration'

    # 2. Second wishlist with duplicate title gets numbered suffix
    client.post(reverse('wishlists:create'), {
        'title': 'Baby Shower Celebration',
        'occasion': 'baby_shower',
        'privacy': 'public',
    })
    w2 = Wishlist.objects.filter(title='Baby Shower Celebration').latest('created_at')
    assert w2.slug == 'baby-shower-celebration-1'

@pytest.mark.django_db
def test_add_and_delete_item(client, test_user, sample_wishlist):
    client.force_login(test_user)
    
    # Add item
    resp = client.post(reverse('wishlists:add_item', kwargs={'slug': sample_wishlist.slug}), {
        'title': 'Toaster 4-Slice',
        'approximate_price': '49.99',
        'quantity_wanted': 1,
        'priority': 'nice_to_have'
    })
    assert resp.status_code in [200, 302]
    assert sample_wishlist.items.filter(title='Toaster 4-Slice').exists()

    item = sample_wishlist.items.get(title='Toaster 4-Slice')

    # Delete item
    del_resp = client.post(reverse('wishlists:delete_item', kwargs={'slug': sample_wishlist.slug, 'item_id': item.id}))
    assert del_resp.status_code in [200, 302]
    assert not sample_wishlist.items.filter(id=item.id).exists()
