from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .decorators import customer_required, is_valid_mobile, normalize_mobile
from .models import (
    AppliedOffer,
    Booking,
    ContactMessage,
    CustomerProfile,
    CustomerQuery,
    Destination,
    Offer,
    Payment,
    TravelPackage,
)


def _active_offers_qs():
    today = timezone.localdate()
    return Offer.objects.filter(
        is_active=True,
        start_date__lte=today,
        expiry_date__gte=today,
    ).order_by('-created_at')


def home(request):
    """Home page showcasing featured destinations, domestic & international packages, and live offers."""
    featured_destinations = Destination.objects.filter(is_active=True, is_featured=True)[:6]
    if not featured_destinations:
        featured_destinations = Destination.objects.filter(is_active=True)[:6]

    featured_packages = TravelPackage.objects.filter(is_active=True, is_featured=True).select_related('destination')[:6]
    if not featured_packages:
        featured_packages = TravelPackage.objects.filter(is_active=True).select_related('destination')[:6]

    domestic_packages = TravelPackage.objects.filter(
        is_active=True, package_type='domestic'
    ).select_related('destination')[:3]
    international_packages = TravelPackage.objects.filter(
        is_active=True, package_type='international'
    ).select_related('destination')[:3]

    active_offers = _active_offers_qs()[:3]

    return render(request, 'travel/home.html', {
        'featured_destinations': featured_destinations,
        'featured_packages': featured_packages,
        'domestic_packages': domestic_packages,
        'international_packages': international_packages,
        'active_offers': active_offers,
    })


def about(request):
    return render(request, 'travel/about.html', {
        'destinations_count': Destination.objects.filter(is_active=True).count(),
        'packages_count': TravelPackage.objects.filter(is_active=True).count(),
        'customers_count': CustomerProfile.objects.filter(is_active=True).count(),
    })


def destinations(request):
    qs = Destination.objects.filter(is_active=True)
    scope = request.GET.get('scope', 'all').strip().lower()
    if scope in ('domestic', 'international'):
        qs = qs.filter(scope=scope)
    return render(request, 'travel/destinations.html', {
        'destinations': qs,
        'active_scope': scope,
    })


def destination_detail(request, slug):
    destination = get_object_or_404(Destination, slug=slug, is_active=True)
    related_packages = destination.packages.filter(is_active=True)
    other_destinations = Destination.objects.filter(is_active=True).exclude(pk=destination.pk)[:3]
    return render(request, 'travel/destination_detail.html', {
        'destination': destination,
        'related_packages': related_packages,
        'other_destinations': other_destinations,
    })


def _filter_packages(request, qs):
    search = request.GET.get('q', '').strip()
    category = request.GET.get('category', 'all').strip()
    sort_by = request.GET.get('sort', 'featured').strip()

    if search:
        qs = qs.filter(
            Q(title__icontains=search)
            | Q(location_text__icontains=search)
            | Q(destination__name__icontains=search)
            | Q(category__icontains=search)
        )
    if category and category.lower() != 'all':
        qs = qs.filter(category__iexact=category)

    if sort_by == 'price_asc':
        qs = qs.order_by('price_per_person')
    elif sort_by == 'price_desc':
        qs = qs.order_by('-price_per_person')
    elif sort_by == 'duration':
        qs = qs.order_by('duration_days')
    else:
        qs = qs.order_by('-is_popular', '-is_featured', '-created_at')

    return qs, search, category, sort_by


def packages(request):
    qs = TravelPackage.objects.filter(is_active=True).select_related('destination')
    pkg_type = request.GET.get('type', 'all').strip().lower()
    if pkg_type in ('domestic', 'international'):
        qs = qs.filter(package_type=pkg_type)

    categories = list(
        TravelPackage.objects.filter(is_active=True)
        .values_list('category', flat=True)
        .distinct()
    )
    qs, search, category, sort_by = _filter_packages(request, qs)
    return render(request, 'travel/packages.html', {
        'packages': qs,
        'categories': categories,
        'active_type': pkg_type,
        'search_query': search,
        'active_category': category,
        'sort_by': sort_by,
    })


