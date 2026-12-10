import uuid
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class CustomerProfile(models.Model):
    """Customer account profile linked 1-to-1 with a Django User."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='customer_profile',
    )
    full_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    mobile = models.CharField(max_length=20, unique=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default='India', blank=True)
    accepted_terms = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.full_name} ({self.email})"

    @property
    def customer_code(self):
        return f"CUST-{self.id:04d}" if self.id else "CUST-NEW"


class AdminProfile(models.Model):
    """Admin / staff profile linked 1-to-1 with a staff User."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='admin_profile',
    )
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True)
    designation = models.CharField(max_length=100, default='Travel Administrator')
    bio = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.full_name} ({self.designation})"


class Destination(models.Model):
    """Travel destination (Domestic or International)."""

    SCOPE_CHOICES = [
        ('domestic', 'Domestic'),
        ('international', 'International'),
    ]

    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    location_label = models.CharField(max_length=120)
    country = models.CharField(max_length=100, default='India')
    scope = models.CharField(max_length=20, choices=SCOPE_CHOICES, default='domestic')
    category = models.CharField(
        max_length=100,
        default='nature',
        help_text='Space-separated tags such as: mountains nature beaches heritage luxury',
    )
    tagline = models.CharField(max_length=120, default='DISCOVER & EXPLORE')
    short_description = models.TextField()
    full_description = models.TextField(blank=True)
    best_time_to_visit = models.CharField(max_length=120, blank=True)
    highlights = models.TextField(blank=True, help_text='One highlight per line')
    image = models.FileField(upload_to='destinations/', blank=True, null=True)
    image_url = models.URLField(max_length=500, blank=True)
    is_featured = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name) or 'destination'
            slug = base_slug
            counter = 1
            while Destination.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.get_scope_display()})"

    @property
    def get_image_url(self):
        if self.image:
            return self.image.url
        if self.image_url:
            return self.image_url
        return 'https://images.unsplash.com/photo-1470770841072-f978cf4d019e?auto=format&fit=crop&w=1000&q=85'

    @property
    def highlights_list(self):
        return [line.strip() for line in self.highlights.splitlines() if line.strip()]

    @property
    def active_packages_count(self):
        return self.packages.filter(is_active=True).count()


class TravelPackage(models.Model):
    """Curated travel package linked to a Destination."""

    TYPE_CHOICES = [
        ('domestic', 'Domestic'),
        ('international', 'International'),
    ]

    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    destination = models.ForeignKey(
        Destination,
        on_delete=models.CASCADE,
        related_name='packages',
    )
    package_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='domestic')
    category = models.CharField(max_length=60, default='ADVENTURE')
    location_text = models.CharField(max_length=150)
    duration_days = models.PositiveIntegerField(default=4)
    duration_nights = models.PositiveIntegerField(default=3)
    price_per_person = models.DecimalField(max_digits=10, decimal_places=2)
    short_description = models.TextField()
    full_description = models.TextField(blank=True)
    highlights = models.TextField(blank=True, help_text='One feature per line, e.g. Hotel Stay')
    inclusions = models.TextField(blank=True, help_text='One inclusion per line')
    exclusions = models.TextField(blank=True, help_text='One exclusion per line')
    itinerary = models.TextField(
        blank=True,
        help_text='One day per line formatted as: Day 1: Title | Description',
    )
    image = models.FileField(upload_to='packages/', blank=True, null=True)
    image_url = models.URLField(max_length=500, blank=True)
    available_slots = models.PositiveIntegerField(default=25)
    is_popular = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_popular', '-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title) or 'package'
            slug = base_slug
            counter = 1
            while TravelPackage.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        if not self.location_text and self.destination:
            self.location_text = self.destination.location_label
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.get_package_type_display()})"

    @property
    def duration_label(self):
        return f"{self.duration_days} DAYS / {self.duration_nights} NIGHTS"

    @property
    def get_image_url(self):
        if self.image:
            return self.image.url
        if self.image_url:
            return self.image_url
        return self.destination.get_image_url if self.destination else ''

    @property
    def highlights_list(self):
        items = [line.strip() for line in self.highlights.splitlines() if line.strip()]
        return items or ['Hotel Stay', 'Sightseeing', 'Travel Assistance']

    @property
    def inclusions_list(self):
        return [line.strip() for line in self.inclusions.splitlines() if line.strip()]

    @property
    def exclusions_list(self):
        return [line.strip() for line in self.exclusions.splitlines() if line.strip()]

    @property
    def itinerary_items(self):
        items = []
        for idx, raw_line in enumerate(self.itinerary.splitlines(), start=1):
            line = raw_line.strip()
            if not line:
                continue
            if '|' in line:
                left, desc = line.split('|', 1)
                if ':' in left:
                    day_label, title = left.split(':', 1)
                else:
                    day_label, title = f"Day {idx}", left
                items.append({
                    'day': day_label.strip(),
                    'title': title.strip(),
                    'description': desc.strip(),
                })
            elif ':' in line:
                day_label, title = line.split(':', 1)
                items.append({
                    'day': day_label.strip(),
                    'title': title.strip(),
                    'description': '',
                })
            else:
                items.append({
                    'day': f"Day {idx}",
                    'title': line,
                    'description': '',
                })
        return items


