from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from .models import Driver, Truck, WeatherEvent, AlertNotification
from .services import process_weather_alerts, haversine

class WeatherAlertTests(TestCase):
    def setUp(self):
        self.driver1 = Driver.objects.create(name="Alice", phone_number="1234567890")
        self.driver2 = Driver.objects.create(name="Bob", phone_number="0987654321")

        # Center of event is roughly (40.0, -80.0)
        self.event = WeatherEvent.objects.create(
            event_type="Tornado",
            severity="CRITICAL",
            description="Massive tornado warning",
            location_lat=40.0,
            location_lon=-80.0,
            radius_km=10.0,
            start_time=timezone.now() - timedelta(minutes=10),
            end_time=timezone.now() + timedelta(hours=2),
            is_active=True
        )

    def test_haversine_formula(self):
        # 40.0, -80.0 to 40.1, -80.0 is roughly 11.1km
        dist = haversine(40.0, -80.0, 40.1, -80.0)
        self.assertTrue(11.0 < dist < 11.2)

    def test_truck_within_radius(self):
        # Truck 1 is right at the center -> should be alerted
        truck1 = Truck.objects.create(
            number_plate="TRK-001",
            driver=self.driver1,
            maintenance_status='GOOD',
            current_lat=40.0,
            current_lon=-80.0
        )

        process_weather_alerts()
        self.assertEqual(AlertNotification.objects.filter(truck=truck1).count(), 1)

    def test_truck_outside_radius(self):
        # Truck 2 is outside the 10km radius (approx 11.1km away)
        truck2 = Truck.objects.create(
            number_plate="TRK-002",
            driver=self.driver2,
            maintenance_status='GOOD',
            current_lat=40.1,
            current_lon=-80.0
        )

        process_weather_alerts()
        self.assertEqual(AlertNotification.objects.filter(truck=truck2).count(), 0)

    def test_poor_maintenance_truck_radius(self):
        # A poor maintenance truck has a 1.5x multiplier. So effective radius is 15km.
        # This truck is ~11.1km away. It should get alerted because 11.1 < 15.0
        truck_poor = Truck.objects.create(
            number_plate="TRK-003",
            driver=self.driver1,
            maintenance_status='POOR',
            current_lat=40.1,
            current_lon=-80.0
        )

        process_weather_alerts()
        self.assertEqual(AlertNotification.objects.filter(truck=truck_poor).count(), 1)

    def test_no_spam_alerts(self):
        truck1 = Truck.objects.create(
            number_plate="TRK-001",
            driver=self.driver1,
            maintenance_status='GOOD',
            current_lat=40.0,
            current_lon=-80.0
        )

        # Process once
        process_weather_alerts()
        self.assertEqual(AlertNotification.objects.filter(truck=truck1).count(), 1)

        # Process again immediately
        process_weather_alerts()
        # Count should still be 1 because of the recent alert check
        self.assertEqual(AlertNotification.objects.filter(truck=truck1).count(), 1)
