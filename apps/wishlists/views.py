from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy, reverse
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, JsonResponse
from django.contrib import messages
from .models import Wishlist, Item, Category
from .forms import WishlistForm, ItemForm
from .services import generate_qr_code_png, generate_qr_code_svg, build_whatsapp_share_url

class DashboardView(LoginRequiredMixin, ListView):
    model = Wishlist
    template_name = 'wishlists/dashboard.html'
    context_object_name = 'wishlists'

    def get_queryset(self):
        return Wishlist.objects.filter(owner=self.request.user).prefetch_related('items', 'items__reservations')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_wishlists = self.get_queryset()
        
        # Calculate summary metrics across all user's wishlists
        total_items = 0
        total_reserved = 0
        for w in user_wishlists:
            for item in w.items.all():
                total_items += 1
                if item.is_fully_reserved:
                    total_reserved += 1

        context['total_wishlists'] = user_wishlists.count()
        context['total_items'] = total_items
        context['total_reserved'] = total_reserved
        return context


class WishlistCreateView(LoginRequiredMixin, CreateView):
    model = Wishlist
    form_class = WishlistForm
    template_name = 'wishlists/wishlist_form.html'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        greeting = self.object.occasion_greeting
        countdown = f" {greeting['countdown']}" if greeting['countdown'] else ""
        messages.success(
            self.request,
            f"{greeting['emoji']} {greeting['headline']}{countdown} Your wishlist is ready — now add the gifts you love!"
        )
        return response

    def get_success_url(self):
        return reverse('wishlists:manage_items', kwargs={'slug': self.object.slug})