def domestic_packages(request):
    base_qs = TravelPackage.objects.filter(is_active=True, package_type='domestic').select_related('destination')
    categories = list(base_qs.values_list('category', flat=True).distinct())
    qs, search, category, sort_by = _filter_packages(request, base_qs)
    return render(request, 'travel/domestic_packages.html', {
        'packages': qs,
        'categories': categories,
        'search_query': search,
        'active_category': category,
        'sort_by': sort_by,
    })


def international_packages(request):
    base_qs = TravelPackage.objects.filter(is_active=True, package_type='international').select_related('destination')
    categories = list(base_qs.values_list('category', flat=True).distinct())
    qs, search, category, sort_by = _filter_packages(request, base_qs)
    return render(request, 'travel/international_packages.html', {
        'packages': qs,
        'categories': categories,
        'search_query': search,
        'active_category': category,
        'sort_by': sort_by,
    })


def package_detail(request, slug):
    package = get_object_or_404(TravelPackage.objects.select_related('destination'), slug=slug, is_active=True)
    related_packages = (
        TravelPackage.objects.filter(is_active=True, package_type=package.package_type)
        .exclude(pk=package.pk)
        .select_related('destination')[:3]
    )
    active_offers = _active_offers_qs()[:3]
    return render(request, 'travel/package_detail.html', {
        'package': package,
        'related_packages': related_packages,
        'active_offers': active_offers,
    })


def offers_page(request):
    offers = _active_offers_qs()
    return render(request, 'travel/offers.html', {
        'offers': offers,
    })


def contact(request):
    """Contact Us page that validates and saves ContactMessage records to DB."""
    form_data = {
        'name': '',
        'email': '',
        'phone': '',
        'subject': request.GET.get('package', ''),
        'message': '',
    }
    if request.user.is_authenticated and hasattr(request.user, 'customer_profile'):
        cp = request.user.customer_profile
        form_data['name'] = cp.full_name
        form_data['email'] = cp.email
        form_data['phone'] = cp.mobile

    if request.GET.get('package'):
        form_data['subject'] = 'Travel Package'
        form_data['message'] = f"I would like more information about the {request.GET.get('package')} package."

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        subject = request.POST.get('subject', '').strip()
        message_text = request.POST.get('message', '').strip()
        form_data = {
            'name': name,
            'email': email,
            'phone': phone,
            'subject': subject,
            'message': message_text,
        }

        errors = []
        if len(name) < 2:
            errors.append('Please enter your full name.')
        try:
            validate_email(email)
        except ValidationError:
            errors.append('Please enter a valid email address.')
        if phone and not is_valid_mobile(phone):
            errors.append('Please enter a valid phone number (10–15 digits).')
        if not subject:
            errors.append('Please select or enter a subject.')
        if len(message_text) < 10:
            errors.append('Please enter a message of at least 10 characters.')

        if errors:
            for err in errors:
                messages.error(request, err)
        else:
            ContactMessage.objects.create(
                name=name,
                email=email,
                phone=phone,
                subject=subject,
                message=message_text,
            )
            messages.success(
                request,
                'Thank you for reaching out! Your message has been saved and our travel team will respond shortly.',
            )
            return redirect('contact')

    return render(request, 'travel/contact.html', {'form_data': form_data})


def apply_coupon_api(request):
    """AJAX endpoint to validate a coupon code against a booking amount."""
    code = request.GET.get('code', '').strip().upper()
    amount_raw = request.GET.get('amount', '0').strip()
    try:
        amount = Decimal(amount_raw)
    except Exception:
        return JsonResponse({'valid': False, 'message': 'Invalid booking amount.'}, status=400)

    if not code:
        return JsonResponse({'valid': False, 'message': 'Please enter a coupon code.'}, status=400)

    offer = Offer.objects.filter(coupon_code__iexact=code).first()
    if not offer:
        return JsonResponse({'valid': False, 'message': f'Coupon code "{code}" was not found.'})

    discount, error = offer.calculate_discount(amount)
    if error:
        return JsonResponse({'valid': False, 'message': error})

    final_amount = (amount - discount).quantize(Decimal('0.01'))
    return JsonResponse({
        'valid': True,
        'coupon_code': offer.coupon_code,
        'offer_name': offer.title,
        'discount_amount': str(discount),
        'final_amount': str(final_amount),
        'message': f'Coupon {offer.coupon_code} applied! You save ₹{discount:,.2f}.',
    })


