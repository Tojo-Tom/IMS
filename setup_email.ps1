# PowerShell script to set email environment variables
# Run this before starting your Django server

Write-Host "Setting up email environment variables..." -ForegroundColor Cyan
Write-Host ""

$email = Read-Host "Enter your Gmail address"
$appPassword = Read-Host "Enter your Gmail App Password (16 characters, no spaces)" -AsSecureString
$appPasswordPlain = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($appPassword))

$env:EMAIL_HOST_USER = $email
$env:EMAIL_HOST_PASSWORD = $appPasswordPlain
$env:USE_SMTP = "True"

Write-Host ""
Write-Host "Email environment variables set!" -ForegroundColor Green
Write-Host "EMAIL_HOST_USER: $email" -ForegroundColor Yellow
Write-Host "EMAIL_HOST_PASSWORD: [HIDDEN]" -ForegroundColor Yellow
Write-Host ""
Write-Host "Now you can start your Django server with: python manage.py runserver" -ForegroundColor Cyan
Write-Host "Or test email with: python scripts/test_email.py" -ForegroundColor Cyan

