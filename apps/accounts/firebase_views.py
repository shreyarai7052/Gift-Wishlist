import json
from django.http import JsonResponse
from django.views import View
from django.contrib.auth import login, get_user_model
from django.urls import reverse

User = get_user_model()

from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from .models import Profile

@method_decorator(csrf_exempt, name='dispatch')
class FirebaseAuthView(View):
    """
    Receives Firebase Auth tokens/details from client-side Google/Email/Phone login,
    syncs/creates the User and Profile, and creates a Django authenticated session.
    """
    def post(self, request):
        try:
            data = json.loads(request.body.decode('utf-8'))
            email = (data.get('email') or '').strip().lower()
            display_name = (data.get('displayName') or '').strip()

            if not email:
                return JsonResponse({'status': 'error', 'message': 'Email not provided by Firebase'}, status=400)

            # Get or create local user synced with Firebase
            user, created = User.objects.get_or_create(email=email)
            if created:
                user.set_unusable_password()
                user.save()
            profile, _ = Profile.objects.get_or_create(user=user)
            if display_name and not profile.primary_name:
                profile.primary_name = display_name
                profile.save()
            user.profile = profile

            # Log the user into Django session
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')

            return JsonResponse({
                'status': 'ok',
                'redirect_url': reverse('wishlists:dashboard')
            })
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
