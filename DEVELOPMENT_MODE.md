# Development Mode - Console Email Backend

Development mode is now **ACTIVE**! Emails will be printed to your terminal/console instead of being sent.

## How It Works

When you use the "Forgot Password" function:
1. The email content is generated
2. Instead of sending via SMTP, it's printed to your terminal/console
3. The reset link is also shown on the forgot password page (in development)

## Current Configuration

In `email_config.py`, you have:
```python
USE_SMTP = False  # Development mode - emails print to console
```

## What You'll See

When someone requests a password reset, you'll see output like this in your terminal:

```
Content-Type: text/plain; charset="utf-8"
MIME-Version: 1.0
Content-Transfer-Encoding: 7bit
Subject: Password reset for your account
From: no-reply@example.com
To: user@example.com
Date: ...

Hi User Name,

Use the link below to reset your password. The link expires in 24 hours.

http://localhost:8000/reset/eyJ1aWQiOjF9:1qwerty...

If you didn't request this, please ignore this email.
```

## Benefits

✅ **No email credentials needed** - Perfect for development  
✅ **See emails instantly** - No need to check inbox  
✅ **Test reset links easily** - Copy from terminal  
✅ **Safe for testing** - No risk of sending test emails to real users  

## Switching to Real Email Sending

When you're ready to send real emails:

1. **Edit `email_config.py`**
2. **Change:**
   ```python
   USE_SMTP = True  # Enable real email sending
   ```
3. **Configure your email provider** (Outlook, Gmail, etc.) in the same file
4. **Save and restart your Django server**

## Testing

To test the forgot password function:

1. Start your Django server:
   ```bash
   python manage.py runserver
   ```

2. Go to the login page and click "Forgot password?"

3. Enter a registered email address

4. Check your terminal/console - you'll see the email content printed there

5. The reset link will also be displayed on the page (in development mode)

## That's It!

You're all set for development. No email setup needed! 🎉

