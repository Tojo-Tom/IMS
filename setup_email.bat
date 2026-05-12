@echo off
REM Batch script to set email environment variables
REM Run this before starting your Django server

echo Setting up email environment variables...
echo.

set /p EMAIL_HOST_USER="Enter your Gmail address: "
set /p EMAIL_HOST_PASSWORD="Enter your Gmail App Password (16 characters, no spaces): "
set USE_SMTP=True

echo.
echo Email environment variables set!
echo EMAIL_HOST_USER: %EMAIL_HOST_USER%
echo EMAIL_HOST_PASSWORD: [HIDDEN]
echo.
echo Now you can start your Django server with: python manage.py runserver
echo Or test email with: python scripts/test_email.py
echo.

