from django import forms
from apps.core.utils import validate_and_resize_image
from .models import Wishlist, Item, Category

class WishlistForm(forms.ModelForm):
    passcode = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter passcode for guests (optional)',
            'class': 'input-field'
        }),
        help_text="Leave blank for a public link, or set a code if privacy is passcode-protected"
    )

    class Meta:
        model = Wishlist
        fields = ('title', 'occasion', 'event_date', 'slug', 'description', 'privacy', 'cover_image', 'hide_reserver_identity')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'e.g. Maya & Leo’s Wedding Registry'}),
            'occasion': forms.Select(attrs={'class': 'input-field'}),
            'event_date': forms.DateInput(attrs={'class': 'input-field', 'type': 'date'}),
            'slug': forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'custom-slug-name'}),
            'description': forms.Textarea(attrs={'class': 'input-field', 'rows': 3, 'placeholder': 'Welcome guests and share details about your event...'}),
            'privacy': forms.Select(attrs={'class': 'input-field', 'id': 'id_privacy_select'}),
            'cover_image': forms.FileInput(attrs={'class': 'file-input-field'}),
            'hide_reserver_identity': forms.CheckboxInput(attrs={'class': 'form-checkbox h-4 w-4 text-rose-600 rounded border-slate-300 focus:ring-rose-500'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['slug'].required = False

    def clean_slug(self):
        slug = self.cleaned_data.get('slug')
        if slug:
            qs = Wishlist.objects.filter(slug=slug)
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError("This custom link slug is already taken. Please choose another.")
        return slug

    def clean_cover_image(self):
        cover_image = self.cleaned_data.get('cover_image')
        if cover_image and hasattr(cover_image, 'read'):
            return validate_and_resize_image(cover_image, max_dimension=1200)
        return cover_image

    def save(self, commit=True):
        instance = super().save(commit=False)
        passcode = self.cleaned_data.get('passcode')
        if self.cleaned_data.get('privacy') == Wishlist.Privacy.PASSCODE and passcode:
            instance.set_passcode(passcode)
        elif self.cleaned_data.get('privacy') == Wishlist.Privacy.PUBLIC:
            instance.passcode_hash = ''
        if commit:
            instance.save()
        return instance


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = (
            'title', 'category', 'description', 'product_url',
            'approximate_price', 'quantity_wanted', 'priority',
            'image', 'image_url', 'allow_partial_contributions'
        )
        widgets = {
            'title': forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'e.g. KitchenAid Artisan Stand Mixer'}),
            'category': forms.Select(attrs={'class': 'input-field'}),
            'description': forms.Textarea(attrs={'class': 'input-field', 'rows': 2, 'placeholder': 'Color: Matte Black, 5 Qt bowl preferred'}),
            'product_url': forms.URLInput(attrs={'class': 'input-field', 'placeholder': 'https://...'}),
            'approximate_price': forms.NumberInput(attrs={'class': 'input-field', 'step': '0.01', 'placeholder': '1999.00'}),
            'quantity_wanted': forms.NumberInput(attrs={'class': 'input-field', 'min': '1', 'value': '1'}),
            'priority': forms.Select(attrs={'class': 'input-field'}),
            'image': forms.FileInput(attrs={'class': 'file-input-field', 'accept': 'image/*'}),
            'image_url': forms.URLInput(attrs={'class': 'input-field', 'placeholder': 'Or paste image URL (e.g. https://...)'}),
            'allow_partial_contributions': forms.CheckboxInput(attrs={'class': 'form-checkbox h-4 w-4 text-rose-600 rounded border-slate-300 focus:ring-rose-500'}),
        }

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image and hasattr(image, 'read'):
            return validate_and_resize_image(image, max_dimension=800)
        return image
