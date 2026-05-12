# Alternative Email Setup (When Gmail App Passwords Don't Work)

If you're getting "The setting you are looking for is not available for your account" when trying to set up Gmail, use one of these alternatives:

## Option 1: Use Outlook/Hotmail (Easiest - No App Password Needed!)

Outlook works with your regular password - no App Password required!

### Setup Steps:

1. **Edit `email_config.py`** and make sure these lines are uncommented:
   ```python
   EMAIL_PROVIDER = 'outlook'
   EMAIL_ADDRESS = 'your-email@outlook.com'  # Your Outlook email
   EMAIL_PASSWORD = 'your-password'  # Your regular Outlook password
   EMAIL_HOST = 'smtp-mail.outlook.com'
   EMAIL_PORT = 587
   EMAIL_USE_TLS = True
   ```

2. **Comment out or remove the Gmail section**

3. **Save the file**

4. **Test it:**
   ```bash
   python scripts/test_email.py
   ```

## Option 2: Use Yahoo Mail

1. **Edit `email_config.py`**:
   ```python
   EMAIL_PROVIDER = 'yahoo'
   EMAIL_ADDRESS = 'your-email@yahoo.com'
   EMAIL_PASSWORD = 'your-password'  # May need App Password for Yahoo too
   EMAIL_HOST = 'smtp.mail.yahoo.com'
   EMAIL_PORT = 587
   EMAIL_USE_TLS = True
   ```

## Option 3: Use Development Mode (Console Backend)

For testing/development, you can use the console backend which prints emails to your terminal instead of sending them:

1. **Edit `email_config.py`** and set:
   ```python
   USE_SMTP = False
   ```

   Or set environment variable:
   ```bash
   # Windows PowerShell
   $env:USE_SMTP="False"
   
   # Windows CMD
   set USE_SMTP=False
   ```

2. When you use forgot password, the reset link will be:
   - Printed in your terminal/console
   - Shown on the forgot password page (in development mode)

## Option 4: Use Your Own SMTP Server

If you have your own email server or use a service like SendGrid, Mailgun, etc.:

1. **Edit `email_config.py`**:
   ```python
   EMAIL_PROVIDER = 'custom'
   EMAIL_ADDRESS = 'your-email@yourdomain.com'
   EMAIL_PASSWORD = 'your-password'
   EMAIL_HOST = 'smtp.yourdomain.com'  # Your SMTP server
   EMAIL_PORT = 587  # or 465 for SSL
   EMAIL_USE_TLS = True  # True for port 587
   EMAIL_USE_SSL = False  # True for port 465
   ```

## Quick Recommendation

**For easiest setup, use Outlook/Hotmail:**
- No App Password needed
- Works with regular password
- Just edit `email_config.py` with your Outlook credentials

## Testing

After configuring, always test with:
```bash
python scripts/test_email.py
```

This will verify your configuration and send a test email.

