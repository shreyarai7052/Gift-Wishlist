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


@pytest.mark.django_db
def test_item_image_upload_validation_and_resize(client, test_user, sample_wishlist, settings, tmp_path):
    import io
    from PIL import Image
    from django.core.files.uploadedfile import SimpleUploadedFile

    settings.STORAGES = {
        'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
        'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage'},
    }
    settings.MEDIA_ROOT = str(tmp_path)

    buf = io.BytesIO()
    Image.new('RGB', (1200, 1000), (255, 218, 208)).save(buf, format='PNG')
    upload = SimpleUploadedFile('gift_ref.png', buf.getvalue(), content_type='image/png')

    client.force_login(test_user)
    resp = client.post(reverse('wishlists:add_item', kwargs={'slug': sample_wishlist.slug}), {
        'title': 'Blush Designer Tote',
        'approximate_price': '150.00',
        'quantity_wanted': 1,
        'priority': 'must_have',
        'image': upload,
    })
    assert resp.status_code in [200, 302]
    item = sample_wishlist.items.get(title='Blush Designer Tote')
    assert item.display_image is not None
    with Image.open(item.image.path) as saved_img:
        assert max(saved_img.size) <= 800


@pytest.mark.django_db
def test_occasion_greeting_birthday_and_wedding(test_user):
    import datetime
    from django.utils import timezone

    upcoming_date = timezone.localdate() + datetime.timedelta(days=5)
    bday = Wishlist.objects.create(
        owner=test_user,
        title="Shreya's 25th",
        occasion=Wishlist.Occasion.BIRTHDAY,
        event_date=upcoming_date,
    )
    bday_g = bday.occasion_greeting
    assert bday_g['emoji'] == '🎂'
    assert 'Happy Upcoming Birthday' in bday_g['headline']
    assert 'Only 5 days to go' in bday_g['countdown']

    wedding = Wishlist.objects.create(
        owner=test_user,
        title="Our Wedding",
        occasion=Wishlist.Occasion.WEDDING,
        event_date=timezone.localdate(),
    )
    wed_g = wedding.occasion_greeting
    assert wed_g['emoji'] == '💍'
    assert 'Happy Wedding Day' in wed_g['headline']
    assert wed_g['countdown'] == 'Today is the big day!'
