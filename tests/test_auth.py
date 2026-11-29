import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()

@pytest.mark.django_db
def test_user_registration(client):
    response = client.post(reverse('accounts:signup'), {
        'email': 'newcouple@example.com',
        'primary_name': 'Alex',
        'partner_name': 'Jordan',
        'password1': 'SafePass123!',
        'password2': 'SafePass123!',
    })
    assert response.status_code == 302
    assert User.objects.filter(email='newcouple@example.com').exists()
    user = User.objects.get(email='newcouple@example.com')
    assert user.display_name == 'Alex & Jordan'

@pytest.mark.django_db
def test_user_login_and_logout(client, test_user):
    login_resp = client.post(reverse('accounts:login'), {
        'username': 'testuser@example.com',
        'password': 'TestPassword123!'
    })
    assert login_resp.status_code == 302

    logout_resp = client.post(reverse('accounts:logout'))
    assert logout_resp.status_code == 302
