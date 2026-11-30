import json
from django.http import JsonResponse
from django.views import View
from django.contrib.auth import login, get_user_model
from django.urls import reverse

User = get_user_model()

from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

@method_decorator(csrf_exempt, name='dispatch')
class FirebaseAuthView(View):
    """
    Receives Firebase Auth tokens/details from client-side Google/Email/Phone login,
    syncs/creates the User and Profile, and creates a Django authenticated session.
    """
    def post(self, request):
        try:
            data = json.loads(request.body.decode('utf-8'))
            email = data.get('email')
            display_name = data.get('displayName', '')

            if not email:
                return JsonResponse({'status': 'error', 'message': 'Email not provided by Firebase'}, status=400)

            # Get or create local user synced with Firebase
            user, created = User.objects.get_or_create(email=email)
            if created:
                user.set_unusable_password()
                user.save()
                if hasattr(user, 'profile') and display_name:
                    user.profile.primary_name = display_name
                    user.profile.save()

            # Log the user into Django session
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')

            return JsonResponse({
                'status': 'ok',
                'redirect_url': reverse('wishlists:dashboard')
            })
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
