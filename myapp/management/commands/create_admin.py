from django.core.management.base import BaseCommand
from myapp.models import register
import os
from django.conf import settings

class Command(BaseCommand):
    help = 'Create a default admin user'

    def handle(self, *args, **options):
        # Check if admin user already exists
        if register.objects.filter(rights='admin').exists():
            self.stdout.write(
                self.style.WARNING('Admin user already exists')
            )
            return

        # Create default admin user
        admin_user = register(
            fname='System Administrator',
            address='System Address',
            email='admin@insurance.com',
            phn='0000000000',
            aadhar='000000000000',
            dob='1990-01-01',
            photo='images/default_admin.jpg',  # You'll need to add a default admin image
            uname='admin',
            password='admin123',
            rights='admin'
        )
        
        admin_user.save()
        
        self.stdout.write(
            self.style.SUCCESS('Successfully created admin user')
        )
        self.stdout.write('Username: admin')
        self.stdout.write('Password: admin123')
        self.stdout.write('Please change the password after first login!')





