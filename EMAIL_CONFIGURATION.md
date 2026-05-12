# Email Configuration Guide

This guide will help you configure SMTP email settings for the password reset functionality.

## Quick Setup

### Option 1: Direct Configuration (Quick Start)

Edit `InsuranceManagement/settings.py` and update these lines:

```python
EMAIL_HOST_USER = 'your-email@gmail.com'  # Your email address
EMAIL_HOST_PASSWORD = 'your-app-password'  # Your app password (not regular password)
```

### Option 2: Environment Variables (Recommended for Production)

Set these environment variables before running Django:

**Windows (PowerShell):**
```powershell
$env:EMAIL_HOST_USER="your-email@gmail.com"
$env:EMAIL_HOST_PASSWORD="your-app-password"
$env:USE_SMTP="True"
```

**Windows (Command Prompt):**
```cmd
set EMAIL_HOST_USER=your-email@gmail.com
set EMAIL_HOST_PASSWORD=your-app-password
set USE_SMTP=True
```

**Linux/Mac:**
```bash
export EMAIL_HOST_USER="your-email@gmail.com"
export EMAIL_HOST_PASSWORD="your-app-password"
export USE_SMTP="True"
```

## Gmail Configuration

1. **Enable 2-Factor Authentication** on your Google account
2. **Generate an App Password:**
   - Go to https://myaccount.google.com/apppasswords
   - Select "Mail" and "Other (Custom name)"
   - Enter "Django App" as the name
   - Copy the 16-character password
3. **Update settings.py:**
   ```python
   EMAIL_HOST_USER = 'your-email@gmail.com'
   EMAIL_HOST_PASSWORD = 'xxxx xxxx xxxx xxxx'  # The 16-character app password
   ```

## Other Email Providers

### Outlook/Hotmail
```python
EMAIL_HOST = 'smtp-mail.outlook.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_USE_SSL = False
EMAIL_HOST_USER = 'your-email@outlook.com'
EMAIL_HOST_PASSWORD = 'your-password'
```

### Yahoo
```python
EMAIL_HOST = 'smtp.mail.yahoo.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_USE_SSL = False
EMAIL_HOST_USER = 'your-email@yahoo.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
```

### Custom SMTP Server
```python
EMAIL_HOST = 'smtp.yourdomain.com'
EMAIL_PORT = 587  # or 465 for SSL
EMAIL_USE_TLS = True  # Use True for port 587
EMAIL_USE_SSL = False  # Use True for port 465
EMAIL_HOST_USER = 'your-email@yourdomain.com'
EMAIL_HOST_PASSWORD = 'your-password'
```

## Development Mode (Console Backend)

If you want to test without sending actual emails, set:

```python
USE_SMTP = False
```

Or via environment variable:
```bash
export USE_SMTP="False"
```

This will print emails to your console/terminal instead of sending them.

## Testing Email Configuration

After configuring, test the forgot password functionality:
1. Go to the login page
2. Click "Forgot password?"
3. Enter a registered email address
4. Check your email inbox (or console if using console backend)

## Troubleshooting

### "Unable to send email" error
- Check that `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` are set correctly
- For Gmail, ensure you're using an App Password, not your regular password
- Verify that 2FA is enabled on your Gmail account
- Check firewall settings if using a custom SMTP server

### "SMTP Authentication failed" or "535 Username and Password not accepted"

**This is the most common Gmail error. Follow these steps:**

1. **Enable 2-Factor Authentication** (Required for App Passwords):
   - Go to: https://myaccount.google.com/security
   - Enable 2-Step Verification if not already enabled

2. **Generate an App Password**:
   - Go to: https://myaccount.google.com/apppasswords
   - If you don't see this page, make sure 2FA is enabled first
   - Select "Mail" as the app
   - Select "Other (Custom name)" as the device
   - Enter "Django App" as the name
   - Click "Generate"
   - Copy the 16-character password (it may show as "xxxx xxxx xxxx xxxx")

3. **Use the App Password in settings.py**:
   ```python
   EMAIL_HOST_PASSWORD = 'xxxxxxxxxxxxxxxx'  # Remove all spaces from the app password
   ```
   **Important:** Remove all spaces from the App Password!

4. **Verify your email address**:
   ```python
   EMAIL_HOST_USER = 'your-actual-email@gmail.com'  # Must match your Gmail address exactly
   ```

5. **Test your configuration**:
   ```bash
   python scripts/test_email.py
   ```

**Still having issues?**
- Make sure you're NOT using your regular Gmail password
- App Passwords are 16 characters with no spaces
- The email address must match the one you used to generate the App Password
- Try generating a new App Password if the current one doesn't work

### Emails going to spam
- Check your spam/junk folder
- Verify `DEFAULT_FROM_EMAIL` matches your `EMAIL_HOST_USER`
- Consider setting up SPF/DKIM records for your domain (for production)

## Security Notes

⚠️ **Never commit your email password to version control!**

- Use environment variables for production
- Add `.env` to `.gitignore` if using a .env file
- Use App Passwords instead of your main account password
- Rotate passwords regularly