class Offer(models.Model):
    """Promotional discount offer and coupon code."""

    DISCOUNT_TYPE_CHOICES = [
        ('percentage', 'Percentage (%)'),
        ('fixed', 'Fixed Discount (₹)'),
    ]

    title = models.CharField(max_length=150)
    coupon_code = models.CharField(max_length=40, unique=True)
    description = models.TextField(blank=True)
    discount_type = models.CharField(max_length=20, choices=DISCOUNT_TYPE_CHOICES, default='percentage')
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    min_booking_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    max_discount_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    start_date = models.DateField()
    expiry_date = models.DateField()
    terms_conditions = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        self.coupon_code = self.coupon_code.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} [{self.coupon_code}]"

    @property
    def is_live(self):
        today = timezone.localdate()
        return self.is_active and self.start_date <= today <= self.expiry_date

    @property
    def discount_badge(self):
        if self.discount_type == 'percentage':
            val = int(self.discount_value) if self.discount_value == int(self.discount_value) else self.discount_value
            return f"{val}% OFF"
        val = int(self.discount_value) if self.discount_value == int(self.discount_value) else self.discount_value
        return f"₹{val:,} OFF"

    def calculate_discount(self, booking_amount):
        """Return (discount_decimal, error_message_or_None) for a given booking amount."""
        today = timezone.localdate()
        amount = Decimal(booking_amount)

        if not self.is_active:
            return Decimal('0.00'), 'This offer is currently inactive.'
        if today < self.start_date:
            return Decimal('0.00'), f'This offer begins on {self.start_date.strftime("%d %b %Y")}.'
        if today > self.expiry_date:
            return Decimal('0.00'), 'This coupon code has expired.'
        if amount < self.min_booking_amount:
            return (
                Decimal('0.00'),
                f'Minimum booking amount of ₹{self.min_booking_amount:,.0f} is required for this coupon.',
            )

        if self.discount_type == 'percentage':
            discount = (amount * self.discount_value) / Decimal('100')
            if self.max_discount_amount is not None and discount > self.max_discount_amount:
                discount = self.max_discount_amount
        else:
            discount = self.discount_value

        if discount > amount:
            discount = amount

        return discount.quantize(Decimal('0.01')), None


