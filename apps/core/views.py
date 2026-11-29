from django.views.generic import TemplateView
from apps.wishlists.models import Wishlist, Item

class LandingPageView(TemplateView):
    template_name = 'core/landing.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Highlight some featured public wishlists if available
        context['sample_wishlists'] = Wishlist.objects.filter(privacy=Wishlist.Privacy.PUBLIC).select_related('owner__profile').prefetch_related('items')[:3]
        return context

class PrivacyPolicyView(TemplateView):
    template_name = 'core/privacy_policy.html'

class TermsView(TemplateView):
    template_name = 'core/terms.html'
