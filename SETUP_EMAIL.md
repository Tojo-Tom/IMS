# Quick Email Setup Guide

## Step 1: Get Your Gmail App Password

1. **Enable 2-Factor Authentication** (if not already enabled):
   - Go to: https://myaccount.google.com/security
   - Click "2-Step Verification" and follow the steps

2. **Generate App Password**:
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" → "Other (Custom name)"
   - Enter "Django App" as the name
   - Click "Generate"
   - **Copy the 16-character password** (it may show as "xxxx xxxx xxxx xxxx")

## Step 2: Edit email_config.py

Open `email_config.py` in the project root and change these two lines:

**BEFORE:**
```python
EMAIL_ADDRESS = 'your-email@gmail.com'  # ← Change this to your Gmail address
EMAIL_APP_PASSWORD = 'your-app-password'  # ← Change this to your App Password
```

**AFTER (example):**
```python
EMAIL_ADDRESS = 'myemail@gmail.com'  # Your actual Gmail address
EMAIL_APP_PASSWORD = 'abcdefghijklmnop'  # Your 16-character App Password (NO SPACES!)
```

**Important:** 
- Remove ALL spaces from the App Password
- Use your actual Gmail address (the one you used to generate the App Password)

## Step 3: Test It

Run the test script:
```bash
python scripts/test_email.py
```

If successful, you'll see:
```
✅ SUCCESS! Test email sent successfully!
```

## That's It!

Your email is now configured. The forgot password function will send real emails to users.

---

## Troubleshooting

**Still getting "EMAIL_HOST_USER is not configured"?**
- Make sure you saved `email_config.py` after editing
- Check that you removed the quotes and used your actual email
- Restart your Django server if it's running

**Getting authentication errors?**
- Make sure you're using an **App Password**, not your regular Gmail password
- Verify 2FA is enabled on your Google account
- Remove all spaces from the App Password
- Make sure the email address matches the one you used to generate the App Password

