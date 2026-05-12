import os
import sys
import django
# ensure project root is on sys.path so Django settings module can be imported
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE','InsuranceManagement.settings')
django.setup()
from django.test import Client
from myapp.models import register
from django.contrib.auth import get_user_model
import traceback

User = get_user_model()
email = 'testuser@example.com'
username = 'testuser'
password = 'password123'

print('SCRIPT START')
print('Checking Django User and register profile')
# create Django User if missing
u_qs = User.objects.filter(username=username)
print('Django User exists?', u_qs.exists())
if not u_qs.exists():
    User.objects.create_user(username=username, email=email, password=password)
    print('Created Django User:', username)
else:
    print('Django User exists:', username)

# create register row if missing
r_qs = register.objects.filter(uname=username)
print('register profile exists?', r_qs.exists())
if not r_qs.exists():
    register.objects.create(fname='Test User', address='', email=email, phn='', aadhar='', dob='', photo='images/default.png', uname=username, password='')
    print('Created register profile for', username)
else:
    print('register profile exists for', username)

c = Client()
print('\n--- POST /forgot/ ---')
try:
    resp = c.post('/forgot/', {'email': email})
    print('status_code:', resp.status_code)
    print(resp.content.decode('utf-8'))
except Exception:
    print('Error during /forgot/ POST:')
    traceback.print_exc()

print('\n--- POST /password_reset/ (Django built-in) ---')
try:
    resp2 = c.post('/password_reset/', {'email': email})
    print('status_code:', resp2.status_code)
    print(resp2.content.decode('utf-8'))
except Exception:
    print('Error during /password_reset/ POST:')
    traceback.print_exc()

print('\nTest script complete.')
