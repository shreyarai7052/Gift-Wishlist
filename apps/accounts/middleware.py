from django.contrib.auth import login, get_user_model


class VercelSessionSyncMiddleware:
    """
    In Vercel serverless deployments using ephemeral /tmp SQLite, different
    lambda instances may have separate /tmp/db.sqlite3 files. When signed-cookie
    sessions carry `auth_email`, ensure the corresponding User exists and matches
    on the current instance.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        auth_email = request.session.get('auth_email')
        if auth_email:
            needs_sync = (
                not request.user.is_authenticated
                or getattr(request.user, 'email', None) != auth_email
            )
            if needs_sync:
                User = get_user_model()
                user, created = User.objects.get_or_create(email=auth_email)
                if created:
                    user.set_unusable_password()
                    user.save()
                    display_name = request.session.get('auth_display_name', '')
                    if display_name and hasattr(user, 'profile'):
                        user.profile.primary_name = display_name
                        user.profile.save()
                login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        return self.get_response(request)
