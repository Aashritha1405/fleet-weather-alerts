import random
from datetime import timedelta
from django.utils import timezone
from django.core.management.base import BaseCommand
from alerts.models import Driver, Truck, WeatherEvent, AlertNotification

class Command(BaseCommand):
    help = 'Seeds the database with test data'

    def handle(self, *args, **kwargs):
        # Clear existing data
        AlertNotification.objects.all().delete()
        WeatherEvent.objects.all().delete()
        Truck.objects.all().delete()
        Driver.objects.all().delete()

        # Create Drivers
        d1 = Driver.objects.create(name="John Doe", phone_number="555-1001", email="john@example.com")
        d2 = Driver.objects.create(name="Jane Smith", phone_number="555-1002", email="jane@example.com")
        d3 = Driver.objects.create(name="Robert Brown", phone_number="555-1003", email="robert@example.com")

        # Create Trucks
        # NY Truck (Poor maintenance, inside blizzard radius)
        t1 = Truck.objects.create(number_plate="TRK-900 (NY)", driver=d1, maintenance_status="POOR", current_lat=40.7130, current_lon=-74.0060) 
        # LA Truck (Excellent maintenance, inside wildfire radius)
        t2 = Truck.objects.create(number_plate="TRK-901 (LA)", driver=d2, maintenance_status="EXCELLENT", current_lat=34.0520, current_lon=-118.2440) 
        # Chicago Truck (Good maintenance, no weather events near)
        t3 = Truck.objects.create(number_plate="TRK-902 (CHI)", driver=d3, maintenance_status="GOOD", current_lat=41.8781, current_lon=-87.6298) 
        
        # Create Weather Events
        now = timezone.now()
        w1 = WeatherEvent.objects.create(
            event_type="Severe Blizzard",
            severity="CRITICAL",
            description="A massive snowstorm causing whiteout conditions along the East Coast.",
            location_lat=40.7000, 
            location_lon=-74.0000, 
            radius_km=50.0,
            start_time=now - timedelta(hours=1),
            end_time=now + timedelta(hours=24),
            is_active=True
        )

        w2 = WeatherEvent.objects.create(
            event_type="Wildfire",
            severity="HIGH",
            description="Fast spreading wildfire in the hills. Highway closures expected. Evacuation recommended.",
            location_lat=34.1000, 
            location_lon=-118.2000, 
            radius_km=30.0,
            start_time=now - timedelta(minutes=30),
            end_time=now + timedelta(hours=12),
            is_active=True
        )

        self.stdout.write(self.style.SUCCESS("Successfully created Mock Drivers, Trucks, and Weather Events!"))