def booking_page(request, slug=None):
    """Travel Package Booking Page with live calculator, coupon validation, and DB persistence."""
    all_packages = TravelPackage.objects.filter(is_active=True).select_related('destination')
    selected_package = None
    if slug:
        selected_package = get_object_or_404(all_packages, slug=slug)
    elif request.GET.get('package'):
        selected_package = all_packages.filter(slug=request.GET.get('package')).first()
    if not selected_package:
        selected_package = all_packages.first()

    active_offers = _active_offers_qs()
    customer_profile = getattr(request.user, 'customer_profile', None) if request.user.is_authenticated else None

    initial_coupon = request.GET.get('coupon', '').strip().upper()
    today = timezone.localdate()

    form_data = {
        'package_id': selected_package.id if selected_package else '',
        'travel_date': (today + timezone.timedelta(days=14)).isoformat(),
        'travellers': 2,
        'contact_name': customer_profile.full_name if customer_profile else '',
        'contact_email': customer_profile.email if customer_profile else '',
        'contact_mobile': customer_profile.mobile if customer_profile else '',
        'coupon_code': initial_coupon,
        'payment_method': 'UPI',
        'pay_now': 'later',
        'special_requests': '',
    }

    if request.method == 'POST':
        if not request.user.is_authenticated or customer_profile is None:
            messages.info(request, 'Please sign in or register as a customer to confirm your booking.')
            return redirect(f"/login/?next={request.get_full_path()}")

        if not customer_profile.is_active or not request.user.is_active:
            messages.error(request, 'Your customer account is deactivated and cannot place bookings.')
            return redirect('customer_dashboard')

        pkg_id = request.POST.get('package_id')
        selected_package = get_object_or_404(all_packages, pk=pkg_id)

        travel_date_raw = request.POST.get('travel_date', '').strip()
        travellers_raw = request.POST.get('travellers', '1').strip()
        contact_name = request.POST.get('contact_name', '').strip()
        contact_email = request.POST.get('contact_email', '').strip()
        contact_mobile = request.POST.get('contact_mobile', '').strip()
        coupon_code = request.POST.get('coupon_code', '').strip().upper()
        payment_method = request.POST.get('payment_method', 'UPI').strip()
        pay_now = request.POST.get('pay_now', 'later').strip()
        special_requests = request.POST.get('special_requests', '').strip()

        form_data = {
            'package_id': selected_package.id,
            'travel_date': travel_date_raw,
            'travellers': travellers_raw,
            'contact_name': contact_name,
            'contact_email': contact_email,
            'contact_mobile': contact_mobile,
            'coupon_code': coupon_code,
            'payment_method': payment_method,
            'pay_now': pay_now,
            'special_requests': special_requests,
        }

        errors = []
        travel_date = parse_date(travel_date_raw)
        if not travel_date or travel_date < today:
            errors.append('Please select a valid future travel date.')

        try:
            travellers = int(travellers_raw)
            if travellers < 1 or travellers > 30:
                errors.append('Number of travellers must be between 1 and 30.')
        except ValueError:
            travellers = 1
            errors.append('Please enter a valid number of travellers.')

        if selected_package.available_slots < travellers:
            errors.append(
                f'Only {selected_package.available_slots} slot(s) currently available for {selected_package.title}.'
            )

        if len(contact_name) < 2:
            errors.append('Please enter the primary traveller name.')
        try:
            validate_email(contact_email)
        except ValidationError:
            errors.append('Please enter a valid contact email.')
        if not is_valid_mobile(contact_mobile):
            errors.append('Please enter a valid contact mobile number.')

        original_amount = (selected_package.price_per_person * travellers).quantize(Decimal('0.01'))
        offer_obj = None
        discount_amount = Decimal('0.00')
        if coupon_code:
            offer_obj = Offer.objects.filter(coupon_code__iexact=coupon_code).first()
            if not offer_obj:
                errors.append(f'Coupon code "{coupon_code}" is invalid.')
            else:
                discount_amount, coupon_err = offer_obj.calculate_discount(original_amount)
                if coupon_err:
                    errors.append(coupon_err)

        valid_methods = {choice[0] for choice in Payment.METHOD_CHOICES}
        if payment_method not in valid_methods:
            payment_method = 'UPI'

        if errors:
            for err in errors:
                messages.error(request, err)
        else:
            final_amount = (original_amount - discount_amount).quantize(Decimal('0.01'))
            is_paid = pay_now == 'now' and payment_method != 'PayAtOffice'
            pay_status = 'Paid' if is_paid else 'Pending'

            with transaction.atomic():
                booking = Booking.objects.create(
                    customer=customer_profile,
                    package=selected_package,
                    travel_date=travel_date,
                    travellers=travellers,
                    contact_name=contact_name,
                    contact_email=contact_email,
                    contact_mobile=normalize_mobile(contact_mobile) or contact_mobile,
                    special_requests=special_requests,
                    price_per_person=selected_package.price_per_person,
                    original_amount=original_amount,
                    applied_offer=offer_obj,
                    coupon_code=offer_obj.coupon_code if offer_obj else '',
                    discount_amount=discount_amount,
                    final_amount=final_amount,
                    booking_status='Pending',
                    payment_status=pay_status,
                )
                Payment.objects.create(
                    booking=booking,
                    payment_method=payment_method,
                    amount=final_amount,
                    status=pay_status,
                    paid_at=timezone.now() if is_paid else None,
                )
                if offer_obj and discount_amount > 0:
                    AppliedOffer.objects.create(
                        customer=customer_profile,
                        offer=offer_obj,
                        booking=booking,
                        coupon_code=offer_obj.coupon_code,
                        offer_name=offer_obj.title,
                        original_amount=original_amount,
                        discount_amount=discount_amount,
                        final_amount=final_amount,
                        status='Applied',
                    )
                selected_package.available_slots = max(0, selected_package.available_slots - travellers)
                selected_package.save(update_fields=['available_slots'])

            messages.success(
                request,
                f'Booking {booking.booking_id} created successfully! Track your booking status below.',
            )
            return redirect(f"/dashboard/?tab=bookings&highlight={booking.booking_id}")

    return render(request, 'travel/booking.html', {
        'packages': all_packages,
        'selected_package': selected_package,
        'active_offers': active_offers,
        'form_data': form_data,
        'min_date': today.isoformat(),
    })


