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


@pytest.mark.django_db
def test_firebase_google_auth_and_coop_header(client, rf):
    from django.middleware.security import SecurityMiddleware
    from django.http import HttpResponse

    mw = SecurityMiddleware(lambda req: HttpResponse("ok"))
    sec_resp = mw(rf.get('/account/login/'))
    assert sec_resp.headers.get('Cross-Origin-Opener-Policy') == 'same-origin-allow-popups'

    resp = client.post(
        reverse('accounts:firebase_auth'),
        data={'email': 'GoogleUser@Example.com', 'displayName': 'Google User'},
        content_type='application/json',
    )
    assert resp.status_code == 200
    assert resp.json()['status'] == 'ok'

    user = User.objects.get(email='googleuser@example.com')
    assert user.profile.primary_name == 'Google User'
    assert client.session.get('auth_email') == 'googleuser@example.com'
    assert str(user.pk) == str(client.session.get('_auth_user_id'))
