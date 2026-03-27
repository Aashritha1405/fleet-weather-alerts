import math
from datetime import timedelta
from django.utils import timezone
from .models import Truck, WeatherEvent, AlertNotification

def haversine(lat1, lon1, lat2, lon2):
    """
    Calculate the great circle distance between two points 
    on the earth (specified in decimal degrees)
    """
    if lat1 is None or lon1 is None or lat2 is None or lon2 is None:
        return float('inf')

    # convert decimal degrees to radians 
    lon1, lat1, lon2, lat2 = map(math.radians, [lon1, lat1, lon2, lat2])

    # haversine formula 
    dlon = lon2 - lon1 
    dlat = lat2 - lat1 
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a)) 
    r = 6371 # Radius of earth in kilometers
    return c * r

def process_weather_alerts():
    """
    Check all active weather events against all trucks.
    """
    active_events = WeatherEvent.objects.filter(
        is_active=True, 
        start_time__lte=timezone.now(),
        end_time__gte=timezone.now()
    )
    trucks = Truck.objects.all()

    for event in active_events:
        for truck in trucks:
            # Check distance
            distance = haversine(truck.current_lat, truck.current_lon, event.location_lat, event.location_lon)
            
            # Maintenance impact on risk radius
            # Poor maintenance -> need more time/distance to react, so alert them sooner/further away
            risk_multiplier = 1.0
            if truck.maintenance_status == 'POOR':
                risk_multiplier = 1.5
            elif truck.maintenance_status == 'FAIR':
                risk_multiplier = 1.2

            effective_radius = event.radius_km * risk_multiplier

            if distance <= effective_radius:
                # Check if we already alerted this truck for this event recently (e.g., in the last 12 hours)
                recent_alert = AlertNotification.objects.filter(
                    truck=truck, 
                    weather_event=event,
                    sent_at__gte=timezone.now() - timedelta(hours=12)
                ).exists()

                if not recent_alert:
                    send_alert_to_driver(truck, event, distance)

def send_alert_to_driver(truck, event, distance):
    """
    Mock sending an alert (SMS/Email) to the driver.
    """
    # Here we would integrate with Twilio/SendGrid, etc.
    driver_name = truck.driver.name if truck.driver else 'Unknown Driver'
    message = f"ALERT {driver_name}: {event.event_type} approaching. You are {distance:.1f}km from the center. Severity: {event.severity}."
    
    # Log the notification
    AlertNotification.objects.create(
        truck=truck,
        weather_event=event,
        status='SENT',
        message_content=message
    )
    print(f"Sent: {message}")
