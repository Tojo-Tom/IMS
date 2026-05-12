"""
Interactive Email Setup Script
This script will help you configure your email settings step by step.
"""
import os
import sys

def main():
    print("=" * 70)
    print("Email Configuration Setup")
    print("=" * 70)
    print()
    print("This script will help you configure email settings for password reset.")
    print()
    
    # Step 1: Check if 2FA is enabled
    print("STEP 1: Gmail App Password Setup")
    print("-" * 70)
    print()
    print("Before we continue, you need a Gmail App Password.")
    print()
    print("If you DON'T have an App Password yet:")
    print("  1. Enable 2-Factor Authentication:")
    print("     → Open: https://myaccount.google.com/security")
    print("     → Enable '2-Step Verification'")
    print()
    print("  2. Generate App Password:")
    print("     → Open: https://myaccount.google.com/apppasswords")
    print("     → Select 'Mail' → 'Other (Custom name)'")
    print("     → Enter 'Django App' as the name")
    print("     → Click 'Generate'")
    print("     → Copy the 16-character password")
    print()
    
    input("Press Enter when you have your App Password ready...")
    print()
    
    # Step 2: Get email address
    print("STEP 2: Enter Your Gmail Address")
    print("-" * 70)
    email = input("Enter your Gmail address: ").strip()
    
    if not email or '@gmail.com' not in email.lower():
        print("⚠️  Warning: This should be a Gmail address ending in @gmail.com")
        confirm = input("Continue anyway? (y/n): ").strip().lower()
        if confirm != 'y':
            print("Setup cancelled.")
            return
    
    # Step 3: Get App Password
    print()
    print("STEP 3: Enter Your App Password")
    print("-" * 70)
    print("Paste your 16-character App Password (spaces will be removed automatically):")
    app_password = input("App Password: ").strip().replace(' ', '')
    
    if len(app_password) != 16:
        print(f"⚠️  Warning: App Password should be 16 characters (you entered {len(app_password)})")
        confirm = input("Continue anyway? (y/n): ").strip().lower()
        if confirm != 'y':
            print("Setup cancelled.")
            return
    
    # Step 4: Update email_config.py
    print()
    print("STEP 4: Updating email_config.py")
    print("-" * 70)
    
    config_file = 'email_config.py'
    if not os.path.exists(config_file):
        print(f"❌ Error: {config_file} not found!")
        print("Make sure you're running this from the project root directory.")
        return
    
    # Read current config
    with open(config_file, 'r') as f:
        content = f.read()
    
    # Update email address
    import re
    content = re.sub(
        r"EMAIL_ADDRESS = '.*?'",
        f"EMAIL_ADDRESS = '{email}'",
        content
    )
    
    # Update app password
    content = re.sub(
        r"EMAIL_APP_PASSWORD = '.*?'",
        f"EMAIL_APP_PASSWORD = '{app_password}'",
        content
    )
    
    # Write back
    with open(config_file, 'w') as f:
        f.write(content)
    
    print(f"✅ Updated {config_file} with your credentials!")
    print()
    
    # Step 5: Test configuration
    print("STEP 5: Test Your Configuration")
    print("-" * 70)
    print()
    test = input("Would you like to test the email configuration now? (y/n): ").strip().lower()
    
    if test == 'y':
        print()
        print("Running email test...")
        print()
        os.system('python scripts/test_email.py')
    else:
        print()
        print("You can test your configuration later by running:")
        print("  python scripts/test_email.py")
    
    print()
    print("=" * 70)
    print("Setup Complete!")
    print("=" * 70)
    print()
    print("Your email configuration is now set up.")
    print("The forgot password function will now send emails to users.")
    print()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

