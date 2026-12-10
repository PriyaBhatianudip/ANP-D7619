from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from travel.models import (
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


class Command(BaseCommand):
    help = 'Seed initial Travel Explorer destinations, packages, offers, and admin account.'

    def handle(self, *args, **options):
        today = timezone.localdate()

        # 1. Admin User & AdminProfile
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@travelexplorer.example',
                'first_name': 'Arjun',
                'last_name': 'Mehta',
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if created:
            admin_user.set_password('Admin@12345')
            admin_user.save()
        else:
            if not admin_user.is_staff:
                admin_user.is_staff = True
                admin_user.is_superuser = True
                admin_user.save()

        AdminProfile.objects.get_or_create(
            user=admin_user,
            defaults={
                'full_name': 'Arjun Mehta',
                'phone': '+91 98765 43210',
                'designation': 'Senior Travel Administrator',
                'bio': 'Managing curated domestic and international journeys at Travel Explorer.',
            },
        )

        # 2. Destinations (preserving existing 5 domestic + adding 4 international)
        destinations_data = [
            {
                'name': 'Manali',
                'slug': 'manali',
                'location_label': 'HIMACHAL PRADESH, INDIA',
                'country': 'India',
                'scope': 'domestic',
                'category': 'mountains nature',
                'tagline': 'MOUNTAINS & ADVENTURE',
                'short_description': (
                    'Experience snow-covered mountains, beautiful valleys '
                    'and thrilling mountain adventures.'
                ),
                'full_description': (
                    'Nestled in the Beas River valley of Himachal Pradesh, Manali is a timeless '
                    'Himalayan retreat known for cedar forests, alpine passes, Solang Valley '
                    'adventure sports, and tranquil mountain cafes.'
                ),
                'best_time_to_visit': 'March to June & October to February (Snow Season)',
                'highlights': (
                    'Solang Valley & Rohtang Pass\n'
                    'Hadimba Devi Temple & Old Manali\n'
                    'Beas River Rafting & Paragliding\n'
                    'Vashisht Hot Water Springs'
                ),
                'image_url': 'https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?auto=format&fit=crop&w=1200&q=85',
                'display_order': 1,
            },
            {
                'name': 'Goa',
                'slug': 'goa',
                'location_label': 'GOA, INDIA',
                'country': 'India',
                'scope': 'domestic',
                'category': 'beaches nature',
                'tagline': 'BEACHES & RELAXATION',
                'short_description': (
                    'Enjoy golden beaches, beautiful sunsets, coastal views '
                    'and relaxing holiday experiences.'
                ),
                'full_description': (
                    'Goa blends sun-kissed Arabian Sea shores, Portuguese-era architecture, '
                    'palm-fringed coves, spice plantations, and vibrant coastal hospitality.'
                ),
                'best_time_to_visit': 'November to February',
                'highlights': (
                    'Baga, Calangute & Palolem Beaches\n'
                    'Old Goa Heritage Churches & Fontainhas\n'
                    'Dudhsagar Waterfalls Excursion\n'
                    'Mandovi River Sunset Cruise'
                ),
                'image_url': 'https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=1200&q=85',
                'display_order': 2,
            },
            {
                'name': 'Jaipur',
                'slug': 'jaipur',
                'location_label': 'RAJASTHAN, INDIA',
                'country': 'India',
                'scope': 'domestic',
                'category': 'heritage',
                'tagline': 'CULTURE & HERITAGE',
                'short_description': (
                    'Explore royal palaces, historic forts, colourful markets '
                    'and rich Rajasthani culture.'
                ),
                'full_description': (
                    'Known as the Pink City, Jaipur is a living museum of Rajputana grandeur, '
                    'featuring hilltop Amber Fort, Hawa Mahal, City Palace, and bustling artisan bazaars.'
                ),
                'best_time_to_visit': 'October to March',
                'highlights': (
                    'Amber Fort & Jaigarh Fort\n'
                    'Hawa Mahal & Jantar Mantar\n'
                    'City Palace & Royal Courtyard\n'
                    'Johari & Bapu Bazaar Shopping'
                ),
                'image_url': 'https://images.unsplash.com/photo-1599661046827-dacff0c0f09a?auto=format&fit=crop&w=1200&q=85',
                'display_order': 3,
            },
            {
                'name': 'Udaipur',
                'slug': 'udaipur',
                'location_label': 'RAJASTHAN, INDIA',
                'country': 'India',
                'scope': 'domestic',
                'category': 'heritage nature',
                'tagline': 'LAKES & ROYALTY',
                'short_description': (
                    'Discover romantic lakes, stunning palaces and the '
                    'timeless charm of Rajasthan.'
                ),
                'full_description': (
                    'Set around shimmering Lake Pichola and the Aravalli Hills, Udaipur is celebrated '
                    'as the City of Lakes with white marble palaces and heritage havelis.'
                ),
                'best_time_to_visit': 'September to March',
                'highlights': (
                    'Lake Pichola Boat Ride\n'
                    'City Palace & Jag Mandir\n'
                    'Sajjangarh Monsoon Palace\n'
                    'Saheliyon-ki-Bari Gardens'
                ),
                'image_url': 'https://images.unsplash.com/photo-1595658658481-d53d3f999875?auto=format&fit=crop&w=1200&q=85',
                'display_order': 4,
            },
            {
                'name': 'Munnar',
                'slug': 'munnar',
                'location_label': 'KERALA, INDIA',
                'country': 'India',
                'scope': 'domestic',
                'category': 'nature mountains',
                'tagline': 'NATURE & HILLS',
                'short_description': (
                    'Relax among lush green tea gardens, misty hills and '
                    'beautiful natural landscapes.'
                ),
                'full_description': (
                    'High in the Western Ghats, Munnar enchants visitors with rolling emerald tea '
                    'plantations, spice-scented breezes, Eravikulam National Park, and tranquil waterfalls.'
                ),
                'best_time_to_visit': 'September to May',
                'highlights': (
                    'Endless Tea Estates & Tea Museum\n'
                    'Eravikulam National Park\n'
                    'Mattupetty Dam & Echo Point\n'
                    'Top Station Viewpoint'
                ),
                'image_url': 'https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?auto=format&fit=crop&w=1200&q=85',
                'display_order': 5,
            },
            {
                'name': 'Bali',
                'slug': 'bali',
                'location_label': 'BALI, INDONESIA',
                'country': 'Indonesia',
                'scope': 'international',
                'category': 'beaches nature',
                'tagline': 'ISLAND & WELLNESS',
                'short_description': (
                    'Discover emerald rice terraces, ancient cliffside temples, '
                    'and tranquil tropical beaches.'
                ),
                'full_description': (
                    'Bali offers a harmonious blend of spiritual temple architecture, lush Ubud rainforests, '
                    'volcanic peaks, and world-class coastal resorts.'
                ),
                'best_time_to_visit': 'April to October',
                'highlights': (
                    'Ubud Tegallalang Rice Terraces\n'
                    'Uluwatu Cliff Temple & Kecak Dance\n'
                    'Nusa Penida Island Day Trip\n'
                    'Seminyak & Canggu Sunset Shores'
                ),
                'image_url': 'https://images.unsplash.com/photo-1537996194471-e657df975ab4?auto=format&fit=crop&w=1200&q=85',
                'display_order': 6,
            },
            {
                'name': 'Swiss Alps',
                'slug': 'swiss-alps',
                'location_label': 'INTERLAKEN & ZERMATT, SWITZERLAND',
                'country': 'Switzerland',
                'scope': 'international',
                'category': 'mountains nature',
                'tagline': 'ALPINE & SCENIC RAIL',
                'short_description': (
                    'Ride panoramic mountain railways past turquoise lakes, '
                    'glaciers, and storybook alpine villages.'
                ),
                'full_description': (
                    'Experience the heart of Europe with snow-crowned Matterhorn peaks, Jungfraujoch, '
                    'scenic rail journeys, and lakeside promenades in Lucerne and Interlaken.'
                ),
                'best_time_to_visit': 'May to September & December to March',
                'highlights': (
                    'Jungfraujoch Top of Europe\n'
                    'Mount Titlis Cable Car\n'
                    'Lake Lucerne Cruise\n'
                    'Zermatt & Matterhorn Views'
                ),
                'image_url': 'https://images.unsplash.com/photo-1530122037265-a5f1f91d3b99?auto=format&fit=crop&w=1200&q=85',
                'display_order': 7,
            },
            {
                'name': 'Dubai',
                'slug': 'dubai',
                'location_label': 'DUBAI, UAE',
                'country': 'United Arab Emirates',
                'scope': 'international',
                'category': 'heritage',
                'tagline': 'SKYLINE & DESERT LUXURY',
                'short_description': (
                    'Experience futuristic architecture, golden desert safaris, '
                    'and iconic waterfront dining.'
                ),
                'full_description': (
                    'From the towering Burj Khalifa and Palm Jumeirah to traditional Al Fahidi heritage '
                    'lanes and Arabian desert dunes, Dubai is a vibrant crossroads of wonder.'
                ),
                'best_time_to_visit': 'November to March',
                'highlights': (
                    'Burj Khalifa At The Top\n'
                    'Evening Desert Safari & BBQ Dinner\n'
                    'Dubai Marina Dhow Cruise\n'
                    'Museum of the Future & Old Souks'
                ),
                'image_url': 'https://images.unsplash.com/photo-1512453979798-5ea266f8880c?auto=format&fit=crop&w=1200&q=85',
                'display_order': 8,
            },
            {
                'name': 'Maldives',
                'slug': 'maldives',
                'location_label': 'MALE ATOLL, MALDIVES',
                'country': 'Maldives',
                'scope': 'international',
                'category': 'beaches nature',
                'tagline': 'CORAL LAGOONS & VILLAS',
                'short_description': (
                    'Unwind in crystal-clear turquoise lagoons, white coral sands, '
                    'and serene overwater villas.'
                ),
                'full_description': (
                    'A paradise of over a thousand coral islands in the Indian Ocean, perfect for '
                    'snorkeling, private sunset cruises, and restorative seaside luxury.'
                ),
                'best_time_to_visit': 'November to April',
                'highlights': (
                    'Overwater Villa Stay\n'
                    'Coral Reef Snorkeling\n'
                    'Private Sandbank Picnic\n'
                    'Sunset Dolphin Cruise'
                ),
                'image_url': 'https://images.unsplash.com/photo-1514282401047-d79a71a590e8?auto=format&fit=crop&w=1200&q=85',
                'display_order': 9,
            },
        ]

        dest_map = {}
        for item in destinations_data:
            dest, _ = Destination.objects.update_or_create(
                slug=item['slug'],
                defaults=item,
            )
            dest_map[item['slug']] = dest

        # 3. Travel Packages (preserving original 3 + adding rich Domestic & International packages)
        packages_data = [
            {
                'title': 'Manali Adventure',
                'slug': 'manali-adventure',
                'destination': dest_map['manali'],
                'package_type': 'domestic',
                'category': 'ADVENTURE',
                'location_text': 'HIMACHAL PRADESH, INDIA',
                'duration_days': 4,
                'duration_nights': 3,
                'price_per_person': Decimal('12000.00'),
                'short_description': (
                    'Experience beautiful mountains, snow-covered landscapes, '
                    'peaceful valleys and exciting sightseeing in Manali.'
                ),
                'full_description': (
                    'A thoughtfully paced 4-day Himalayan adventure taking you through Manali’s cedar '
                    'groves, Solang Valley snowfields, historic temples, and vibrant riverside streets.'
                ),
                'highlights': 'Hotel Stay\nSightseeing\nTravel Assistance',
                'inclusions': (
                    '3 Nights Boutique Mountain Resort Stay\n'
                    'Daily Breakfast & Dinner\n'
                    'Private AC Cab for All Sightseeing\n'
                    'Solang Valley & Atal Tunnel Excursion\n'
                    'Dedicated Travel Assistance'
                ),
                'exclusions': (
                    'Airfare / Volvo Bus Tickets\n'
                    'Adventure Activity Tickets (Paragliding / Skiing)\n'
                    'Personal Expenses & Monument Entry Fees'
                ),
                'itinerary': (
                    'Day 1: Arrival in Manali & Mall Road Walk | Check into your mountain hotel, relax, and enjoy an evening stroll along Mall Road and Van Vihar.\n'
                    'Day 2: Solang Valley & Atal Tunnel | Head to snow-dusted Solang Valley for scenic views, ropeway rides, and optional adventure sports.\n'
                    'Day 3: Hadimba Temple & Old Manali | Explore Hadimba Devi Temple, Vashisht Hot Springs, and the charming cafes of Old Manali.\n'
                    'Day 4: Departure | Enjoy breakfast with mountain views before your return journey.'
                ),
                'image_url': 'https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?auto=format&fit=crop&w=1200&q=85',
                'is_popular': False,
                'is_featured': True,
            },
            {
                'title': 'Goa Holiday',
                'slug': 'goa-holiday',
                'destination': dest_map['goa'],
                'package_type': 'domestic',
                'category': 'BEACH HOLIDAY',
                'location_text': 'GOA, INDIA',
                'duration_days': 5,
                'duration_nights': 4,
                'price_per_person': Decimal('15000.00'),
                'short_description': (
                    'Enjoy beautiful beaches, amazing sunsets, coastal attractions '
                    'and a relaxing holiday experience in Goa.'
                ),
                'full_description': (
                    'Escape to the sunlit shores of North and South Goa with coastal stays, heritage walks, '
                    'sunset cruises, and curated beachside leisure.'
                ),
                'highlights': 'Hotel Stay\nBeach Visits\nSightseeing',
                'inclusions': (
                    '4 Nights Coastal Resort Accommodation\n'
                    'Daily Buffet Breakfast\n'
                    'North & South Goa Guided Sightseeing\n'
                    'Mandovi River Sunset Cruise\n'
                    'Airport / Station Transfers'
                ),
                'exclusions': (
                    'Flights / Train Tickets\n'
                    'Water Sports Charges\n'
                    'Meals Not Mentioned in Itinerary'
                ),
                'itinerary': (
                    'Day 1: Arrival & Coastal Check-in | Welcome drink on arrival and sunset relaxation at Calangute Beach.\n'
                    'Day 2: North Goa Forts & Beaches | Visit Fort Aguada, Sinquerim, Baga, and Anjuna Flea Market.\n'
                    'Day 3: Old Goa Heritage & Cruise | Discover Basilica of Bom Jesus, Fontainhas Latin Quarter, and an evening Mandovi cruise.\n'
                    'Day 4: South Goa Serenity | Unwind at Colva and Palolem beaches surrounded by swaying palms.\n'
                    'Day 5: Departure | Leisurely morning breakfast and transfer for your journey home.'
                ),
                'image_url': 'https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=1200&q=85',
                'is_popular': True,
                'is_featured': True,
            },
            {
                'title': 'Rajasthan Tour',
                'slug': 'rajasthan-tour',
                'destination': dest_map['jaipur'],
                'package_type': 'domestic',
                'category': 'HERITAGE TOUR',
                'location_text': 'RAJASTHAN, INDIA',
                'duration_days': 6,
                'duration_nights': 5,
                'price_per_person': Decimal('18000.00'),
                'short_description': (
                    'Explore magnificent forts, royal palaces, historic architecture '
                    'and the colourful culture of Rajasthan.'
                ),
                'full_description': (
                    'Journey through the regal heartland of India across Jaipur and Udaipur—experiencing '
                    'centuries-old forts, lakeside palaces, folk performances, and authentic Rajasthani hospitality.'
                ),
                'highlights': 'Hotel Stay\nFort Visits\nCity Tour',
                'inclusions': (
                    '5 Nights Heritage Hotel Stay\n'
                    'Daily Breakfast & Traditional Rajasthani Dinner\n'
                    'Private Chauffeur-Driven Vehicle\n'
                    'Amber Fort & City Palace Guided Tours\n'
                    'Lake Pichola Sunset Boat Ride'
                ),
                'exclusions': (
                    'Air / Rail Fares\n'
                    'Monument Camera Fees\n'
                    'Personal Shopping & Tips'
                ),
                'itinerary': (
                    'Day 1: Welcome to Jaipur | Arrive in the Pink City and explore the illuminated Birla Mandir and local bazaars.\n'
                    'Day 2: Amber Fort & Royal Landmarks | Tour Amber Fort, Jal Mahal, Hawa Mahal, and Jantar Mantar.\n'
                    'Day 3: City Palace & Cultural Evening | Visit the royal museum and enjoy folk music over dinner.\n'
                    'Day 4: Scenic Drive to Udaipur | Travel to the City of Lakes with an evening walk around Fateh Sagar.\n'
                    'Day 5: Udaipur Palaces & Lake Pichola | Explore City Palace, Jagdish Temple, and cruise Lake Pichola at sunset.\n'
                    'Day 6: Departure | Breakfast and drop-off at Udaipur airport or railway station.'
                ),
                'image_url': 'https://images.unsplash.com/photo-1599661046827-dacff0c0f09a?auto=format&fit=crop&w=1200&q=85',
                'is_popular': False,
                'is_featured': True,
            },
            {
                'title': 'Munnar Misty Hills',
                'slug': 'munnar-misty-hills',
                'destination': dest_map['munnar'],
                'package_type': 'domestic',
                'category': 'NATURE RETREAT',
                'location_text': 'KERALA, INDIA',
                'duration_days': 4,
                'duration_nights': 3,
                'price_per_person': Decimal('14500.00'),
                'short_description': (
                    'Breathe in crisp mountain air across emerald tea plantations, '
                    'cascading waterfalls, and misty Western Ghats peaks.'
                ),
                'full_description': (
                    'Designed for nature lovers, this serene getaway winds through Munnar’s rolling tea estates, '
                    'Eravikulam wildlife sanctuary, and tranquil hill viewpoints.'
                ),
                'highlights': 'Hill Resort\nTea Gardens\nNature Walks',
                'inclusions': (
                    '3 Nights Plantation View Resort\n'
                    'Daily Breakfast\n'
                    'Guided Tea Estate & Museum Visit\n'
                    'Private AC Transfers'
                ),
                'exclusions': (
                    'Flights / Trains to Kochi\n'
                    'National Park Entry Tickets\n'
                    'Lunch & Personal Expenses'
                ),
                'itinerary': (
                    'Day 1: Kochi to Munnar | Scenic drive past Cheeyappara and Valara waterfalls.\n'
                    'Day 2: Tea Plantations & Eravikulam | Visit Eravikulam National Park and Tata Tea Museum.\n'
                    'Day 3: Mattupetty & Top Station | Boat ride at Mattupetty Dam and panoramic valley views at Top Station.\n'
                    'Day 4: Return to Kochi | Morning mist walk and transfer to Kochi.'
                ),
                'image_url': 'https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?auto=format&fit=crop&w=1200&q=85',
                'is_popular': False,
                'is_featured': True,
            },
            {
                'title': 'Udaipur Royal Lake Retreat',
                'slug': 'udaipur-royal-lake-retreat',
                'destination': dest_map['udaipur'],
                'package_type': 'domestic',
                'category': 'ROYAL HERITAGE',
                'location_text': 'UDAIPUR, RAJASTHAN',
                'duration_days': 4,
                'duration_nights': 3,
                'price_per_person': Decimal('16500.00'),
                'short_description': (
                    'Unwind beside tranquil lakes, marble palaces, and sunset '
                    'courtyards in Rajasthan’s most romantic city.'
                ),
                'full_description': (
                    'Immerse yourself in the timeless elegance of Udaipur with lakeside heritage stays, '
                    'private boat excursions, and curated culinary evenings.'
                ),
                'highlights': 'Lakefront Stay\nBoat Cruise\nPalace Tour',
                'inclusions': (
                    '3 Nights Heritage Haveli Stay\n'
                    'Daily Breakfast\n'
                    'Lake Pichola Boat Excursion\n'
                    'City Palace & Monsoon Palace Tour'
                ),
                'exclusions': (
                    'Travel to Udaipur\n'
                    'Personal Expenses & Tips'
                ),
                'itinerary': (
                    'Day 1: Arrival & Lake Pichola | Check into your heritage haveli and enjoy a sunset boat ride.\n'
                    'Day 2: Royal Palaces & Gardens | Tour City Palace, Crystal Gallery, and Saheliyon-ki-Bari.\n'
                    'Day 3: Sajjangarh & Folk Art | Visit Monsoon Palace and Bagore Ki Haveli cultural show.\n'
                    'Day 4: Departure | Breakfast and airport transfer.'
                ),
                'image_url': 'https://images.unsplash.com/photo-1595658658481-d53d3f999875?auto=format&fit=crop&w=1200&q=85',
                'is_popular': False,
                'is_featured': False,
            },
            {
                'title': 'Bali Island Paradise',
                'slug': 'bali-island-paradise',
                'destination': dest_map['bali'],
                'package_type': 'international',
                'category': 'ISLAND ESCAPE',
                'location_text': 'UBUD & SEMINYAK, INDONESIA',
                'duration_days': 6,
                'duration_nights': 5,
                'price_per_person': Decimal('48000.00'),
                'short_description': (
                    'Experience lush Ubud rice terraces, oceanfront cliff temples, '
                    'and island hopping in tropical Bali.'
                ),
                'full_description': (
                    'Combine Ubud’s jungle serenity with Seminyak’s golden coastline—complete with temple '
                    'tours, Nusa Penida island exploration, and traditional Balinese spa relaxation.'
                ),
                'highlights': '5-Star Villas\nIsland Hopping\nTemple Tours',
                'inclusions': (
                    '5 Nights Resort & Pool Villa Stay\n'
                    'Daily Breakfast & 1 Romantic Dinner\n'
                    'Nusa Penida Full-Day Tour\n'
                    'Private Airport & Sightseeing Transfers'
                ),
                'exclusions': (
                    'International Airfare\n'
                    'Visa-on-Arrival Fees\n'
                    'Travel Insurance'
                ),
                'itinerary': (
                    'Day 1: Arrive in Denpasar & Ubud | Private transfer to your serene Ubud retreat.\n'
                    'Day 2: Kintamani & Rice Terraces | Visit Tegallalang terraces, coffee plantations, and Mount Batur viewpoint.\n'
                    'Day 3: Nusa Penida Island | Speedboat excursion to Kelingking Beach and Crystal Bay.\n'
                    'Day 4: Transfer to Seminyak & Uluwatu | Cliffside temple visit and traditional Kecak fire dance.\n'
                    'Day 5: Beach Leisure & Spa | Relax by the Indian Ocean with a complimentary Balinese massage.\n'
                    'Day 6: Departure | Transfer to Ngurah Rai International Airport.'
                ),
                'image_url': 'https://images.unsplash.com/photo-1537996194471-e657df975ab4?auto=format&fit=crop&w=1200&q=85',
                'is_popular': True,
                'is_featured': True,
            },
            {
                'title': 'Swiss Alps Scenic Tour',
                'slug': 'swiss-alps-scenic-tour',
                'destination': dest_map['swiss-alps'],
                'package_type': 'international',
                'category': 'ALPINE LUXURY',
                'location_text': 'LUCERNE & INTERLAKEN, SWITZERLAND',
                'duration_days': 7,
                'duration_nights': 6,
                'price_per_person': Decimal('115000.00'),
                'short_description': (
                    'Travel across Switzerland’s iconic lakes, glaciers, and mountain '
                    'peaks aboard panoramic alpine trains.'
                ),
                'full_description': (
                    'Discover Zurich, Lucerne, Interlaken, and Jungfraujoch on a seamless Swiss itinerary '
                    'featuring first-class rail passes, cable car ascents, and alpine village stays.'
                ),
                'highlights': 'Swiss Rail Pass\nJungfraujoch\nAlpine Hotels',
                'inclusions': (
                    '6 Nights 4-Star Swiss Hotel Stay\n'
                    'Daily Continental Breakfast\n'
                    'Jungfraujoch & Mt. Titlis Excursion Tickets\n'
                    'Swiss Travel Pass for Trains & Lake Boats'
                ),
                'exclusions': (
                    'International Flights & Schengen Visa\n'
                    'Lunches & Dinners\n'
                    'City Tourist Taxes'
                ),
                'itinerary': (
                    'Day 1: Zurich to Lucerne | Arrive in Zurich and take a scenic train to lakeside Lucerne.\n'
                    'Day 2: Mount Titlis Excursion | Ride the Rotair revolving cable car to eternal snow.\n'
                    'Day 3: GoldenPass Line to Interlaken | Panoramic rail journey between lakes Thun and Brienz.\n'
                    'Day 4: Jungfraujoch – Top of Europe | Cogwheel railway ascent to Europe’s highest station.\n'
                    'Day 5: Lauterbrunnen Valley | Explore waterfalls and car-free mountain villages.\n'
                    'Day 6: Zurich City Walk | Return to Zurich for Old Town charm and lakeside cafés.\n'
                    'Day 7: Departure | Transfer to Zurich Airport.'
                ),
                'image_url': 'https://images.unsplash.com/photo-1530122037265-a5f1f91d3b99?auto=format&fit=crop&w=1200&q=85',
                'is_popular': False,
                'is_featured': True,
            },
            {
                'title': 'Dubai Skyline & Desert Escape',
                'slug': 'dubai-skyline-desert-escape',
                'destination': dest_map['dubai'],
                'package_type': 'international',
                'category': 'CITY & DESERT',
                'location_text': 'DUBAI, UNITED ARAB EMIRATES',
                'duration_days': 5,
                'duration_nights': 4,
                'price_per_person': Decimal('42000.00'),
                'short_description': (
                    'Soar above the world’s tallest skyline, cruise Dubai Marina, '
                    'and dine under starlit desert dunes.'
                ),
                'full_description': (
                    'A dazzling 5-day Dubai itinerary balancing iconic modern wonders with authentic '
                    'Emirati heritage, golden dune bashing, and luxury waterfront experiences.'
                ),
                'highlights': 'Burj Khalifa\nDesert Safari\nMarina Cruise',
                'inclusions': (
                    '4 Nights 4-Star Downtown Hotel\n'
                    'Daily Breakfast\n'
                    'Burj Khalifa 124th Floor Entry\n'
                    'Premium Desert Safari with BBQ Dinner\n'
                    'Marina Dhow Dinner Cruise'
                ),
                'exclusions': (
                    'Return Airfare & UAE Visa\n'
                    'Tourism Dirham Fee\n'
                    'Personal Shopping'
                ),
                'itinerary': (
                    'Day 1: Arrival & Marina Dhow Cruise | Welcome transfer and evening dinner cruise along Dubai Marina.\n'
                    'Day 2: Dubai City Tour & Burj Khalifa | Visit Jumeirah Mosque, Palm Jumeirah, and Burj Khalifa.\n'
                    'Day 3: Desert Safari Adventure | Afternoon 4x4 dune bashing, camel ride, and live desert BBQ dinner.\n'
                    'Day 4: Museum of the Future & Gold Souk | Blend futuristic architecture with historic creek markets.\n'
                    'Day 5: Departure | Leisure morning and transfer to Dubai International Airport.'
                ),
                'image_url': 'https://images.unsplash.com/photo-1512453979798-5ea266f8880c?auto=format&fit=crop&w=1200&q=85',
                'is_popular': False,
                'is_featured': True,
            },
            {
                'title': 'Maldives Overwater Retreat',
                'slug': 'maldives-overwater-retreat',
                'destination': dest_map['maldives'],
                'package_type': 'international',
                'category': 'HONEYMOON & LUXURY',
                'location_text': 'MALE ATOLL, MALDIVES',
                'duration_days': 5,
                'duration_nights': 4,
                'price_per_person': Decimal('78000.00'),
                'short_description': (
                    'Wake up above crystal-clear coral lagoons with all-inclusive '
                    'island dining and private ocean excursions.'
                ),
                'full_description': (
                    'Crafted for couples and restorative escapes, enjoy speedboat transfers, turquoise lagoon '
                    'snorkeling, candlelit beach dinners, and serene resort living.'
                ),
                'highlights': 'Water Villa\nSpeedboat Transfer\nHalf-Board Dining',
                'inclusions': (
                    '4 Nights Beach & Water Villa Stay\n'
                    'Daily Breakfast & Dinner\n'
                    'Return Speedboat Transfers from Male\n'
                    'Complimentary Snorkeling Gear & Kayak'
                ),
                'exclusions': (
                    'International Airfare\n'
                    'Diving & Spa Treatments\n'
                    'Alcoholic Beverages'
                ),
                'itinerary': (
                    'Day 1: Arrival in Male | Speedboat transfer across turquoise waters to your island resort.\n'
                    'Day 2: Lagoon Snorkeling | Explore vibrant coral gardens and marine life right off the jetty.\n'
                    'Day 3: Sunset Dolphin Cruise | Set sail at golden hour across the Indian Ocean.\n'
                    'Day 4: Private Island Leisure | Relax on powder-white sands with a starlit seaside dinner.\n'
                    'Day 5: Departure | Morning swim and speedboat transfer to Male Airport.'
                ),
                'image_url': 'https://images.unsplash.com/photo-1514282401047-d79a71a590e8?auto=format&fit=crop&w=1200&q=85',
                'is_popular': False,
                'is_featured': False,
            },
        ]

        pkg_map = {}
        for item in packages_data:
            pkg, _ = TravelPackage.objects.update_or_create(
                slug=item['slug'],
                defaults=item,
            )
            pkg_map[item['slug']] = pkg

        # 4. Offers & Coupon Codes
        offers_data = [
            {
                'title': 'Welcome Explorer 15% Off',
                'coupon_code': 'WELCOME15',
                'description': 'Enjoy 15% off on your first domestic or international holiday booking with Travel Explorer.',
                'discount_type': 'percentage',
                'discount_value': Decimal('15.00'),
                'min_booking_amount': Decimal('10000.00'),
                'max_discount_amount': Decimal('7500.00'),
                'start_date': today - timedelta(days=30),
                'expiry_date': today + timedelta(days=180),
                'terms_conditions': 'Valid on bookings of ₹10,000 or more. Maximum discount capped at ₹7,500.',
                'is_active': True,
            },
            {
                'title': 'Flat ₹2,500 Festive Saving',
                'coupon_code': 'EXPLORE2500',
                'description': 'Instant ₹2,500 savings on group and family holiday packages across India & abroad.',
                'discount_type': 'fixed',
                'discount_value': Decimal('2500.00'),
                'min_booking_amount': Decimal('20000.00'),
                'max_discount_amount': None,
                'start_date': today - timedelta(days=15),
                'expiry_date': today + timedelta(days=120),
                'terms_conditions': 'Applicable on total booking value of ₹20,000 and above.',
                'is_active': True,
            },
            {
                'title': 'International Escape 10% Off',
                'coupon_code': 'GLOBAL10',
                'description': 'Save 10% on curated international getaways including Bali, Dubai, Maldives & Switzerland.',
                'discount_type': 'percentage',
                'discount_value': Decimal('10.00'),
                'min_booking_amount': Decimal('35000.00'),
                'max_discount_amount': Decimal('12000.00'),
                'start_date': today - timedelta(days=10),
                'expiry_date': today + timedelta(days=150),
                'terms_conditions': 'Valid on bookings above ₹35,000. Maximum discount ₹12,000.',
                'is_active': True,
            },
        ]

        offer_map = {}
        for item in offers_data:
            offer, _ = Offer.objects.update_or_create(
                coupon_code=item['coupon_code'],
                defaults=item,
            )
            offer_map[item['coupon_code']] = offer

        # 5. Sample Registered Customer & Real Linked Records (only if no customers exist yet)
        if not CustomerProfile.objects.exists():
            cust_user = User.objects.create_user(
                username='priya.sharma@example.com',
                email='priya.sharma@example.com',
                password='Customer@123',
                first_name='Priya',
                last_name='Sharma',
            )
            customer = CustomerProfile.objects.create(
                user=cust_user,
                full_name='Priya Sharma',
                email='priya.sharma@example.com',
                mobile='9876501234',
                city='New Delhi',
                country='India',
                address='B-24, Hauz Khas Enclave, New Delhi',
                accepted_terms=True,
                is_active=True,
            )

            goa_pkg = pkg_map['goa-holiday']
            welcome_offer = offer_map['WELCOME15']
            orig_amt = goa_pkg.price_per_person * 2
            disc_amt, _ = welcome_offer.calculate_discount(orig_amt)
            final_amt = orig_amt - disc_amt

            booking = Booking.objects.create(
                customer=customer,
                package=goa_pkg,
                travel_date=today + timedelta(days=25),
                travellers=2,
                contact_name=customer.full_name,
                contact_email=customer.email,
                contact_mobile=customer.mobile,
                special_requests='Sea-facing room preferred.',
                price_per_person=goa_pkg.price_per_person,
                original_amount=orig_amt,
                applied_offer=welcome_offer,
                coupon_code=welcome_offer.coupon_code,
                discount_amount=disc_amt,
                final_amount=final_amt,
                booking_status='Confirmed',
                payment_status='Paid',
            )
            Payment.objects.create(
                booking=booking,
                payment_method='UPI',
                amount=final_amt,
                status='Paid',
                paid_at=timezone.now(),
            )
            AppliedOffer.objects.create(
                customer=customer,
                offer=welcome_offer,
                booking=booking,
                coupon_code=welcome_offer.coupon_code,
                offer_name=welcome_offer.title,
                original_amount=orig_amt,
                discount_amount=disc_amt,
                final_amount=final_amt,
                status='Applied',
            )

            manali_pkg = pkg_map['manali-adventure']
            Booking.objects.create(
                customer=customer,
                package=manali_pkg,
                travel_date=today + timedelta(days=50),
                travellers=3,
                contact_name=customer.full_name,
                contact_email=customer.email,
                contact_mobile=customer.mobile,
                special_requests='Include Solang Valley cab pickup.',
                price_per_person=manali_pkg.price_per_person,
                original_amount=manali_pkg.price_per_person * 3,
                discount_amount=Decimal('0.00'),
                final_amount=manali_pkg.price_per_person * 3,
                booking_status='Pending',
                payment_status='Pending',
            )

            CustomerQuery.objects.create(
                customer=customer,
                package=goa_pkg,
                subject='Airport Pickup Timing for Goa Holiday',
                description='Could you please confirm if late-evening arrival pickup from Dabolim Airport is included?',
                status='Resolved',
                admin_reply='Yes, Priya! Private airport transfers are included 24/7. Share your flight number in your booking notes.',
                replied_by=admin_user,
                replied_at=timezone.now(),
            )

            ContactMessage.objects.create(
                name='Rohan Verma',
                email='rohan.verma@example.com',
                phone='+91 98111 22334',
                subject='Booking Enquiry',
                message='Hi team, we are planning a family group trip of 8 people to Rajasthan next month. Could you share custom dates?',
                is_read=False,
            )

        self.stdout.write(self.style.SUCCESS('Seed data initialized successfully.'))
