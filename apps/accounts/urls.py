from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views
from .views import (
    SignUpView,
    LoginView,
    LogoutView,
    ProfileSettingsView,
    DeleteAccountView
)
from .firebase_views import FirebaseAuthView

app_name = 'accounts'

urlpatterns = [
    path('signup/', SignUpView.as_view(), name='signup'),
    path('login/', LoginView.as_view(), name='login'),
    path('firebase-auth/', FirebaseAuthView.as_view(), name='firebase_auth'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('settings/', ProfileSettingsView.as_view(), name='settings'),
    path('delete-account/', DeleteAccountView.as_view(), name='delete_account'),

    # Password reset
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='accounts/password_reset.html',
        email_template_name='accounts/password_reset_email.html',
        subject_template_name='accounts/password_reset_subject.txt',
        success_url=reverse_lazy('accounts:password_reset_done')
    ), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='accounts/password_reset_done.html'
    ), name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='accounts/password_reset_confirm.html',
        success_url=reverse_lazy('accounts:password_reset_complete')
    ), name='password_reset_confirm'),
    path('password-reset-complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='accounts/password_reset_complete.html'
    ), name='password_reset_complete'),
]
