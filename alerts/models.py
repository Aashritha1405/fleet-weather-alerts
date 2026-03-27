from django.db import models

class Driver(models.Model):
    name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20)
    email = models.EmailField(blank=True, null=True)

    def __str__(self):
        return self.name

class Truck(models.Model):
    MAINTENANCE_CHOICES = [
        ('POOR', 'Poor'),
        ('FAIR', 'Fair'),
        ('GOOD', 'Good'),
        ('EXCELLENT', 'Excellent'),
    ]

    number_plate = models.CharField(max_length=20, unique=True)
    driver = models.ForeignKey(Driver, on_delete=models.SET_NULL, null=True, related_name='trucks')
    maintenance_status = models.CharField(max_length=20, choices=MAINTENANCE_CHOICES, default='GOOD')
    
    # Store current location (for simplicity, using float fields instead of PostGIS)
    current_lat = models.FloatField(null=True, blank=True)
    current_lon = models.FloatField(null=True, blank=True)
    last_location_update = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.number_plate

class WeatherEvent(models.Model):
    SEVERITY_CHOICES = [
        ('LOW', 'Low'),
        ('MODERATE', 'Moderate'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    ]

    event_type = models.CharField(max_length=100)  # e.g., Tornado, Blizzard, Flood
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    description = models.TextField()
    
    # Event center and affected radius in km
    location_lat = models.FloatField()
    location_lon = models.FloatField()
    radius_km = models.FloatField()

    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.event_type} ({self.severity})"

class AlertNotification(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('SENT', 'Sent'),
        ('FAILED', 'Failed'),
    ]

    truck = models.ForeignKey(Truck, on_delete=models.CASCADE, related_name='alerts')
    weather_event = models.ForeignKey(WeatherEvent, on_delete=models.CASCADE, related_name='alerts')
    sent_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    message_content = models.TextField()

    def __str__(self):
        return f"Alert to {self.truck.number_plate} for {self.weather_event.event_type}"
