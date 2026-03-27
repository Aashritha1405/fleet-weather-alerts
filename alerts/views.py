from django.shortcuts import render
from .models import WeatherEvent, AlertNotification, Truck

def dashboard(request):
    events = WeatherEvent.objects.filter(is_active=True).order_by('-start_time')
    alerts = AlertNotification.objects.all().order_by('-sent_at')[:20]
    trucks = Truck.objects.all()
    
    context = {
        'events': events,
        'alerts': alerts,
        'trucks_count': trucks.count(),
    }
    return render(request, 'alerts/dashboard.html', context)
