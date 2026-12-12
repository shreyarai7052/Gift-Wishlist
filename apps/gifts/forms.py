from django import forms
from .models import Reservation, Contribution

class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ('guest_name', 'guest_email', 'quantity_reserved', 'message')
        widgets = {
            'guest_name': forms.TextInput(attrs={
                'class': 'input-field', 'placeholder': 'e.g. Sam Johnson', 'required': 'required'
            }),
            'guest_email': forms.EmailInput(attrs={
                'class': 'input-field', 'placeholder': 'sam@example.com (optional, for cancellation link)'
            }),
            'quantity_reserved': forms.NumberInput(attrs={
                'class': 'input-field', 'min': '1', 'value': '1'
            }),
            'message': forms.Textarea(attrs={
                'class': 'input-field', 'rows': 3, 'placeholder': 'Leave a warm note for the host...'
            }),
        }


class ContributionForm(forms.ModelForm):
    class Meta:
        model = Contribution
        fields = ('guest_name', 'guest_email', 'amount', 'message')
        widgets = {
            'guest_name': forms.TextInput(attrs={
                'class': 'input-field', 'placeholder': 'e.g. Elena Parker', 'required': 'required'
            }),
            'guest_email': forms.EmailInput(attrs={
                'class': 'input-field', 'placeholder': 'elena@example.com (optional)'
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'input-field', 'min': '1.00', 'step': '0.01', 'placeholder': '500.00'
            }),
            'message': forms.Textarea(attrs={
                'class': 'input-field', 'rows': 3, 'placeholder': 'Leave a cheer or congratulations...'
            }),
        }


class PasscodeVerifyForm(forms.Form):
    passcode = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'input-field',
            'placeholder': 'Enter secret passcode to view',
            'autofocus': True
        })
    )
