import uuid
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import View, DetailView
from django.http import HttpResponse, HttpResponseForbidden
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.urls import reverse
from apps.wishlists.models import Wishlist, Item, Category
from apps.wishlists.services import generate_invitation_card_png, build_whatsapp_share_url
from apps.gifts.models import Reservation, Contribution
from apps.gifts.forms import ReservationForm, ContributionForm, PasscodeVerifyForm
from apps.gifts.services import make_atomic_reservation, make_atomic_contribution

class PublicWishlistView(View):
    def get(self, request, slug):
        wishlist = get_object_or_404(
            Wishlist.objects.select_related('owner__profile').prefetch_related(
                'items__category', 'items__reservations', 'items__contributions'
            ),
            slug=slug
        )

        # Check passcode protection if private
        session_key = f"unlocked_wishlist_{wishlist.id}"
        if wishlist.privacy == Wishlist.Privacy.PASSCODE:
            # Owner can always view without passcode
            if not (request.user.is_authenticated and request.user == wishlist.owner):
                if not request.session.get(session_key):
                    return render(request, 'gifts/passcode_gate.html', {
                        'wishlist': wishlist,
                        'form': PasscodeVerifyForm()
                    })

        # Filtering and Sorting
        items_qs = wishlist.items.all().select_related('category').prefetch_related('reservations', 'contributions')

        # Filter by category
        category_slug = request.GET.get('category')
        if category_slug:
            items_qs = items_qs.filter(category__slug=category_slug)

        # Filter by priority
        priority = request.GET.get('priority')
        if priority in [Item.Priority.MUST_HAVE, Item.Priority.NICE_TO_HAVE]:
            items_qs = items_qs.filter(priority=priority)

        # Filter by price range (INR)
        budget = request.GET.get('budget')
        if budget == 'under_1000':
            items_qs = items_qs.filter(approximate_price__lte=1000)
        elif budget == '1000_to_2500':
            items_qs = items_qs.filter(approximate_price__gte=1000, approximate_price__lte=2500)
        elif budget == '2500_to_5000':
            items_qs = items_qs.filter(approximate_price__gte=2500, approximate_price__lte=5000)
        elif budget == 'over_5000':
            items_qs = items_qs.filter(approximate_price__gt=5000)

        # Filter by availability
        status_filter = request.GET.get('status')
        # We can evaluate list for availability
        items = list(items_qs)
        if status_filter == 'available':
            items = [item for item in items if not item.is_fully_reserved]
        elif status_filter == 'reserved':
            items = [item for item in items if item.is_fully_reserved]

        # Sorting
        sort_by = request.GET.get('sort')
        if sort_by == 'price_asc':
            items.sort(key=lambda x: x.approximate_price)
        elif sort_by == 'price_desc':
            items.sort(key=lambda x: x.approximate_price, reverse=True)
        elif sort_by == 'priority':
            items.sort(key=lambda x: (x.priority != Item.Priority.MUST_HAVE, x.sort_order))

        # Categories present in this wishlist for filter pill bar
        available_categories = Category.objects.filter(items__wishlist=wishlist).distinct()

        # HTMX partial swap for items list
        if request.headers.get('HX-Request') and not request.GET.get('full_page'):
            return render(request, 'gifts/partials/guest_item_list.html', {
                'items': items,
                'wishlist': wishlist
            })

        return render(request, 'gifts/public_wishlist.html', {
            'wishlist': wishlist,
            'items': items,
            'available_categories': available_categories,
            'selected_category': category_slug,
            'selected_priority': priority,
            'selected_budget': budget,
            'selected_status': status_filter,
            'selected_sort': sort_by,
        })

    def post(self, request, slug):
        # Handle passcode verification form
        wishlist = get_object_or_404(Wishlist, slug=slug)
        form = PasscodeVerifyForm(request.POST)
        if form.is_valid():
            entered_code = form.cleaned_data['passcode']
            if wishlist.check_passcode(entered_code):
                session_key = f"unlocked_wishlist_{wishlist.id}"
                request.session[session_key] = True
                return redirect('gifts:public_wishlist', slug=slug)
            else:
                form.add_error('passcode', 'Incorrect passcode. Please try again.')

        return render(request, 'gifts/passcode_gate.html', {
            'wishlist': wishlist,
            'form': form
        })


class ItemPollQuantityView(View):
    """
    HTMX endpoint called periodically (e.g. hx-trigger="every 5s")
    to show live remaining quantity and reservation badge in real time.
    """
    def get(self, request, item_id):
        item = get_object_or_404(Item.objects.prefetch_related('reservations', 'contributions'), id=item_id)
        return render(request, 'gifts/partials/item_status_badge.html', {'item': item})