class WishlistUpdateView(LoginRequiredMixin, UpdateView):
    model = Wishlist
    form_class = WishlistForm
    template_name = 'wishlists/wishlist_form.html'
    slug_field = 'slug'

    def get_queryset(self):
        return Wishlist.objects.filter(owner=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Wishlist settings updated.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('wishlists:manage_items', kwargs={'slug': self.object.slug})


class WishlistDeleteView(LoginRequiredMixin, DeleteView):
    model = Wishlist
    slug_field = 'slug'
    success_url = reverse_lazy('wishlists:dashboard')

    def get_queryset(self):
        return Wishlist.objects.filter(owner=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.info(request, "Wishlist deleted successfully.")
        return super().delete(request, *args, **kwargs)


class WishlistItemsManageView(LoginRequiredMixin, DetailView):
    model = Wishlist
    template_name = 'wishlists/manage_items.html'
    slug_field = 'slug'
    context_object_name = 'wishlist'

    def get_queryset(self):
        return Wishlist.objects.filter(owner=self.request.user).prefetch_related(
            'items__category', 'items__reservations', 'items__contributions'
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['item_form'] = ItemForm()
        context['categories'] = Category.objects.all()
        return context


class ItemCreateView(LoginRequiredMixin, View):
    def post(self, request, slug):
        wishlist = get_object_or_404(Wishlist, slug=slug, owner=request.user)
        form = ItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.wishlist = wishlist
            # Place at end of list
            item.sort_order = wishlist.items.count() + 1
            item.save()

            if request.headers.get('HX-Request'):
                # Render HTMX partial for the new item card
                return render(request, 'wishlists/partials/owner_item_card.html', {
                    'item': item,
                    'wishlist': wishlist
                })
            messages.success(request, f"Added '{item.title}' to your wishlist.")
        else:
            if request.headers.get('HX-Request'):
                return render(request, 'wishlists/partials/item_form_modal.html', {
                    'item_form': form,
                    'wishlist': wishlist,
                    'has_errors': True
                }, status=400)
            messages.error(request, "There was an error adding this item. Please check the fields.")

        return redirect('wishlists:manage_items', slug=slug)


class ItemUpdateView(LoginRequiredMixin, View):
    def get(self, request, slug, item_id):
        wishlist = get_object_or_404(Wishlist, slug=slug, owner=request.user)
        item = get_object_or_404(Item, id=item_id, wishlist=wishlist)
        form = ItemForm(instance=item)
        if request.headers.get('HX-Request'):
            return render(request, 'wishlists/partials/item_form_modal.html', {
                'item_form': form,
                'wishlist': wishlist,
                'item': item,
                'is_edit': True
            })
        return redirect('wishlists:manage_items', slug=slug)

    def post(self, request, slug, item_id):
        wishlist = get_object_or_404(Wishlist, slug=slug, owner=request.user)
        item = get_object_or_404(Item, id=item_id, wishlist=wishlist)
        form = ItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            item = form.save()
            if request.headers.get('HX-Request'):
                return render(request, 'wishlists/partials/owner_item_card.html', {
                    'item': item,
                    'wishlist': wishlist
                })
            messages.success(request, f"Updated '{item.title}'.")
        else:
            if request.headers.get('HX-Request'):
                return render(request, 'wishlists/partials/item_form_modal.html', {
                    'item_form': form,
                    'wishlist': wishlist,
                    'item': item,
                    'is_edit': True,
                    'has_errors': True
                }, status=400)
            messages.error(request, "Please check the form inputs.")

        return redirect('wishlists:manage_items', slug=slug)


class ItemDeleteView(LoginRequiredMixin, View):
    def post(self, request, slug, item_id):
        wishlist = get_object_or_404(Wishlist, slug=slug, owner=request.user)
        item = get_object_or_404(Item, id=item_id, wishlist=wishlist)
        title = item.title
        item.delete()

        if request.headers.get('HX-Request'):
            return HttpResponse("")  # Clears item element in DOM
        messages.info(request, f"Removed '{title}'.")
        return redirect('wishlists:manage_items', slug=slug)


class ItemReorderView(LoginRequiredMixin, View):
    def post(self, request, slug):
        wishlist = get_object_or_404(Wishlist, slug=slug, owner=request.user)
        # Expecting ordered list of item IDs from sortable drag-and-drop
        item_ids = request.POST.getlist('item_order')
        for index, item_id in enumerate(item_ids):
            Item.objects.filter(id=item_id, wishlist=wishlist).update(sort_order=index)
        return JsonResponse({'status': 'ok'})


class WishlistShareView(LoginRequiredMixin, DetailView):
    model = Wishlist
    template_name = 'wishlists/share.html'
    slug_field = 'slug'
    context_object_name = 'wishlist'

    def get_queryset(self):
        return Wishlist.objects.filter(owner=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        public_url = self.request.build_absolute_uri(
            reverse('gifts:public_wishlist', kwargs={'slug': self.object.slug})
        )
        card_url = self.request.build_absolute_uri(
            reverse('gifts:invitation_card', kwargs={'slug': self.object.slug})
        )
        context['public_url'] = public_url
        context['card_url'] = card_url
        context['card_image_url'] = self.request.build_absolute_uri(
            reverse('gifts:invitation_card_png', kwargs={'slug': self.object.slug})
        )
        context['card_download_url'] = f"{reverse('gifts:invitation_card_png', kwargs={'slug': self.object.slug})}?download=1"
        context['qr_png_url'] = reverse('wishlists:qr_png', kwargs={'slug': self.object.slug})
        context['whatsapp_share_url'] = build_whatsapp_share_url(self.object.title, card_url)
        return context


class DownloadQrCodePngView(View):
    def get(self, request, slug):
        wishlist = get_object_or_404(Wishlist, slug=slug)
        png_data = generate_qr_code_png(wishlist, request)
        response = HttpResponse(png_data, content_type='image/png')
        response['Content-Disposition'] = f'attachment; filename="{wishlist.slug}-qr.png"'
        return response


class DownloadQrCodeSvgView(View):
    def get(self, request, slug):
        wishlist = get_object_or_404(Wishlist, slug=slug)
        svg_data = generate_qr_code_svg(wishlist, request)
        response = HttpResponse(svg_data, content_type='image/svg+xml')
        response['Content-Disposition'] = f'attachment; filename="{wishlist.slug}-qr.svg"'
        return response
