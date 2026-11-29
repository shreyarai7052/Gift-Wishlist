from django.views.generic import TemplateView
from apps.wishlists.models import Wishlist, Item

class LandingPageView(TemplateView):
    template_name = 'core/landing.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # All wishlists are private to link holders; do not show user wishlists on public landing page
        context['sample_wishlists'] = []
        return context

class PrivacyPolicyView(TemplateView):
    template_name = 'core/privacy_policy.html'

class TermsView(TemplateView):
    template_name = 'core/terms.html'