class ReserveItemModalView(View):
    """
    Returns the modal for guests to reserve an item or handles the reservation POST.
    """
    def get(self, request, item_id):
        item = get_object_or_404(Item, id=item_id)
        form = ReservationForm(initial={'quantity_reserved': 1})
        return render(request, 'gifts/partials/reserve_modal.html', {
            'item': item,
            'form': form,
            'remaining': item.remaining_quantity
        })

    def post(self, request, item_id):
        item = get_object_or_404(Item, id=item_id)
        form = ReservationForm(request.POST)
        
        if form.is_valid():
            guest_name = form.cleaned_data['guest_name']
            guest_email = form.cleaned_data.get('guest_email', '')
            quantity = form.cleaned_data['quantity_reserved']
            message = form.cleaned_data.get('message', '')

            try:
                reservation = make_atomic_reservation(
                    item_id=item.id,
                    guest_name=guest_name,
                    quantity=quantity,
                    guest_email=guest_email,
                    message=message
                )
                # Successful reservation
                return render(request, 'gifts/partials/reservation_success.html', {
                    'item': item,
                    'reservation': reservation,
                    'wishlist': item.wishlist
                })
            except ValidationError as e:
                form.add_error(None, e.message)
        
        return render(request, 'gifts/partials/reserve_modal.html', {
            'item': item,
            'form': form,
            'remaining': item.remaining_quantity
        }, status=400)


class ContributeItemModalView(View):
    """
    Modal for group gifting / partial contributions towards big-ticket items.
    """
    def get(self, request, item_id):
        item = get_object_or_404(Item, id=item_id)
        form = ContributionForm()
        return render(request, 'gifts/partials/contribute_modal.html', {
            'item': item,
            'form': form,
            'remaining_amount': item.remaining_contribution_amount
        })

    def post(self, request, item_id):
        item = get_object_or_404(Item, id=item_id)
        form = ContributionForm(request.POST)

        if form.is_valid():
            guest_name = form.cleaned_data['guest_name']
            guest_email = form.cleaned_data.get('guest_email', '')
            amount = form.cleaned_data['amount']
            message = form.cleaned_data.get('message', '')

            try:
                contribution = make_atomic_contribution(
                    item_id=item.id,
                    guest_name=guest_name,
                    amount=amount,
                    guest_email=guest_email,
                    message=message
                )
                return render(request, 'gifts/partials/contribution_success.html', {
                    'item': item,
                    'contribution': contribution,
                    'wishlist': item.wishlist
                })
            except ValidationError as e:
                form.add_error(None, e.message)

        return render(request, 'gifts/partials/contribute_modal.html', {
            'item': item,
            'form': form,
            'remaining_amount': item.remaining_contribution_amount
        }, status=400)


class ManageReservationView(View):
    """
    Allows a guest to manage (view, mark purchased, or cancel) their reservation
    via their secret management token without needing an account.
    """
    def get(self, request, token):
        reservation = get_object_or_404(Reservation.objects.select_related('item__wishlist'), management_token=token)
        return render(request, 'gifts/manage_reservation.html', {
            'reservation': reservation,
            'item': reservation.item,
            'wishlist': reservation.item.wishlist
        })

    def post(self, request, token):
        reservation = get_object_or_404(Reservation.objects.select_related('item__wishlist'), management_token=token)
        action = request.POST.get('action')

        if action == 'mark_purchased':
            reservation.status = Reservation.Status.PURCHASED
            reservation.save()
            messages.success(request, "Thank you! Your gift reservation is now marked as Purchased.")
        elif action == 'cancel':
            reservation.status = Reservation.Status.CANCELLED
            reservation.save()
            messages.info(request, "Your reservation has been cancelled. The item is now available for others.")

        return redirect('gifts:manage_reservation', token=token)


class InvitationCardView(View):
    """Publicly shareable digital invitation card page displaying the wishlist QR code."""

    def get(self, request, slug):
        wishlist = get_object_or_404(Wishlist.objects.select_related('owner__profile'), slug=slug)
        public_url = request.build_absolute_uri(reverse('gifts:public_wishlist', kwargs={'slug': wishlist.slug}))
        card_url = request.build_absolute_uri(reverse('gifts:invitation_card', kwargs={'slug': wishlist.slug}))
        card_image_url = request.build_absolute_uri(reverse('gifts:invitation_card_png', kwargs={'slug': wishlist.slug}))
        return render(request, 'gifts/invitation_card.html', {
            'wishlist': wishlist,
            'public_url': public_url,
            'card_url': card_url,
            'card_image_url': card_image_url,
            'card_download_url': f"{reverse('gifts:invitation_card_png', kwargs={'slug': wishlist.slug})}?download=1",
            'qr_png_url': reverse('wishlists:qr_png', kwargs={'slug': wishlist.slug}),
            'whatsapp_share_url': build_whatsapp_share_url(wishlist.title, card_url),
            'is_passcode': wishlist.privacy == Wishlist.Privacy.PASSCODE,
        })


class InvitationCardPngView(View):
    """Serve the full 1080x1440 Blush-Cocoa QR invitation card as a downloadable or inline PNG."""

    def get(self, request, slug):
        wishlist = get_object_or_404(Wishlist.objects.select_related('owner'), slug=slug)
        png_data = generate_invitation_card_png(wishlist, request)
        disposition = 'attachment' if request.GET.get('download') == '1' else 'inline'
        response = HttpResponse(png_data, content_type='image/png')
        response['Content-Disposition'] = f'{disposition}; filename="{wishlist.slug}-invitation-card.png"'
        return response
