from django.contrib import admin
from .models import Driver, Truck, WeatherEvent, AlertNotification

admin.site.register(Driver)
admin.site.register(Truck)
admin.site.register(WeatherEvent)
admin.site.register(AlertNotification)
