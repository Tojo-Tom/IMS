from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from myapp.models import register

class Command(BaseCommand):
    help = 'Migrate existing myapp.register rows into Django auth User objects (creates users when missing)'

    def handle(self, *args, **options):
        User = get_user_model()
        count = 0
        for r in register.objects.all():
            try:
                if not User.objects.filter(username=r.uname).exists():
                    # create user with same username and email, set password if present
                    if r.password:
                        u = User.objects.create_user(username=r.uname, email=r.email, password=r.password)
                    else:
                        # create unusable password
                        u = User.objects.create_user(username=r.uname, email=r.email)
                        u.set_unusable_password()
                        u.save()
                    count += 1
                    # clear plaintext password in register table
                    r.password = ''
                    r.save()
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error migrating {r.uname}: {e}'))
        self.stdout.write(self.style.SUCCESS(f'Migrated {count} users.'))
