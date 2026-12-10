import re
from functools import wraps

from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import redirect


ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.gif'}
MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


def normalize_mobile(raw_mobile):
    """Strip spaces/dashes/leading +91 formatting while keeping clean digits."""
    digits = re.sub(r'\D', '', raw_mobile or '')
    if len(digits) == 12 and digits.startswith('91'):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith('0'):
        digits = digits[1:]
    return digits


def is_valid_mobile(raw_mobile):
    digits = re.sub(r'\D', '', raw_mobile or '')
    return 10 <= len(digits) <= 15


def validate_uploaded_image(uploaded_file):
    """Validate uploaded image extension and file size without requiring Pillow."""
    if not uploaded_file:
        return True, None
    name = (uploaded_file.name or '').lower()
    ext = '.' + name.rsplit('.', 1)[-1] if '.' in name else ''
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        return False, 'Please upload a valid image file (JPG, JPEG, PNG, WEBP, or GIF).'
    if uploaded_file.size > MAX_IMAGE_SIZE_BYTES:
        return False, 'Image file size must be 5 MB or less.'
    return True, None


def paginate_queryset(request, queryset, per_page=10):
    """Paginate any queryset and return (page_obj, query_string_without_page)."""
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    query_params = request.GET.copy()
    if 'page' in query_params:
        del query_params['page']
    base_qs = query_params.urlencode()
    return page_obj, base_qs


def customer_required(view_func):
    """Allow only authenticated active customers with a CustomerProfile."""

    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.info(request, 'Please sign in to access your customer dashboard.')
            return redirect(f"/login/?next={request.get_full_path()}")

        profile = getattr(request.user, 'customer_profile', None)
        if profile is None:
            if request.user.is_staff:
                messages.info(request, 'You are signed in as an administrator.')
                return redirect('admin_dashboard')
            messages.error(request, 'Customer profile not found. Please register as a customer.')
            return redirect('customer_register')

        if not request.user.is_active or not profile.is_active:
            from django.contrib.auth import logout
            logout(request)
            messages.error(request, 'Your customer account has been deactivated. Please contact support.')
            return redirect('customer_login')

        return view_func(request, *args, **kwargs)

    return _wrapped


def admin_required(view_func):
    """Allow only authenticated active staff/admin users."""

    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.info(request, 'Please sign in to access the Admin Panel.')
            return redirect(f"/admin-panel/login/?next={request.get_full_path()}")

        if not request.user.is_staff or not request.user.is_active:
            messages.error(request, 'Access denied. Administrator credentials are required.')
            return redirect('admin_login')

        return view_func(request, *args, **kwargs)

    return _wrapped
