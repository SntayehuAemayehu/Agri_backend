from django.core.management.base import BaseCommand
from settings_app.models import SystemSetting


class Command(BaseCommand):
    help = 'Seed default system settings'

    def handle(self, *args, **kwargs):
        defaults = [
            ('company_name', 'AgriLink', 'Company name shown in SMS'),
            ('company_phone', '+251911234567', 'Official phone'),
            ('sms_enabled', 'True', 'Enable SMS'),
            ('sms_signature', '- AgriLink Ethiopia', 'SMS signature'),
            ('commission_rate', '3', 'Commission percentage'),
            ('currency', 'ETB', 'Currency'),
            ('min_order_kg', '1', 'Minimum order kg'),
            ('price_alert_hour', '8', 'Hour for price alerts'),
        ]
        for k, v, d in defaults:
            SystemSetting.set(k, v, d)
            self.stdout.write(self.style.SUCCESS(f'Set {k} = {v}'))