# ============================================================
# CUSTOMER AUTHENTICATION & DASHBOARD
# ============================================================

def customer_register(request):
    if request.user.is_authenticated and hasattr(request.user, 'customer_profile'):
        return redirect('customer_dashboard')

    form_data = {'full_name': '', 'email': '', 'mobile': '', 'terms': False}
    next_url = request.POST.get('next') or request.GET.get('next') or ''

    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        raw_mobile = request.POST.get('mobile', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        terms = request.POST.get('terms') == 'on'

        form_data = {
            'full_name': full_name,
            'email': email,
            'mobile': raw_mobile,
            'terms': terms,
        }

        errors = []
        if len(full_name) < 2:
            errors.append('Please enter your full name (at least 2 characters).')

        try:
            validate_email(email)
        except ValidationError:
            errors.append('Please enter a valid email address.')

        if not is_valid_mobile(raw_mobile):
            errors.append('Please enter a valid 10 to 15 digit mobile number.')
        normalized_mobile = normalize_mobile(raw_mobile)

        if len(password) < 8:
            errors.append('Password must be at least 8 characters long.')
        if password != confirm_password:
            errors.append('Password and Confirm Password do not match.')
        if not terms:
            errors.append('You must accept the Terms & Conditions to register.')

        if not errors:
            if (
                CustomerProfile.objects.filter(email__iexact=email).exists()
                or User.objects.filter(email__iexact=email).exists()
                or User.objects.filter(username__iexact=email).exists()
            ):
                errors.append('An account with this email address already exists.')
            if CustomerProfile.objects.filter(mobile=normalized_mobile).exists():
                errors.append('An account with this mobile number already exists.')

        if errors:
            for err in errors:
                messages.error(request, err)
        else:
            name_parts = full_name.split(None, 1)
            first_name = name_parts[0]
            last_name = name_parts[1] if len(name_parts) > 1 else ''
            with transaction.atomic():
                user = User.objects.create_user(
                    username=email,
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                )
                CustomerProfile.objects.create(
                    user=user,
                    full_name=full_name,
                    email=email,
                    mobile=normalized_mobile,
                    accepted_terms=True,
                    is_active=True,
                )
            login(request, user)
            messages.success(request, f'Welcome to Travel Explorer, {full_name}! Your account is ready.')
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                return redirect(next_url)
            return redirect('customer_dashboard')

    return render(request, 'travel/register.html', {
        'form_data': form_data,
        'next_url': next_url,
    })


def customer_login(request):
    if request.user.is_authenticated and hasattr(request.user, 'customer_profile'):
        return redirect('customer_dashboard')

    identifier = ''
    remember_me = False
    next_url = request.POST.get('next') or request.GET.get('next') or ''

    if request.method == 'POST':
        identifier = request.POST.get('identifier', '').strip()
        password = request.POST.get('password', '')
        remember_me = request.POST.get('remember_me') == 'on'

        if not identifier or not password:
            messages.error(request, 'Please enter your email/mobile number and password.')
        else:
            profile = None
            if '@' in identifier:
                profile = CustomerProfile.objects.select_related('user').filter(email__iexact=identifier).first()
            else:
                norm = normalize_mobile(identifier)
                profile = CustomerProfile.objects.select_related('user').filter(
                    Q(mobile=norm) | Q(mobile=identifier)
                ).first()

            user = None
            if profile:
                user = authenticate(request, username=profile.user.username, password=password)
                if user is None and profile.user.check_password(password):
                    user = profile.user
            else:
                # Check if user entered username directly for a customer account
                candidate = User.objects.filter(username__iexact=identifier).first()
                if candidate and hasattr(candidate, 'customer_profile') and candidate.check_password(password):
                    user = candidate
                    profile = candidate.customer_profile

            if user is None:
                messages.error(request, 'Invalid email/mobile number or password.')
            elif not user.is_active or (profile and not profile.is_active):
                messages.error(request, 'Your account has been deactivated. Please contact Travel Explorer support.')
            else:
                login(request, user)
                request.session.set_expiry(1209600 if remember_me else 0)
                messages.success(request, f'Welcome back, {profile.full_name}!')
                if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                    return redirect(next_url)
                return redirect('customer_dashboard')

    return render(request, 'travel/login.html', {
        'identifier': identifier,
        'remember_me': remember_me,
        'next_url': next_url,
    })


def forgot_password(request):
    """Verify customer email + mobile and allow secure password reset."""
    step = 'verify'
    email = ''
    mobile = ''

    if request.method == 'POST':
        action = request.POST.get('action', 'verify')
        email = request.POST.get('email', '').strip().lower()
        mobile = request.POST.get('mobile', '').strip()
        norm_mobile = normalize_mobile(mobile)

        profile = CustomerProfile.objects.select_related('user').filter(
            email__iexact=email,
            mobile=norm_mobile,
        ).first()

        if action == 'verify':
            if not profile:
                messages.error(request, 'No customer account matched that email address and mobile number.')
            else:
                request.session['pwd_reset_customer_id'] = profile.id
                step = 'reset'
                messages.info(request, 'Account verified. Please set your new password below.')
        elif action == 'reset':
            reset_id = request.session.get('pwd_reset_customer_id')
            new_password = request.POST.get('new_password', '')
            confirm_password = request.POST.get('confirm_password', '')
            profile = CustomerProfile.objects.select_related('user').filter(pk=reset_id).first() if reset_id else None

            if not profile:
                messages.error(request, 'Your verification session expired. Please verify your details again.')
                step = 'verify'
            elif len(new_password) < 8:
                messages.error(request, 'New password must be at least 8 characters long.')
                step = 'reset'
                email = profile.email
                mobile = profile.mobile
            elif new_password != confirm_password:
                messages.error(request, 'Passwords do not match.')
                step = 'reset'
                email = profile.email
                mobile = profile.mobile
            else:
                profile.user.set_password(new_password)
                profile.user.save()
                request.session.pop('pwd_reset_customer_id', None)
                messages.success(request, 'Password updated successfully! You can now sign in with your new password.')
                return redirect('customer_login')

    return render(request, 'travel/forgot_password.html', {
        'step': step,
        'email': email,
        'mobile': mobile,
    })


def customer_logout(request):
    logout(request)
    messages.success(request, 'You have been signed out safely.')
    return redirect('customer_login')


@customer_required
def customer_dashboard(request):
    profile = request.user.customer_profile
    active_tab = request.GET.get('tab', 'overview').strip()
    highlight_booking = request.GET.get('highlight', '').strip()

    if request.method == 'POST':
        action = request.POST.get('action', '')

        if action == 'update_profile':
            active_tab = 'profile'
            full_name = request.POST.get('full_name', '').strip()
            email = request.POST.get('email', '').strip().lower()
            raw_mobile = request.POST.get('mobile', '').strip()
            city = request.POST.get('city', '').strip()
            country = request.POST.get('country', '').strip()
            address = request.POST.get('address', '').strip()

            errors = []
            if len(full_name) < 2:
                errors.append('Full name must be at least 2 characters.')
            try:
                validate_email(email)
            except ValidationError:
                errors.append('Please enter a valid email address.')
            if not is_valid_mobile(raw_mobile):
                errors.append('Please enter a valid mobile number.')
            norm_mobile = normalize_mobile(raw_mobile)

            if not errors:
                if (
                    CustomerProfile.objects.filter(email__iexact=email).exclude(pk=profile.pk).exists()
                    or User.objects.filter(email__iexact=email).exclude(pk=request.user.pk).exists()
                ):
                    errors.append('That email address is already used by another account.')
                if CustomerProfile.objects.filter(mobile=norm_mobile).exclude(pk=profile.pk).exists():
                    errors.append('That mobile number is already used by another account.')

            if errors:
                for err in errors:
                    messages.error(request, err)
            else:
                profile.full_name = full_name
                profile.email = email
                profile.mobile = norm_mobile
                profile.city = city
                profile.country = country or 'India'
                profile.address = address
                profile.save()

                name_parts = full_name.split(None, 1)
                request.user.first_name = name_parts[0]
                request.user.last_name = name_parts[1] if len(name_parts) > 1 else ''
                request.user.email = email
                request.user.username = email
                request.user.save()

                messages.success(request, 'Your profile details have been updated.')
                return redirect('/dashboard/?tab=profile')

        elif action == 'submit_query':
            active_tab = 'queries'
            subject = request.POST.get('subject', '').strip()
            description = request.POST.get('description', '').strip()
            pkg_id = request.POST.get('package_id', '').strip()

            if len(subject) < 3 or len(description) < 10:
                messages.error(request, 'Please provide a query subject and description (at least 10 characters).')
            else:
                pkg = TravelPackage.objects.filter(pk=pkg_id).first() if pkg_id else None
                qry = CustomerQuery.objects.create(
                    customer=profile,
                    package=pkg,
                    subject=subject,
                    description=description,
                    status='New',
                )
                messages.success(request, f'Query {qry.query_code} submitted! Our team will reply soon.')
                return redirect('/dashboard/?tab=queries')

        elif action == 'change_password':
            active_tab = 'security'
            current_pw = request.POST.get('current_password', '')
            new_pw = request.POST.get('new_password', '')
            confirm_pw = request.POST.get('confirm_password', '')

            if not request.user.check_password(current_pw):
                messages.error(request, 'Your current password is incorrect.')
            elif len(new_pw) < 8:
                messages.error(request, 'New password must be at least 8 characters long.')
            elif new_pw != confirm_pw:
                messages.error(request, 'New password and confirmation do not match.')
            else:
                request.user.set_password(new_pw)
                request.user.save()
                update_session_auth_hash(request, request.user)
                messages.success(request, 'Your password has been updated securely.')
                return redirect('/dashboard/?tab=security')

    status_filter = request.GET.get('status', 'all').strip()
    bookings_qs = profile.bookings.select_related('package', 'package__destination', 'applied_offer')
    if status_filter != 'all':
        bookings_qs = bookings_qs.filter(booking_status=status_filter)

    all_bookings = profile.bookings.select_related('package', 'package__destination')
    queries = profile.queries.select_related('package').all()
    applied_offers = profile.applied_offers.select_related('offer', 'booking').all()
    active_offers = _active_offers_qs()
    all_packages = TravelPackage.objects.filter(is_active=True).order_by('title')

    selected_booking = None
    if highlight_booking:
        selected_booking = profile.bookings.select_related(
            'package', 'package__destination', 'applied_offer'
        ).filter(booking_id=highlight_booking).first()

    stats = {
        'total_bookings': all_bookings.count(),
        'confirmed_bookings': all_bookings.filter(booking_status='Confirmed').count(),
        'pending_bookings': all_bookings.filter(booking_status='Pending').count(),
        'total_queries': queries.count(),
        'applied_coupons': applied_offers.count(),
    }

    return render(request, 'travel/customer_dashboard.html', {
        'profile': profile,
        'active_tab': active_tab,
        'stats': stats,
        'bookings': bookings_qs,
        'status_filter': status_filter,
        'queries': queries,
        'applied_offers': applied_offers,
        'active_offers': active_offers,
        'all_packages': all_packages,
        'selected_booking': selected_booking,
    })


@customer_required
def customer_booking_detail(request, booking_id):
    profile = request.user.customer_profile
    booking = get_object_or_404(
        Booking.objects.select_related('package', 'package__destination', 'applied_offer'),
        booking_id=booking_id,
        customer=profile,
    )
    payment = getattr(booking, 'payment', None)
    return render(request, 'travel/customer_booking_detail.html', {
        'profile': profile,
        'booking': booking,
        'payment': payment,
    })


@customer_required
@require_POST
def customer_cancel_booking(request, booking_id):
    profile = request.user.customer_profile
    booking = get_object_or_404(Booking, booking_id=booking_id, customer=profile)
    if booking.booking_status in ('Completed', 'Cancelled'):
        messages.warning(request, f'Booking {booking.booking_id} is already {booking.booking_status}.')
    else:
        with transaction.atomic():
            booking.booking_status = 'Cancelled'
            if booking.payment_status == 'Paid':
                booking.payment_status = 'Refunded'
                if hasattr(booking, 'payment'):
                    booking.payment.status = 'Refunded'
                    booking.payment.save(update_fields=['status'])
            booking.save()
            if hasattr(booking, 'applied_offer_record'):
                booking.applied_offer_record.status = 'Reversed'
                booking.applied_offer_record.save(update_fields=['status'])
            booking.package.available_slots += booking.travellers
            booking.package.save(update_fields=['available_slots'])
        messages.success(request, f'Booking {booking.booking_id} has been cancelled.')
    return redirect('/dashboard/?tab=bookings')


@customer_required
@require_POST
def customer_pay_booking(request, booking_id):
    profile = request.user.customer_profile
    booking = get_object_or_404(Booking, booking_id=booking_id, customer=profile)
    if booking.booking_status == 'Cancelled':
        messages.error(request, 'Cancelled bookings cannot be paid.')
    elif booking.payment_status == 'Paid':
        messages.info(request, f'Payment for {booking.booking_id} is already completed.')
    else:
        method = request.POST.get('payment_method', 'UPI')
        with transaction.atomic():
            booking.payment_status = 'Paid'
            booking.save(update_fields=['payment_status', 'updated_at'])
            payment, _ = Payment.objects.get_or_create(
                booking=booking,
                defaults={'amount': booking.final_amount, 'payment_method': method},
            )
            payment.payment_method = method
            payment.amount = booking.final_amount
            payment.status = 'Paid'
            payment.paid_at = timezone.now()
            payment.save()
        messages.success(request, f'Payment confirmed for {booking.booking_id}! Transaction ID: {payment.transaction_id}')
    return redirect(f'/dashboard/bookings/{booking.booking_id}/')
