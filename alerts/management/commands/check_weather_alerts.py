from django.core.management.base import BaseCommand
from alerts.services import process_weather_alerts

class Command(BaseCommand):
    help = 'Evaluates truck locations against active weather events and triggers alerts.'

    def handle(self, *args, **kwargs):
        self.stdout.write("Starting weather alert evaluation...")
        process_weather_alerts()
        self.stdout.write(self.style.SUCCESS("Completed weather alert evaluation."))
