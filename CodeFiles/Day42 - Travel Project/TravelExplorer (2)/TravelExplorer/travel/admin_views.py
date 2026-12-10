from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .decorators import admin_required, paginate_queryset, validate_uploaded_image
from .models import (
    AdminProfile,
    AppliedOffer,
    Booking,
    ContactMessage,
    CustomerProfile,
    CustomerQuery,
    Destination,
    Offer,
    TravelPackage,
)


def _get_admin_context(request, active_section, active_page):
    """Shared sidebar counts and admin profile context for all admin pages."""
    admin_profile = None
    if request.user.is_authenticated:
        admin_profile, _ = AdminProfile.objects.get_or_create(
            user=request.user,
            defaults={'full_name': request.user.get_full_name() or request.user.username},
        )
    return {
        'admin_profile': admin_profile,
        'active_section': active_section,
        'active_page': active_page,
        'sidebar_counts': {
            'pending_bookings': Booking.objects.filter(booking_status='Pending').count(),
            'pending_queries': CustomerQuery.objects.filter(status__in=['New', 'In Progress']).count(),
            'unread_contacts': ContactMessage.objects.filter(is_read=False).count(),
        },
    }


def admin_login(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')

    username_or_email = ''
    next_url = request.POST.get('next') or request.GET.get('next') or ''

    if request.method == 'POST':
        username_or_email = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        remember_me = request.POST.get('remember_me') == 'on'

        if not username_or_email or not password:
            messages.error(request, 'Please enter your admin username/email and password.')
        else:
            candidate = User.objects.filter(
                Q(username__iexact=username_or_email) | Q(email__iexact=username_or_email)
            ).first()
            user = None
            if candidate:
                user = authenticate(request, username=candidate.username, password=password)

            if user is None:
                messages.error(request, 'Invalid administrator credentials.')
            elif not user.is_staff or not user.is_active:
                messages.error(request, 'This account does not have administrator access.')
            else:
                login(request, user)
                request.session.set_expiry(1209600 if remember_me else 0)
                messages.success(request, 'Signed in to Travel Explorer Admin Panel.')
                if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                    return redirect(next_url)
                return redirect('admin_dashboard')

    return render(request, 'travel/admin/admin_login.html', {
        'username_or_email': username_or_email,
        'next_url': next_url,
    })


def admin_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out of the Admin Panel.')
    return redirect('admin_login')


@admin_required
def admin_dashboard(request):
    today = timezone.localdate()
    ctx = _get_admin_context(request, 'dashboard', 'overview')

    metrics = {
        'total_customers': CustomerProfile.objects.count(),
        'total_bookings': Booking.objects.count(),
        'pending_bookings': Booking.objects.filter(booking_status='Pending').count(),
        'confirmed_bookings': Booking.objects.filter(booking_status='Confirmed').count(),
        'cancelled_bookings': Booking.objects.filter(booking_status='Cancelled').count(),
        'total_queries': CustomerQuery.objects.count(),
        'pending_queries': CustomerQuery.objects.filter(status__in=['New', 'In Progress']).count(),
        'total_contacts': ContactMessage.objects.count(),
        'active_offers': Offer.objects.filter(
            is_active=True, start_date__lte=today, expiry_date__gte=today
        ).count(),
        'applied_offers': AppliedOffer.objects.filter(status='Applied').count(),
    }

    recent_bookings = Booking.objects.select_related('customer', 'package').all()[:6]
    recent_queries = CustomerQuery.objects.select_related('customer', 'package').all()[:5]
    recent_contacts = ContactMessage.objects.all()[:5]

    ctx.update({
        'metrics': metrics,
        'recent_bookings': recent_bookings,
        'recent_queries': recent_queries,
        'recent_contacts': recent_contacts,
    })
    return render(request, 'travel/admin/dashboard.html', ctx)


@admin_required
def admin_analytics(request):
    ctx = _get_admin_context(request, 'dashboard', 'analytics')

    revenue_data = Booking.objects.exclude(booking_status='Cancelled').aggregate(
        total_revenue=Sum('final_amount'),
        total_discount=Sum('discount_amount'),
        gross_amount=Sum('original_amount'),
    )
    paid_revenue = Booking.objects.filter(payment_status='Paid').aggregate(
        paid_total=Sum('final_amount')
    )['paid_total'] or Decimal('0.00')

    status_breakdown = []
    total_bookings = Booking.objects.count() or 1
    for code, label in Booking.STATUS_CHOICES:
        count = Booking.objects.filter(booking_status=code).count()
        pct = round((count / total_bookings) * 100)
        status_breakdown.append({'label': label, 'count': count, 'percent': pct})

    top_packages = (
        TravelPackage.objects.annotate(
            booking_count=Count('bookings'),
            revenue=Sum('bookings__final_amount'),
        )
        .order_by('-booking_count', '-revenue')[:6]
    )

    domestic_count = Booking.objects.filter(package__package_type='domestic').count()
    international_count = Booking.objects.filter(package__package_type='international').count()
    top_offers = (
        Offer.objects.annotate(
            uses=Count('applications'),
            total_saved=Sum('applications__discount_amount'),
        )
        .order_by('-uses')[:5]
    )

    ctx.update({
        'total_revenue': revenue_data['total_revenue'] or Decimal('0.00'),
        'total_discount': revenue_data['total_discount'] or Decimal('0.00'),
        'gross_amount': revenue_data['gross_amount'] or Decimal('0.00'),
        'paid_revenue': paid_revenue,
        'status_breakdown': status_breakdown,
        'top_packages': top_packages,
        'domestic_count': domestic_count,
        'international_count': international_count,
        'top_offers': top_offers,
        'total_packages': TravelPackage.objects.count(),
        'total_destinations': Destination.objects.count(),
    })
    return render(request, 'travel/admin/analytics.html', ctx)


# ============================================================
# CUSTOMER MANAGEMENT
# ============================================================

@admin_required
def admin_customers(request):
    ctx = _get_admin_context(request, 'customers', 'customers')
    search = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', 'all').strip()

    qs = CustomerProfile.objects.annotate(
        booking_count=Count('bookings', distinct=True),
        query_count=Count('queries', distinct=True),
    ).order_by('-created_at')

    if search:
        qs = qs.filter(
            Q(full_name__icontains=search)
            | Q(email__icontains=search)
            | Q(mobile__icontains=search)
        )
    if status_filter == 'active':
        qs = qs.filter(is_active=True)
    elif status_filter == 'inactive':
        qs = qs.filter(is_active=False)

    page_obj, base_qs = paginate_queryset(request, qs, per_page=10)
    ctx.update({
        'page_obj': page_obj,
        'base_qs': base_qs,
        'search_query': search,
        'status_filter': status_filter,
        'total_count': qs.count(),
    })
    return render(request, 'travel/admin/customers.html', ctx)


@admin_required
def admin_customer_detail(request, customer_id):
    ctx = _get_admin_context(request, 'customers', 'customers')
    customer = get_object_or_404(CustomerProfile.objects.select_related('user'), pk=customer_id)
    bookings = customer.bookings.select_related('package', 'package__destination', 'applied_offer').all()
    queries = customer.queries.select_related('package').all()
    applied_offers = customer.applied_offers.select_related('offer', 'booking').all()

    total_spent = bookings.exclude(booking_status='Cancelled').aggregate(
        total=Sum('final_amount')
    )['total'] or Decimal('0.00')

    ctx.update({
        'customer': customer,
        'bookings': bookings,
        'queries': queries,
        'applied_offers': applied_offers,
        'total_spent': total_spent,
    })
    return render(request, 'travel/admin/customer_detail.html', ctx)


@admin_required
@require_POST
def admin_customer_toggle(request, customer_id):
    customer = get_object_or_404(CustomerProfile.objects.select_related('user'), pk=customer_id)
    customer.is_active = not customer.is_active
    customer.save(update_fields=['is_active', 'updated_at'])
    customer.user.is_active = customer.is_active
    customer.user.save(update_fields=['is_active'])
    state_label = 'activated' if customer.is_active else 'deactivated'
    messages.success(request, f'Customer "{customer.full_name}" has been {state_label}.')
    return redirect(request.POST.get('next') or 'admin_customers')


@admin_required
@require_POST
def admin_customer_delete(request, customer_id):
    customer = get_object_or_404(CustomerProfile.objects.select_related('user'), pk=customer_id)
    name = customer.full_name
    user = customer.user
    user.delete()  # Cascades to CustomerProfile, Bookings, Queries, AppliedOffers
    messages.success(request, f'Customer record "{name}" has been permanently deleted.')
    return redirect('admin_customers')


# ============================================================
# BOOKING MANAGEMENT
# ============================================================

@admin_required
def admin_bookings(request, status_preset=None):
    page_key = 'bookings_all'
    if status_preset == 'Pending':
        page_key = 'bookings_pending'
    elif status_preset == 'Confirmed':
        page_key = 'bookings_confirmed'
    elif status_preset == 'Cancelled':
        page_key = 'bookings_cancelled'

    ctx = _get_admin_context(request, 'bookings', page_key)

    search = request.GET.get('q', '').strip()
    status_filter = status_preset or request.GET.get('status', 'all').strip()
    payment_filter = request.GET.get('payment', 'all').strip()

    qs = Booking.objects.select_related(
        'customer', 'package', 'package__destination', 'applied_offer'
    ).order_by('-created_at')

    if search:
        qs = qs.filter(
            Q(booking_id__icontains=search)
            | Q(contact_name__icontains=search)
            | Q(contact_email__icontains=search)
            | Q(contact_mobile__icontains=search)
            | Q(customer__full_name__icontains=search)
            | Q(package__title__icontains=search)
            | Q(package__destination__name__icontains=search)
        )
    if status_filter and status_filter != 'all':
        qs = qs.filter(booking_status=status_filter)
    if payment_filter and payment_filter != 'all':
        qs = qs.filter(payment_status=payment_filter)

    page_obj, base_qs = paginate_queryset(request, qs, per_page=10)
    ctx.update({
        'page_obj': page_obj,
        'base_qs': base_qs,
        'search_query': search,
        'status_filter': status_filter,
        'payment_filter': payment_filter,
        'status_preset': status_preset,
        'booking_statuses': [s[0] for s in Booking.STATUS_CHOICES],
        'payment_statuses': [p[0] for p in Booking.PAYMENT_STATUS_CHOICES],
        'total_count': qs.count(),
    })
    return render(request, 'travel/admin/bookings.html', ctx)


@admin_required
@require_POST
def admin_booking_update(request, booking_id):
    booking = get_object_or_404(Booking, booking_id=booking_id)
    new_status = request.POST.get('booking_status', booking.booking_status)
    new_payment = request.POST.get('payment_status', booking.payment_status)

    valid_statuses = {s[0] for s in Booking.STATUS_CHOICES}
    valid_payments = {p[0] for p in Booking.PAYMENT_STATUS_CHOICES}

    if new_status not in valid_statuses or new_payment not in valid_payments:
        messages.error(request, 'Invalid booking or payment status selected.')
        return redirect(request.POST.get('next') or 'admin_bookings')

    prev_status = booking.booking_status
    with transaction.atomic():
        booking.booking_status = new_status
        booking.payment_status = new_payment
        booking.save(update_fields=['booking_status', 'payment_status', 'updated_at'])

        if hasattr(booking, 'payment'):
            booking.payment.status = new_payment
            if new_payment == 'Paid' and not booking.payment.paid_at:
                booking.payment.paid_at = timezone.now()
            booking.payment.save(update_fields=['status', 'paid_at'])

        if hasattr(booking, 'applied_offer_record'):
            booking.applied_offer_record.status = 'Reversed' if new_status == 'Cancelled' else 'Applied'
            booking.applied_offer_record.save(update_fields=['status'])

        # Adjust slots cleanly if transitioning to/from Cancelled
        if prev_status != 'Cancelled' and new_status == 'Cancelled':
            booking.package.available_slots += booking.travellers
            booking.package.save(update_fields=['available_slots'])
        elif prev_status == 'Cancelled' and new_status != 'Cancelled':
            booking.package.available_slots = max(0, booking.package.available_slots - booking.travellers)
            booking.package.save(update_fields=['available_slots'])

    messages.success(request, f'Booking {booking.booking_id} updated to {new_status} / Payment: {new_payment}.')
    return redirect(request.POST.get('next') or 'admin_bookings')


# ============================================================
# CUSTOMER QUERY MANAGEMENT
# ============================================================

@admin_required
def admin_queries(request):
    ctx = _get_admin_context(request, 'communication', 'queries')
    search = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', 'all').strip()

    qs = CustomerQuery.objects.select_related('customer', 'package', 'replied_by').order_by('-created_at')
    if search:
        qs = qs.filter(
            Q(query_code__icontains=search)
            | Q(subject__icontains=search)
            | Q(description__icontains=search)
            | Q(customer__full_name__icontains=search)
            | Q(customer__email__icontains=search)
        )
    if status_filter and status_filter != 'all':
        qs = qs.filter(status=status_filter)

    page_obj, base_qs = paginate_queryset(request, qs, per_page=10)
    ctx.update({
        'page_obj': page_obj,
        'base_qs': base_qs,
        'search_query': search,
        'status_filter': status_filter,
        'query_statuses': [s[0] for s in CustomerQuery.STATUS_CHOICES],
        'total_count': qs.count(),
    })
    return render(request, 'travel/admin/queries.html', ctx)


@admin_required
@require_POST
def admin_query_reply(request, query_id):
    qry = get_object_or_404(CustomerQuery, pk=query_id)
    reply_text = request.POST.get('admin_reply', '').strip()
    new_status = request.POST.get('status', qry.status)

    valid_statuses = {s[0] for s in CustomerQuery.STATUS_CHOICES}
    if new_status not in valid_statuses:
        new_status = qry.status

    qry.status = new_status
    if reply_text:
        qry.admin_reply = reply_text
        qry.replied_by = request.user
        qry.replied_at = timezone.now()
    qry.save()
    messages.success(request, f'Query {qry.query_code} updated ({qry.status}).')
    return redirect(request.POST.get('next') or 'admin_queries')


# ============================================================
# CONTACT MESSAGE MANAGEMENT
# ============================================================

@admin_required
def admin_contacts(request):
    ctx = _get_admin_context(request, 'communication', 'contacts')
    search = request.GET.get('q', '').strip()
    filter_val = request.GET.get('filter', 'all').strip()

    qs = ContactMessage.objects.select_related('replied_by').order_by('-created_at')
    if search:
        qs = qs.filter(
            Q(name__icontains=search)
            | Q(email__icontains=search)
            | Q(phone__icontains=search)
            | Q(subject__icontains=search)
            | Q(message__icontains=search)
        )
    if filter_val == 'unread':
        qs = qs.filter(is_read=False)
    elif filter_val == 'read':
        qs = qs.filter(is_read=True)
    elif filter_val == 'replied':
        qs = qs.exclude(admin_reply='')

    page_obj, base_qs = paginate_queryset(request, qs, per_page=10)
    ctx.update({
        'page_obj': page_obj,
        'base_qs': base_qs,
        'search_query': search,
        'filter_val': filter_val,
        'total_count': qs.count(),
    })
    return render(request, 'travel/admin/contacts.html', ctx)


@admin_required
@require_POST
def admin_contact_action(request, contact_id):
    msg = get_object_or_404(ContactMessage, pk=contact_id)
    action = request.POST.get('action', '')
    next_url = request.POST.get('next') or 'admin_contacts'

    if action == 'toggle_read':
        msg.is_read = not msg.is_read
        msg.save(update_fields=['is_read'])
        messages.success(request, f'Message marked as {"Read" if msg.is_read else "Unread"}.')
    elif action == 'reply':
        reply_text = request.POST.get('admin_reply', '').strip()
        if not reply_text:
            messages.error(request, 'Reply message cannot be empty.')
        else:
            msg.admin_reply = reply_text
            msg.replied_by = request.user
            msg.replied_at = timezone.now()
            msg.is_read = True
            msg.save()
            messages.success(request, f'Reply saved for {msg.name}.')
    elif action == 'delete':
        sender_name = msg.name
        msg.delete()
        messages.success(request, f'Contact message from "{sender_name}" deleted.')

    return redirect(next_url)


# ============================================================
# OFFERS & APPLIED OFFERS MANAGEMENT
# ============================================================

@admin_required
def admin_offers(request):
    ctx = _get_admin_context(request, 'offers', 'manage_offers')
    today = timezone.localdate()

    if request.method == 'POST':
        offer_id = request.POST.get('offer_id', '').strip()
        title = request.POST.get('title', '').strip()
        coupon_code = request.POST.get('coupon_code', '').strip().upper()
        description = request.POST.get('description', '').strip()
        discount_type = request.POST.get('discount_type', 'percentage').strip()
        discount_value_raw = request.POST.get('discount_value', '').strip()
        min_amount_raw = request.POST.get('min_booking_amount', '0').strip() or '0'
        max_disc_raw = request.POST.get('max_discount_amount', '').strip()
        start_date_raw = request.POST.get('start_date', '').strip()
        expiry_date_raw = request.POST.get('expiry_date', '').strip()
        terms_conditions = request.POST.get('terms_conditions', '').strip()
        is_active = request.POST.get('is_active') == 'on'

        errors = []
        if len(title) < 2:
            errors.append('Offer title is required.')
        if len(coupon_code) < 3:
            errors.append('Coupon code must be at least 3 characters.')

        dup_qs = Offer.objects.filter(coupon_code__iexact=coupon_code)
        if offer_id:
            dup_qs = dup_qs.exclude(pk=offer_id)
        if dup_qs.exists():
            errors.append(f'Coupon code "{coupon_code}" already exists.')

        try:
            discount_value = Decimal(discount_value_raw)
            if discount_value <= 0:
                errors.append('Discount value must be greater than zero.')
            if discount_type == 'percentage' and discount_value > 95:
                errors.append('Percentage discount cannot exceed 95%.')
        except InvalidOperation:
            discount_value = Decimal('0')
            errors.append('Please enter a valid discount value.')

        try:
            min_booking_amount = Decimal(min_amount_raw)
            if min_booking_amount < 0:
                errors.append('Minimum booking amount cannot be negative.')
        except InvalidOperation:
            min_booking_amount = Decimal('0')
            errors.append('Please enter a valid minimum booking amount.')

        max_discount_amount = None
        if max_disc_raw:
            try:
                max_discount_amount = Decimal(max_disc_raw)
                if max_discount_amount <= 0:
                    errors.append('Maximum discount must be greater than zero.')
            except InvalidOperation:
                errors.append('Please enter a valid maximum discount amount.')

        start_date = parse_date(start_date_raw)
        expiry_date = parse_date(expiry_date_raw)
        if not start_date or not expiry_date:
            errors.append('Please select valid start and expiry dates.')
        elif expiry_date < start_date:
            errors.append('Expiry date cannot be earlier than start date.')

        if errors:
            for err in errors:
                messages.error(request, err)
        else:
            defaults = {
                'title': title,
                'coupon_code': coupon_code,
                'description': description,
                'discount_type': discount_type if discount_type in ('percentage', 'fixed') else 'percentage',
                'discount_value': discount_value,
                'min_booking_amount': min_booking_amount,
                'max_discount_amount': max_discount_amount,
                'start_date': start_date,
                'expiry_date': expiry_date,
                'terms_conditions': terms_conditions,
                'is_active': is_active,
            }
            if offer_id:
                offer = get_object_or_404(Offer, pk=offer_id)
                for key, val in defaults.items():
                    setattr(offer, key, val)
                offer.save()
                messages.success(request, f'Offer "{offer.title}" ({offer.coupon_code}) updated.')
            else:
                offer = Offer.objects.create(**defaults)
                messages.success(request, f'Offer "{offer.title}" ({offer.coupon_code}) created.')
            return redirect('admin_offers')

    edit_offer = None
    edit_id = request.GET.get('edit')
    if edit_id:
        edit_offer = Offer.objects.filter(pk=edit_id).first()

    search = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', 'all').strip()
    qs = Offer.objects.annotate(uses_count=Count('applications')).order_by('-created_at')
    if search:
        qs = qs.filter(Q(title__icontains=search) | Q(coupon_code__icontains=search))
    if status_filter == 'active':
        qs = qs.filter(is_active=True, start_date__lte=today, expiry_date__gte=today)
    elif status_filter == 'inactive':
        qs = qs.filter(is_active=False)
    elif status_filter == 'expired':
        qs = qs.filter(expiry_date__lt=today)

    page_obj, base_qs = paginate_queryset(request, qs, per_page=10)
    ctx.update({
        'page_obj': page_obj,
        'base_qs': base_qs,
        'search_query': search,
        'status_filter': status_filter,
        'edit_offer': edit_offer,
        'today': today,
    })
    return render(request, 'travel/admin/offers.html', ctx)


@admin_required
@require_POST
def admin_offer_toggle(request, offer_id):
    offer = get_object_or_404(Offer, pk=offer_id)
    offer.is_active = not offer.is_active
    offer.save(update_fields=['is_active', 'updated_at'])
    messages.success(request, f'Offer "{offer.coupon_code}" {"activated" if offer.is_active else "deactivated"}.')
    return redirect('admin_offers')


@admin_required
@require_POST
def admin_offer_delete(request, offer_id):
    offer = get_object_or_404(Offer, pk=offer_id)
    code = offer.coupon_code
    offer.delete()
    messages.success(request, f'Offer "{code}" deleted.')
    return redirect('admin_offers')


@admin_required
def admin_applied_offers(request):
    ctx = _get_admin_context(request, 'offers', 'applied_offers')
    search = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', 'all').strip()

    qs = AppliedOffer.objects.select_related('customer', 'offer', 'booking').order_by('-applied_at')
    if search:
        qs = qs.filter(
            Q(customer__full_name__icontains=search)
            | Q(customer__email__icontains=search)
            | Q(coupon_code__icontains=search)
            | Q(offer_name__icontains=search)
            | Q(booking__booking_id__icontains=search)
        )
    if status_filter != 'all':
        qs = qs.filter(status=status_filter)

    totals = qs.aggregate(
        total_discount=Sum('discount_amount'),
        total_final=Sum('final_amount'),
    )
    page_obj, base_qs = paginate_queryset(request, qs, per_page=10)
    ctx.update({
        'page_obj': page_obj,
        'base_qs': base_qs,
        'search_query': search,
        'status_filter': status_filter,
        'total_discount': totals['total_discount'] or Decimal('0.00'),
        'total_final': totals['total_final'] or Decimal('0.00'),
        'total_count': qs.count(),
    })
    return render(request, 'travel/admin/applied_offers.html', ctx)


# ============================================================
# TRAVEL PACKAGE & DESTINATION MANAGEMENT
# ============================================================

@admin_required
def admin_packages(request):
    ctx = _get_admin_context(request, 'travel', 'all_packages')
    search = request.GET.get('q', '').strip()
    pkg_type = request.GET.get('type', 'all').strip()
    status_filter = request.GET.get('status', 'all').strip()

    qs = TravelPackage.objects.select_related('destination').annotate(
        booking_count=Count('bookings')
    ).order_by('-created_at')

    if search:
        qs = qs.filter(
            Q(title__icontains=search)
            | Q(location_text__icontains=search)
            | Q(category__icontains=search)
            | Q(destination__name__icontains=search)
        )
    if pkg_type in ('domestic', 'international'):
        qs = qs.filter(package_type=pkg_type)
    if status_filter == 'active':
        qs = qs.filter(is_active=True)
    elif status_filter == 'inactive':
        qs = qs.filter(is_active=False)

    page_obj, base_qs = paginate_queryset(request, qs, per_page=10)
    ctx.update({
        'page_obj': page_obj,
        'base_qs': base_qs,
        'search_query': search,
        'pkg_type': pkg_type,
        'status_filter': status_filter,
        'total_count': qs.count(),
    })
    return render(request, 'travel/admin/packages.html', ctx)


@admin_required
def admin_package_form(request, package_id=None):
    package = get_object_or_404(TravelPackage, pk=package_id) if package_id else None
    active_page = 'all_packages' if package else 'add_package'
    ctx = _get_admin_context(request, 'travel', active_page)
    destinations = Destination.objects.order_by('name')

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        dest_id = request.POST.get('destination_id', '').strip()
        package_type = request.POST.get('package_type', 'domestic').strip()
        category = request.POST.get('category', 'ADVENTURE').strip().upper()
        location_text = request.POST.get('location_text', '').strip()
        duration_days_raw = request.POST.get('duration_days', '4').strip()
        duration_nights_raw = request.POST.get('duration_nights', '3').strip()
        price_raw = request.POST.get('price_per_person', '').strip()
        available_slots_raw = request.POST.get('available_slots', '20').strip()
        short_description = request.POST.get('short_description', '').strip()
        full_description = request.POST.get('full_description', '').strip()
        highlights = request.POST.get('highlights', '').strip()
        inclusions = request.POST.get('inclusions', '').strip()
        exclusions = request.POST.get('exclusions', '').strip()
        itinerary = request.POST.get('itinerary', '').strip()
        image_url = request.POST.get('image_url', '').strip()
        uploaded_image = request.FILES.get('image')
        is_popular = request.POST.get('is_popular') == 'on'
        is_featured = request.POST.get('is_featured') == 'on'
        is_active = request.POST.get('is_active') == 'on'

        errors = []
        if len(title) < 3:
            errors.append('Package title must be at least 3 characters.')
        destination = Destination.objects.filter(pk=dest_id).first() if dest_id else None
        if not destination:
            errors.append('Please select a destination.')

        try:
            duration_days = int(duration_days_raw)
            duration_nights = int(duration_nights_raw)
            if duration_days < 1 or duration_nights < 0:
                errors.append('Duration days must be at least 1.')
        except ValueError:
            duration_days, duration_nights = 4, 3
            errors.append('Please enter valid duration days and nights.')

        try:
            price_per_person = Decimal(price_raw)
            if price_per_person <= 0:
                errors.append('Price per person must be greater than zero.')
        except InvalidOperation:
            price_per_person = Decimal('0')
            errors.append('Please enter a valid price per person.')

        try:
            available_slots = int(available_slots_raw)
            if available_slots < 0:
                errors.append('Available slots cannot be negative.')
        except ValueError:
            available_slots = 20
            errors.append('Please enter a valid slot count.')

        if not short_description:
            errors.append('Short description is required.')

        img_ok, img_err = validate_uploaded_image(uploaded_image)
        if not img_ok:
            errors.append(img_err)

        if errors:
            for err in errors:
                messages.error(request, err)
        else:
            if not location_text and destination:
                location_text = destination.location_label
            target = package or TravelPackage()
            target.title = title
            target.destination = destination
            target.package_type = package_type if package_type in ('domestic', 'international') else 'domestic'
            target.category = category or 'HOLIDAY'
            target.location_text = location_text
            target.duration_days = duration_days
            target.duration_nights = duration_nights
            target.price_per_person = price_per_person
            target.available_slots = available_slots
            target.short_description = short_description
            target.full_description = full_description
            target.highlights = highlights
            target.inclusions = inclusions
            target.exclusions = exclusions
            target.itinerary = itinerary
            target.image_url = image_url
            if uploaded_image:
                target.image = uploaded_image
            target.is_popular = is_popular
            target.is_featured = is_featured
            target.is_active = is_active
            target.save()

            messages.success(
                request,
                f'Package "{target.title}" {"updated" if package else "created"} successfully.',
            )
            return redirect('admin_packages')

    ctx.update({
        'package': package,
        'destinations': destinations,
    })
    return render(request, 'travel/admin/package_form.html', ctx)


@admin_required
@require_POST
def admin_package_toggle(request, package_id):
    pkg = get_object_or_404(TravelPackage, pk=package_id)
    pkg.is_active = not pkg.is_active
    pkg.save(update_fields=['is_active', 'updated_at'])
    messages.success(request, f'Package "{pkg.title}" {"activated" if pkg.is_active else "deactivated"}.')
    return redirect('admin_packages')


@admin_required
@require_POST
def admin_package_delete(request, package_id):
    pkg = get_object_or_404(TravelPackage, pk=package_id)
    if pkg.bookings.exists():
        messages.error(
            request,
            f'Cannot delete "{pkg.title}" because it has linked customer bookings. Deactivate it instead.',
        )
    else:
        title = pkg.title
        pkg.delete()
        messages.success(request, f'Package "{title}" deleted.')
    return redirect('admin_packages')


@admin_required
def admin_destinations(request):
    ctx = _get_admin_context(request, 'travel', 'destinations')

    if request.method == 'POST':
        dest_id = request.POST.get('dest_id', '').strip()
        name = request.POST.get('name', '').strip()
        location_label = request.POST.get('location_label', '').strip()
        country = request.POST.get('country', 'India').strip()
        scope = request.POST.get('scope', 'domestic').strip()
        category = request.POST.get('category', 'nature').strip().lower()
        tagline = request.POST.get('tagline', 'DISCOVER & EXPLORE').strip().upper()
        short_description = request.POST.get('short_description', '').strip()
        full_description = request.POST.get('full_description', '').strip()
        best_time = request.POST.get('best_time_to_visit', '').strip()
        highlights = request.POST.get('highlights', '').strip()
        image_url = request.POST.get('image_url', '').strip()
        uploaded_image = request.FILES.get('image')
        is_featured = request.POST.get('is_featured') == 'on'
        is_active = request.POST.get('is_active') == 'on'

        errors = []
        if len(name) < 2:
            errors.append('Destination name is required.')
        if not location_label:
            errors.append('Location label is required.')
        if not short_description:
            errors.append('Short description is required.')
        img_ok, img_err = validate_uploaded_image(uploaded_image)
        if not img_ok:
            errors.append(img_err)

        if errors:
            for err in errors:
                messages.error(request, err)
        else:
            dest = get_object_or_404(Destination, pk=dest_id) if dest_id else Destination()
            dest.name = name
            dest.location_label = location_label.upper()
            dest.country = country or 'India'
            dest.scope = scope if scope in ('domestic', 'international') else 'domestic'
            dest.category = category or 'nature'
            dest.tagline = tagline or 'DISCOVER & EXPLORE'
            dest.short_description = short_description
            dest.full_description = full_description
            dest.best_time_to_visit = best_time
            dest.highlights = highlights
            dest.image_url = image_url
            if uploaded_image:
                dest.image = uploaded_image
            dest.is_featured = is_featured
            dest.is_active = is_active
            dest.save()
            messages.success(
                request,
                f'Destination "{dest.name}" {"updated" if dest_id else "added"} successfully.',
            )
            return redirect('admin_destinations')

    edit_dest = None
    if request.GET.get('edit'):
        edit_dest = Destination.objects.filter(pk=request.GET.get('edit')).first()

    search = request.GET.get('q', '').strip()
    scope_filter = request.GET.get('scope', 'all').strip()
    qs = Destination.objects.annotate(pkg_count=Count('packages')).order_by('display_order', 'name')
    if search:
        qs = qs.filter(Q(name__icontains=search) | Q(location_label__icontains=search) | Q(country__icontains=search))
    if scope_filter in ('domestic', 'international'):
        qs = qs.filter(scope=scope_filter)

    page_obj, base_qs = paginate_queryset(request, qs, per_page=10)
    ctx.update({
        'page_obj': page_obj,
        'base_qs': base_qs,
        'search_query': search,
        'scope_filter': scope_filter,
        'edit_dest': edit_dest,
    })
    return render(request, 'travel/admin/destinations.html', ctx)


@admin_required
@require_POST
def admin_destination_toggle(request, dest_id):
    dest = get_object_or_404(Destination, pk=dest_id)
    dest.is_active = not dest.is_active
    dest.save(update_fields=['is_active', 'updated_at'])
    messages.success(request, f'Destination "{dest.name}" {"activated" if dest.is_active else "deactivated"}.')
    return redirect('admin_destinations')


@admin_required
@require_POST
def admin_destination_delete(request, dest_id):
    dest = get_object_or_404(Destination, pk=dest_id)
    if dest.packages.exists():
        messages.error(
            request,
            f'Cannot delete "{dest.name}" while travel packages are linked to it.',
        )
    else:
        name = dest.name
        dest.delete()
        messages.success(request, f'Destination "{name}" deleted.')
    return redirect('admin_destinations')


# ============================================================
# ADMIN SETTINGS (PROFILE & CHANGE PASSWORD)
# ============================================================

@admin_required
def admin_profile(request):
    ctx = _get_admin_context(request, 'settings', 'profile')
    profile = ctx['admin_profile']

    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        phone = request.POST.get('phone', '').strip()
        designation = request.POST.get('designation', '').strip()
        bio = request.POST.get('bio', '').strip()

        errors = []
        if len(full_name) < 2:
            errors.append('Full name is required.')
        try:
            validate_email(email)
        except ValidationError:
            errors.append('Please enter a valid email address.')

        if errors:
            for err in errors:
                messages.error(request, err)
        else:
            profile.full_name = full_name
            profile.phone = phone
            profile.designation = designation or 'Travel Administrator'
            profile.bio = bio
            profile.save()

            name_parts = full_name.split(None, 1)
            request.user.first_name = name_parts[0]
            request.user.last_name = name_parts[1] if len(name_parts) > 1 else ''
            request.user.email = email
            request.user.save(update_fields=['first_name', 'last_name', 'email'])

            messages.success(request, 'Administrator profile updated successfully.')
            return redirect('admin_profile')

    return render(request, 'travel/admin/profile.html', ctx)


@admin_required
def admin_change_password(request):
    ctx = _get_admin_context(request, 'settings', 'change_password')

    if request.method == 'POST':
        current_pw = request.POST.get('current_password', '')
        new_pw = request.POST.get('new_password', '')
        confirm_pw = request.POST.get('confirm_password', '')

        if not request.user.check_password(current_pw):
            messages.error(request, 'Current password is incorrect.')
        elif len(new_pw) < 8:
            messages.error(request, 'New password must be at least 8 characters long.')
        elif new_pw != confirm_pw:
            messages.error(request, 'New password and confirm password do not match.')
        else:
            request.user.set_password(new_pw)
            request.user.save()
            update_session_auth_hash(request, request.user)
            messages.success(request, 'Administrator password changed successfully.')
            return redirect('admin_change_password')

    return render(request, 'travel/admin/change_password.html', ctx)
