from django.contrib import admin
from .models import (
    AdminProfile,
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

admin.site.register(CustomerProfile)
admin.site.register(AdminProfile)
admin.site.register(Destination)
admin.site.register(TravelPackage)
admin.site.register(Offer)
admin.site.register(Booking)
admin.site.register(Payment)
admin.site.register(AppliedOffer)
admin.site.register(CustomerQuery)
admin.site.register(ContactMessage)
