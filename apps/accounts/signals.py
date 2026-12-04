from django.db.models.signals import post_save
from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver
from .models import User, Profile

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)


@receiver(user_logged_in)
def store_auth_email_in_session(sender, request, user, **kwargs):
    if request is not None:
        request.session['auth_email'] = user.email
        request.session['auth_display_name'] = user.display_name


@receiver(user_logged_out)
def clear_auth_email_from_session(sender, request, user, **kwargs):
    if request is not None:
        request.session.pop('auth_email', None)
        request.session.pop('auth_display_name', None)
