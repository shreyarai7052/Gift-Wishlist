import os
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils.translation import gettext_lazy as _
from PIL import Image

class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError('Email address is required')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self._create_user(email, password, **extra_fields)


class User(AbstractUser):
    username = None
    email = models.EmailField(_('email address'), unique=True, db_index=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return self.email

    @property
    def display_name(self):
        if hasattr(self, 'profile') and self.profile.display_name:
            return self.profile.display_name
        return self.email.split('@')[0].capitalize()


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    primary_name = models.CharField(max_length=100, blank=True, help_text="e.g. Alex")
    partner_name = models.CharField(max_length=100, blank=True, help_text="e.g. Taylor (for couples/joint registries)")
    bio = models.TextField(max_length=500, blank=True, help_text="Short bio or welcome message for guests")
    avatar = models.ImageField(upload_to='avatars/%Y/%m/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile for {self.display_name}"

    @property
    def display_name(self):
        if self.primary_name and self.partner_name:
            return f"{self.primary_name} & {self.partner_name}"
        if self.primary_name:
            return self.primary_name
        return self.user.email.split('@')[0].capitalize()

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Resize local avatar thumbnail if stored on local filesystem (remote storages like Cloudinary resize via upload/CDN)
        if self.avatar:
            try:
                avatar_path = self.avatar.path
            except NotImplementedError:
                avatar_path = None
            if avatar_path and os.path.exists(avatar_path):
                try:
                    img = Image.open(avatar_path)
                    if img.height > 400 or img.width > 400:
                        img.thumbnail((400, 400))
                        img.save(avatar_path)
                except Exception:
                    pass
