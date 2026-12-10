from django.urls import path
from django.views.generic import RedirectView

from . import admin_views, views

urlpatterns = [
    # Public Travel Website Pages
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('destinations/', views.destinations, name='destinations'),
    path('destinations/<slug:slug>/', views.destination_detail, name='destination_detail'),
    path('packages/', views.packages, name='packages'),
    path('packages/domestic/', views.domestic_packages, name='domestic_packages'),
    path('packages/international/', views.international_packages, name='international_packages'),
    path('packages/<slug:slug>/', views.package_detail, name='package_detail'),
    path('offers/', views.offers_page, name='offers'),
    path('contact/', views.contact, name='contact'),

    # Booking & Coupon API
    path('book/', views.booking_page, name='booking'),
    path('book/<slug:slug>/', views.booking_page, name='book_package'),
    path('api/validate-coupon/', views.apply_coupon_api, name='validate_coupon_api'),

    # Customer Authentication & Dashboard
    path('register/', views.customer_register, name='customer_register'),
    path('login/', views.customer_login, name='customer_login'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('logout/', views.customer_logout, name='customer_logout'),
    path('dashboard/', views.customer_dashboard, name='customer_dashboard'),
    path('dashboard/bookings/<str:booking_id>/', views.customer_booking_detail, name='customer_booking_detail'),
    path('dashboard/bookings/<str:booking_id>/cancel/', views.customer_cancel_booking, name='customer_cancel_booking'),
    path('dashboard/bookings/<str:booking_id>/pay/', views.customer_pay_booking, name='customer_pay_booking'),

    # Convenience Admin Redirects
    path('admin/', RedirectView.as_view(pattern_name='admin_dashboard', permanent=False)),
    path('admin-login/', RedirectView.as_view(pattern_name='admin_login', permanent=False)),

    # Separate Admin Panel Routes
    path('admin-panel/login/', admin_views.admin_login, name='admin_login'),
    path('admin-panel/logout/', admin_views.admin_logout, name='admin_logout'),
    path('admin-panel/', admin_views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/analytics/', admin_views.admin_analytics, name='admin_analytics'),

    # Customer Management
    path('admin-panel/customers/', admin_views.admin_customers, name='admin_customers'),
    path('admin-panel/customers/<int:customer_id>/', admin_views.admin_customer_detail, name='admin_customer_detail'),
    path('admin-panel/customers/<int:customer_id>/toggle/', admin_views.admin_customer_toggle, name='admin_customer_toggle'),
    path('admin-panel/customers/<int:customer_id>/delete/', admin_views.admin_customer_delete, name='admin_customer_delete'),

    # Booking Management
    path('admin-panel/bookings/', admin_views.admin_bookings, name='admin_bookings'),
    path('admin-panel/bookings/pending/', admin_views.admin_bookings, {'status_preset': 'Pending'}, name='admin_bookings_pending'),
    path('admin-panel/bookings/confirmed/', admin_views.admin_bookings, {'status_preset': 'Confirmed'}, name='admin_bookings_confirmed'),
    path('admin-panel/bookings/cancelled/', admin_views.admin_bookings, {'status_preset': 'Cancelled'}, name='admin_bookings_cancelled'),
    path('admin-panel/bookings/<str:booking_id>/update/', admin_views.admin_booking_update, name='admin_booking_update'),

    # Communication (Queries & Contact Messages)
    path('admin-panel/queries/', admin_views.admin_queries, name='admin_queries'),
    path('admin-panel/queries/<int:query_id>/reply/', admin_views.admin_query_reply, name='admin_query_reply'),
    path('admin-panel/contacts/', admin_views.admin_contacts, name='admin_contacts'),
    path('admin-panel/contacts/<int:contact_id>/action/', admin_views.admin_contact_action, name='admin_contact_action'),

    # Offers & Applied Offers
    path('admin-panel/offers/', admin_views.admin_offers, name='admin_offers'),
    path('admin-panel/offers/<int:offer_id>/toggle/', admin_views.admin_offer_toggle, name='admin_offer_toggle'),
    path('admin-panel/offers/<int:offer_id>/delete/', admin_views.admin_offer_delete, name='admin_offer_delete'),
    path('admin-panel/applied-offers/', admin_views.admin_applied_offers, name='admin_applied_offers'),

    # Travel Management (Packages & Destinations)
    path('admin-panel/packages/', admin_views.admin_packages, name='admin_packages'),
    path('admin-panel/packages/add/', admin_views.admin_package_form, name='admin_package_add'),
    path('admin-panel/packages/<int:package_id>/edit/', admin_views.admin_package_form, name='admin_package_edit'),
    path('admin-panel/packages/<int:package_id>/toggle/', admin_views.admin_package_toggle, name='admin_package_toggle'),
    path('admin-panel/packages/<int:package_id>/delete/', admin_views.admin_package_delete, name='admin_package_delete'),
    path('admin-panel/destinations/', admin_views.admin_destinations, name='admin_destinations'),
    path('admin-panel/destinations/<int:dest_id>/toggle/', admin_views.admin_destination_toggle, name='admin_destination_toggle'),
    path('admin-panel/destinations/<int:dest_id>/delete/', admin_views.admin_destination_delete, name='admin_destination_delete'),

    # Admin Settings
    path('admin-panel/profile/', admin_views.admin_profile, name='admin_profile'),
    path('admin-panel/change-password/', admin_views.admin_change_password, name='admin_change_password'),
]
