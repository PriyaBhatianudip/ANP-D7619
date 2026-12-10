from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import (
    AppliedOffer,
    Booking,
    ContactMessage,
    CustomerProfile,
    CustomerQuery,
    Destination,
    Offer,
    TravelPackage,
)


class TravelExplorerFullStackTests(TestCase):
    def setUp(self):
        call_command('seed_data')
        self.client = Client()
        self.admin_user = User.objects.get(username='admin')
        self.customer_profile = CustomerProfile.objects.first()
        self.customer_user = self.customer_profile.user

    def test_public_pages_render_and_use_separate_css(self):
        page_css_map = [
            ('/', 'css/home.css'),
            ('/about/', 'css/about.css'),
            ('/destinations/', 'css/destinations.css'),
            ('/destinations/manali/', 'css/destination_detail.css'),
            ('/packages/', 'css/packages.css'),
            ('/packages/domestic/', 'css/domestic_packages.css'),
            ('/packages/international/', 'css/international_packages.css'),
            ('/packages/goa-holiday/', 'css/package_detail.css'),
            ('/offers/', 'css/offers.css'),
            ('/contact/', 'css/contact.css'),
            ('/book/goa-holiday/', 'css/booking.css'),
            ('/login/', 'css/login.css'),
            ('/register/', 'css/register.css'),
            ('/forgot-password/', 'css/forgot_password.css'),
            ('/admin-panel/login/', 'css/admin_login.css'),
        ]
        for url, expected_css in page_css_map:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f"Failed GET {url}")
            self.assertContains(resp, expected_css, msg_prefix=f"Missing {expected_css} on {url}")

    def test_domestic_and_international_package_filtering(self):
        dom_resp = self.client.get(reverse('domestic_packages'))
        self.assertContains(dom_resp, 'Manali Adventure')
        self.assertNotContains(dom_resp, 'Bali Island Paradise')

        intl_resp = self.client.get(reverse('international_packages'))
        self.assertContains(intl_resp, 'Bali Island Paradise')
        self.assertNotContains(intl_resp, 'Manali Adventure')

    def test_contact_form_persists_to_database(self):
        resp = self.client.post(reverse('contact'), {
            'name': 'Ananya Gupta',
            'email': 'ananya@example.com',
            'phone': '9988776655',
            'subject': 'Travel Package',
            'message': 'Looking for a 5-day family itinerary for Munnar.',
        })
        self.assertRedirects(resp, reverse('contact'))
        self.assertTrue(ContactMessage.objects.filter(email='ananya@example.com').exists())

    def test_customer_registration_validation_and_duplicate_check(self):
        # Duplicate email blocked
        resp = self.client.post(reverse('customer_register'), {
            'full_name': 'Duplicate User',
            'email': self.customer_profile.email,
            'mobile': '9111222333',
            'password': 'Password@123',
            'confirm_password': 'Password@123',
            'terms': 'on',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'already exists')

        # Valid registration redirects to dashboard
        resp_ok = self.client.post(reverse('customer_register'), {
            'full_name': 'Vikram Nair',
            'email': 'vikram.nair@example.com',
            'mobile': '9888777666',
            'password': 'Password@123',
            'confirm_password': 'Password@123',
            'terms': 'on',
        })
        self.assertRedirects(resp_ok, reverse('customer_dashboard'))
        self.assertTrue(CustomerProfile.objects.filter(email='vikram.nair@example.com').exists())

    def test_customer_login_by_mobile_and_dashboard_isolation(self):
        # Create second customer
        u2 = User.objects.create_user(username='other@example.com', email='other@example.com', password='Password@123')
        c2 = CustomerProfile.objects.create(
            user=u2, full_name='Other User', email='other@example.com', mobile='9000111222'
        )
        pkg = TravelPackage.objects.first()
        other_booking = Booking.objects.create(
            customer=c2, package=pkg, travel_date=timezone.localdate() + timedelta(days=20),
            travellers=1, contact_name=c2.full_name, contact_email=c2.email, contact_mobile=c2.mobile,
            price_per_person=pkg.price_per_person, original_amount=pkg.price_per_person,
            final_amount=pkg.price_per_person,
        )

        # Login first customer using mobile number
        resp = self.client.post(reverse('customer_login'), {
            'identifier': self.customer_profile.mobile,
            'password': 'Customer@123',
            'remember_me': 'on',
        })
        self.assertRedirects(resp, reverse('customer_dashboard'))

        dash = self.client.get(reverse('customer_dashboard'))
        self.assertEqual(dash.status_code, 200)
        self.assertContains(dash, 'css/customer_dashboard.css')

        # Cannot access another customer's booking
        forbidden = self.client.get(reverse('customer_booking_detail', args=[other_booking.booking_id]))
        self.assertEqual(forbidden.status_code, 404)

    def test_booking_with_coupon_creates_booking_payment_and_applied_offer(self):
        self.client.force_login(self.customer_user)
        pkg = TravelPackage.objects.get(slug='manali-adventure')
        resp = self.client.post(reverse('book_package', args=[pkg.slug]), {
            'package_id': pkg.id,
            'travel_date': (timezone.localdate() + timedelta(days=30)).isoformat(),
            'travellers': 2,
            'contact_name': self.customer_profile.full_name,
            'contact_email': self.customer_profile.email,
            'contact_mobile': self.customer_profile.mobile,
            'coupon_code': 'WELCOME15',
            'payment_method': 'UPI',
            'pay_now': 'now',
            'special_requests': 'Window view room',
        })
        self.assertEqual(resp.status_code, 302)
        latest = Booking.objects.order_by('-id').first()
        self.assertEqual(latest.original_amount, Decimal('24000.00'))
        self.assertEqual(latest.discount_amount, Decimal('3600.00'))
        self.assertEqual(latest.final_amount, Decimal('20400.00'))
        self.assertEqual(latest.payment_status, 'Paid')
        self.assertTrue(AppliedOffer.objects.filter(booking=latest, coupon_code='WELCOME15').exists())

    def test_customer_cannot_access_admin_panel(self):
        self.client.force_login(self.customer_user)
        resp = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/admin-panel/login/', resp['Location'])

    def test_admin_panel_pages_and_management_actions(self):
        self.client.force_login(self.admin_user)
        admin_pages = [
            (reverse('admin_dashboard'), 'css/admin_dashboard.css'),
            (reverse('admin_analytics'), 'css/admin_analytics.css'),
            (reverse('admin_customers'), 'css/admin_customers.css'),
            (reverse('admin_customer_detail', args=[self.customer_profile.id]), 'css/admin_customer_detail.css'),
            (reverse('admin_bookings'), 'css/admin_bookings.css'),
            (reverse('admin_bookings_pending'), 'css/admin_bookings.css'),
            (reverse('admin_queries'), 'css/admin_queries.css'),
            (reverse('admin_contacts'), 'css/admin_contacts.css'),
            (reverse('admin_offers'), 'css/admin_offers.css'),
            (reverse('admin_applied_offers'), 'css/admin_applied_offers.css'),
            (reverse('admin_packages'), 'css/admin_packages.css'),
            (reverse('admin_package_add'), 'css/admin_package_form.css'),
            (reverse('admin_destinations'), 'css/admin_destinations.css'),
            (reverse('admin_profile'), 'css/admin_profile.css'),
            (reverse('admin_change_password'), 'css/admin_change_password.css'),
        ]
        for url, css in admin_pages:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f"Admin page failed: {url}")
            self.assertContains(resp, css)

        # Admin updates booking status
        booking = Booking.objects.first()
        self.client.post(reverse('admin_booking_update', args=[booking.booking_id]), {
            'booking_status': 'Processing',
            'payment_status': 'Paid',
        })
        booking.refresh_from_db()
        self.assertEqual(booking.booking_status, 'Processing')

        # Admin replies to customer query
        qry = CustomerQuery.objects.first()
        self.client.post(reverse('admin_query_reply', args=[qry.id]), {
            'admin_reply': 'Confirmed and scheduled.',
            'status': 'Closed',
        })
        qry.refresh_from_db()
        self.assertEqual(qry.status, 'Closed')

        # Admin creates an offer
        self.client.post(reverse('admin_offers'), {
            'title': 'Monsoon Special',
            'coupon_code': 'MONSOON20',
            'discount_type': 'percentage',
            'discount_value': '20',
            'min_booking_amount': '10000',
            'start_date': timezone.localdate().isoformat(),
            'expiry_date': (timezone.localdate() + timedelta(days=30)).isoformat(),
            'is_active': 'on',
        })
        self.assertTrue(Offer.objects.filter(coupon_code='MONSOON20').exists())
