"""
Test script to verify email configuration.
Run this to check if your SMTP settings are correct.
"""
import os
import sys
import django

# Setup Django
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'InsuranceManagement.settings')
django.setup()

from django.core.mail import send_mail
from django.conf import settings

def test_email_config():
    print("=" * 60)
    print("Email Configuration Test")
    print("=" * 60)
    print()
    
    # Display current configuration
    print("Current Email Configuration:")
    print(f"  EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
    print(f"  EMAIL_HOST: {settings.EMAIL_HOST}")
    print(f"  EMAIL_PORT: {settings.EMAIL_PORT}")
    print(f"  EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}")
    print(f"  EMAIL_USE_SSL: {settings.EMAIL_USE_SSL}")
    print(f"  EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
    print(f"  EMAIL_HOST_PASSWORD: {'*' * len(settings.EMAIL_HOST_PASSWORD) if settings.EMAIL_HOST_PASSWORD else '(not set)'}")
    print(f"  DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")
    print()
    
    # Check if using console backend
    if settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend':
        print("⚠️  Using Console Backend - emails will be printed to console, not sent.")
        print("   To use SMTP, set USE_SMTP=True in environment or settings.py")
        print()
        return
    
    # Check if credentials are set
    if not settings.EMAIL_HOST_USER or settings.EMAIL_HOST_USER in ['your-email@gmail.com', 'your-email@gmail.com']:
        print("❌ ERROR: EMAIL_HOST_USER is not configured!")
        print()
        print("📝 To fix this, choose ONE of these methods:")
        print()
        print("Method 1 (Easiest): Edit email_config.py")
        print("   1. Open email_config.py in the project root")
        print("   2. Change EMAIL_ADDRESS = 'your-email@gmail.com' to your actual Gmail")
        print("   3. Change EMAIL_APP_PASSWORD = 'your-app-password' to your App Password")
        print("   4. Save the file and run this test again")
        print()
        print("Method 2: Set environment variables")
        print("   Windows PowerShell: $env:EMAIL_HOST_USER='your-email@gmail.com'")
        print("   Windows CMD: set EMAIL_HOST_USER=your-email@gmail.com")
        print()
        print("Method 3: Edit InsuranceManagement/settings.py directly")
        print("   Update lines 166-170 with your credentials")
        print()
        return
    
    if not settings.EMAIL_HOST_PASSWORD or settings.EMAIL_HOST_PASSWORD in ['your-app-password', 'your-app-password']:
        print("❌ ERROR: EMAIL_HOST_PASSWORD is not configured!")
        print()
        print("📝 To fix this:")
        print("   1. Get your Gmail App Password from: https://myaccount.google.com/apppasswords")
        print("      (You need 2FA enabled first)")
        print("   2. Edit email_config.py and set EMAIL_APP_PASSWORD to your 16-character App Password")
        print("   3. Remove all spaces from the App Password!")
        print("   4. Save and run this test again")
        print()
        return
    
    # Test email sending
    print("Attempting to send test email...")
    print()
    
    test_email = input("Enter your email address to receive test email (or press Enter to skip): ").strip()
    
    if not test_email:
        print("Skipping email send test.")
        print()
        print("To test email sending, run this script again and provide an email address.")
        return
    
    try:
        subject = 'Test Email from Insurance Management System'
        message = 'This is a test email to verify your SMTP configuration is working correctly.'
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [test_email]
        
        print(f"Sending test email to {test_email}...")
        send_mail(subject, message, from_email, recipient_list, fail_silently=False)
        print()
        print("✅ SUCCESS! Test email sent successfully!")
        print(f"   Please check {test_email} inbox (and spam folder) for the test email.")
        print()
        
    except Exception as e:
        print()
        print("❌ ERROR: Failed to send email!")
        print(f"   Error: {str(e)}")
        print()
        
        # Provide specific help based on error
        error_str = str(e).lower()
        if '535' in error_str or 'authentication' in error_str or 'badcredentials' in error_str:
            print("🔧 Gmail Authentication Error - Common Solutions:")
            print()
            print("1. Make sure you're using an APP PASSWORD, not your regular Gmail password")
            print("   - Go to: https://myaccount.google.com/apppasswords")
            print("   - Enable 2-Factor Authentication first if not already enabled")
            print("   - Generate a new App Password for 'Mail'")
            print("   - Copy the 16-character password (remove spaces if any)")
            print()
            print("2. Verify your email address is correct")
            print(f"   Current EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
            print()
            print("3. Make sure 2-Factor Authentication is enabled on your Google account")
            print("   - Go to: https://myaccount.google.com/security")
            print()
            print("4. If using App Password, make sure there are no spaces in the password")
            print("   - App passwords are 16 characters, sometimes shown as 'xxxx xxxx xxxx xxxx'")
            print("   - Remove all spaces when entering in settings")
            print()
        elif 'connection' in error_str or 'timeout' in error_str:
            print("🔧 Connection Error - Check:")
            print("   - Internet connection")
            print("   - Firewall settings")
            print("   - EMAIL_HOST and EMAIL_PORT settings")
            print()
        else:
            print("🔧 General Troubleshooting:")
            print("   - Check all email settings in settings.py")
            print("   - Verify EMAIL_HOST, EMAIL_PORT, EMAIL_USE_TLS settings")
            print("   - Check firewall/antivirus settings")
            print()
        
        print("For more help, see EMAIL_CONFIGURATION.md")

if __name__ == '__main__':
    test_email_config()