class Booking(models.Model):
    """Customer travel booking linked to a CustomerProfile, TravelPackage, and optional Offer."""

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Confirmed', 'Confirmed'),
        ('Processing', 'Processing'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Paid', 'Paid'),
        ('Failed', 'Failed'),
        ('Refunded', 'Refunded'),
    ]

    booking_id = models.CharField(max_length=24, unique=True, editable=False)
    customer = models.ForeignKey(
        CustomerProfile,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    package = models.ForeignKey(
        TravelPackage,
        on_delete=models.PROTECT,
        related_name='bookings',
    )
    travel_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)
    travellers = models.PositiveIntegerField(default=1)
    contact_name = models.CharField(max_length=150)
    contact_email = models.EmailField()
    contact_mobile = models.CharField(max_length=20)
    special_requests = models.TextField(blank=True)

    price_per_person = models.DecimalField(max_digits=10, decimal_places=2)
    original_amount = models.DecimalField(max_digits=12, decimal_places=2)
    applied_offer = models.ForeignKey(
        Offer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='bookings',
    )
    coupon_code = models.CharField(max_length=40, blank=True)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    final_amount = models.DecimalField(max_digits=12, decimal_places=2)

    booking_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='Pending')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.booking_id:
            year = timezone.localdate().year
            prefix = f"TRV-{year}-"
            last = Booking.objects.filter(booking_id__startswith=prefix).order_by('-id').first()
            next_num = 1001
            if last:
                try:
                    next_num = int(last.booking_id.split('-')[-1]) + 1
                except (ValueError, IndexError):
                    next_num = (last.id or 0) + 1001
            candidate = f"{prefix}{next_num}"
            while Booking.objects.filter(booking_id=candidate).exists():
                next_num += 1
                candidate = f"{prefix}{next_num}"
            self.booking_id = candidate

        if self.travel_date and self.package and not self.return_date:
            self.return_date = self.travel_date + timedelta(days=max(0, self.package.duration_days - 1))
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.booking_id} - {self.customer.full_name} ({self.package.title})"


class Payment(models.Model):
    """Payment record associated with a Booking."""

    METHOD_CHOICES = [
        ('UPI', 'UPI'),
        ('Card', 'Credit / Debit Card'),
        ('NetBanking', 'Net Banking'),
        ('PayAtOffice', 'Pay Later / At Office'),
    ]

    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        related_name='payment',
    )
    transaction_id = models.CharField(max_length=50, unique=True, editable=False)
    payment_method = models.CharField(max_length=30, choices=METHOD_CHOICES, default='UPI')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=Booking.PAYMENT_STATUS_CHOICES,
        default='Pending',
    )
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.transaction_id:
            self.transaction_id = f"TXN-{uuid.uuid4().hex[:10].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.transaction_id} ({self.status})"


class AppliedOffer(models.Model):
    """Audit record linking an Offer coupon used in a customer Booking."""

    STATUS_CHOICES = [
        ('Applied', 'Applied'),
        ('Reversed', 'Reversed'),
    ]

    customer = models.ForeignKey(
        CustomerProfile,
        on_delete=models.CASCADE,
        related_name='applied_offers',
    )
    offer = models.ForeignKey(
        Offer,
        on_delete=models.CASCADE,
        related_name='applications',
    )
    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        related_name='applied_offer_record',
    )
    coupon_code = models.CharField(max_length=40)
    offer_name = models.CharField(max_length=150)
    original_amount = models.DecimalField(max_digits=12, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2)
    final_amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Applied')
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-applied_at']

    def __str__(self):
        return f"{self.coupon_code} -> {self.booking.booking_id}"


class CustomerQuery(models.Model):
    """Support / travel query submitted by a registered customer."""

    STATUS_CHOICES = [
        ('New', 'New'),
        ('In Progress', 'In Progress'),
        ('Resolved', 'Resolved'),
        ('Closed', 'Closed'),
    ]

    query_code = models.CharField(max_length=24, unique=True, editable=False)
    customer = models.ForeignKey(
        CustomerProfile,
        on_delete=models.CASCADE,
        related_name='queries',
    )
    package = models.ForeignKey(
        TravelPackage,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='queries',
    )
    subject = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='New')
    admin_reply = models.TextField(blank=True)
    replied_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='replied_queries',
    )
    replied_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.query_code:
            last = CustomerQuery.objects.order_by('-id').first()
            next_num = (last.id + 1001) if last else 1001
            candidate = f"QRY-{next_num}"
            while CustomerQuery.objects.filter(query_code=candidate).exists():
                next_num += 1
                candidate = f"QRY-{next_num}"
            self.query_code = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.query_code} - {self.subject}"


class ContactMessage(models.Model):
    """Message submitted through the public Contact Us page."""

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=25, blank=True)
    subject = models.CharField(max_length=160)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    admin_reply = models.TextField(blank=True)
    replied_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='replied_contacts',
    )
    replied_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.subject}"
