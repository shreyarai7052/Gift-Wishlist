from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from apps.core.utils import validate_and_resize_image
from .models import Profile

User = get_user_model()

class SignUpForm(UserCreationForm):
    primary_name = forms.CharField(max_length=100, required=False, label="Your Name",
                                   widget=forms.TextInput(attrs={'placeholder': 'e.g. Alex', 'class': 'input-field'}))
    partner_name = forms.CharField(max_length=100, required=False, label="Partner's Name (Optional)",
                                   widget=forms.TextInput(attrs={'placeholder': 'e.g. Taylor (for couple registries)', 'class': 'input-field'}))

    class Meta:
        model = User
        fields = ('email', 'primary_name', 'partner_name')
        widgets = {
            'email': forms.EmailInput(attrs={'placeholder': 'name@example.com', 'class': 'input-field'}),
        }

    def save(self, commit=True):
        user = super().save(commit=commit)
        primary_name = self.cleaned_data.get('primary_name')
        partner_name = self.cleaned_data.get('partner_name')
        if hasattr(user, 'profile'):
            user.profile.primary_name = primary_name
            user.profile.partner_name = partner_name
            user.profile.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.EmailField(label="Email", widget=forms.EmailInput(attrs={
        'placeholder': 'name@example.com', 'class': 'input-field', 'autofocus': True
    }))
    password = forms.CharField(label="Password", widget=forms.PasswordInput(attrs={
        'placeholder': '••••••••', 'class': 'input-field'
    }))


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ('primary_name', 'partner_name', 'bio', 'avatar')
        widgets = {
            'primary_name': forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'e.g. Alex'}),
            'partner_name': forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'e.g. Taylor'}),
            'bio': forms.Textarea(attrs={'class': 'input-field', 'rows': 3, 'placeholder': 'Tell guests a little about you...'}),
            'avatar': forms.FileInput(attrs={'class': 'file-input-field', 'accept': 'image/*'}),
        }

    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')
        if avatar and hasattr(avatar, 'read'):
            return validate_and_resize_image(avatar, max_dimension=400)
        return avatar
