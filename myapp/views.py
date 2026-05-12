from django.shortcuts import render,redirect
from myapp.models import register,schemesadd,schemeapp,category,claim
# pyttsx3 is optional; import lazily/fail-safe for environments without audio support
try:
    import pyttsx3
except Exception:
    pyttsx3 = None
from datetime import date, timedelta, datetime
from django.db.models.functions import Coalesce
from django.db.models import Sum
from django.db.models import Max,Value
import re
from django.db.models import F
from django.core import signing
from django.core.mail import send_mail
from django.urls import reverse
from django.conf import settings
from django.utils.html import strip_tags
from django.contrib.auth import authenticate
from django.contrib.auth import login as auth_login
from django.contrib.auth import get_user_model
from django.http import HttpResponse, HttpResponseForbidden
import io
import traceback
# Create your views here.
def is_valid_username(username):
    if not username:
        return False
    if len(username) < 4:
        return False
    if not re.match(r'^[A-Za-z0-9_]+$', username):
        return False
    return any(char.isalpha() for char in username)

def index(request):
    return render(request,"index.html")
def userreg(request):
    error = None
    if request.method=="POST":
        mfn = request.POST.get('name','').strip()
        addr = request.POST.get('address','').strip()
        em = request.POST.get('email','').strip()
        phn=request.POST.get('phone_number','').strip()
        aadhar= request.POST.get('aadhar','').strip()
        db = request.POST.get('dob','').strip()
        photo=request.FILES.get('photo')
        usern= request.POST.get('uname','').strip()
        passw= request.POST.get('password','')

        if not is_valid_username(usern):
            error = "Username must include letters, be at least 4 characters, and cannot be only numbers."
        elif register.objects.filter(uname=usern).exists():
            error = "Username already exists. Please choose a different username."
        elif not photo:
            error = "Photo upload is required."
        else:
            sa=register(fname=mfn,address=addr,email=em,phn=phn,aadhar=aadhar,dob=db,photo=photo,uname=usern,password=passw)
            sa.save()
            # create Django auth user with hashed password
            User = get_user_model()
            if not User.objects.filter(username=usern).exists():
                u = User.objects.create_user(username=usern, email=em, password=passw)
                u.save()
            return redirect('/ul/')
        return render(request, "registration.html", {"error": error, "form_data": request.POST})
    return render(request, "registration.html")
def scheme(request):
    if request.method=="POST":
        scode = request.POST.get('scode')
        sname = request.POST.get('sname')
        desc = request.POST.get('desc')
        samount=request.POST.get('samount')
        cdetails= request.POST.get('cdetails')
        mamount = request.POST.get('mamount')
        pamount= request.POST.get('pamount')
        mode= request.POST.get('mode')
        cperiod = request.POST.get('cperiod')
        plimits = request.POST.get('plimits')
        exclusion = request.POST.get('exclusion')
        dreq = request.POST.get('dreq')
        photo = request.FILES['photo']
        em = request.POST.get('email')
        itype=request.POST.get('itype')
        sa=schemesadd(scode=scode,sname=sname,desc=desc,samount=samount,cdetails=cdetails,mamount=mamount,pamount=pamount,mode=mode,cperiod=cperiod,plimits=plimits,exclu=exclusion,dreq=dreq,photo=photo,email=em,itype=itype)
        sa.save()
    brec=category.objects.all()
    return render(request, "addscheme.html",{"brec":brec})
def listscheme(request):
    crec=schemesadd.objects.all()
    return render(request,"list_scheme.html",{"crec":crec})
def delscheme(request,id):
    schemesadd.objects.filter(id=id).delete()
    return redirect("/ls/")
def editscheme(request,id):
    if request.method == "POST":
        scode = request.POST.get('scode')
        sname = request.POST.get('sname')
        samount=request.POST.get('samount')
        cperiod = request.POST.get('cperiod')
        schemesadd.objects.filter(id=id).update(scode=scode,sname=sname,samount=samount,cperiod=cperiod)
        return redirect("/ls/")
    crec=schemesadd.objects.filter(id=id)
    for j in crec:
        s=j.scode
        n=j.sname
        a=j.samount
        c=j.cperiod
    return render(request,"editsch.html",{"s":s,"n":n,"a":a,"c":c})
def login(request):
    error = None
    if request.method=="POST":
        username=request.POST.get('username','').strip()
        passw=request.POST.get('pass','')
        if not is_valid_username(username):
            error = "Invalid username format. Please include letters and avoid only numbers."
        else:
            user = authenticate(request, username=username, password=passw)
            if user is not None:
                # find corresponding register row for extra profile info
                try:
                    reg = register.objects.get(uname=username)
                except register.DoesNotExist:
                    reg = None
                auth_login(request, user)
                if reg:
                    request.session['id'] = reg.id
                    request.session['username'] = username
                    request.session['name'] = reg.fname
                    request.session['r'] = reg.rights
                return redirect("/us/")
            else:
                error = "Invalid username or password."
                if pyttsx3:
                    try:
                        engine = pyttsx3.init()
                        engine.say("sorry invalid user")
                        engine.runAndWait()
                    except Exception:
                        # If audio isn't available, ignore and continue
                        pass

    return render(request,"login.html",{"error": error})

def forgot_password(request):
    error = None
    message = None
    reset_link = None  # For development mode display
    if request.method == 'POST':
        email = request.POST.get('email','').strip()
        if not email:
            error = 'Please enter your registered email.'
        else:
            try:
                user = register.objects.get(email=email)
            except register.DoesNotExist:
                user = None
            if not user:
                # don't reveal whether email exists
                message = 'If that email is registered, a reset link has been sent.'
            else:
                token = signing.dumps({'uid': user.id}, salt='password-reset')
                reset_path = reverse('reset_password', args=[token])
                reset_url = request.build_absolute_uri(reset_path)
                subject = 'Password reset for your account'
                html_message = f"<p>Hi {user.fname},</p><p>Use the link below to reset your password. The link expires in 24 hours.</p><p><a href=\"{reset_url}\">Reset password</a></p><p>If the link doesn't work, copy and paste this URL into your browser:</p><p>{reset_url}</p>"
                plain_message = f"Hi {user.fname},\n\nUse the link below to reset your password. The link expires in 24 hours.\n\n{reset_url}\n\nIf you didn't request this, please ignore this email."
                from_email = settings.DEFAULT_FROM_EMAIL
                try:
                    send_mail(subject, plain_message, from_email, [email], html_message=html_message, fail_silently=False)
                    message = 'If that email is registered, a reset link has been sent.'
                    # In development mode with console backend, show the link on the page
                    if settings.DEBUG and settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend':
                        reset_link = reset_url
                        message += ' (Check the console/terminal for the email. Reset link is also shown below for development.)'
                except Exception as e:
                    error_msg = str(e)
                    # In development, show more details
                    if settings.DEBUG:
                        # Provide helpful error message for Gmail authentication issues
                        if '535' in error_msg or 'BadCredentials' in error_msg or 'authentication' in error_msg.lower():
                            error = (
                                'Gmail authentication failed. Common fixes:\n'
                                '1. Use an App Password (not your regular password)\n'
                                '2. Enable 2-Factor Authentication on your Google account\n'
                                '3. Generate App Password at: https://myaccount.google.com/apppasswords\n'
                                '4. Remove spaces from the 16-character App Password\n'
                                'Run: python scripts/test_email.py to test your configuration'
                            )
                        else:
                            error = f'Unable to send email: {error_msg}. Please check your email configuration in settings.py'
                        reset_link = reset_url  # Still show the link in dev mode
                    else:
                        error = 'Unable to send email. Please contact support.'
                    # Log the error for debugging
                    print(f"Email sending error: {error_msg}")
                    print(traceback.format_exc())
    return render(request, 'forgot_password.html', {'error': error, 'message': message, 'reset_link': reset_link})

def reset_password(request, token):
    error = None
    message = None
    try:
        data = signing.loads(token, salt='password-reset', max_age=60*60*24)
        uid = data.get('uid')
    except signing.SignatureExpired:
        return render(request, 'password_reset_expired.html')
    except signing.BadSignature:
        return render(request, 'password_reset_invalid.html')

    try:
        user = register.objects.get(id=uid)
    except register.DoesNotExist:
        return render(request, 'password_reset_invalid.html')

    if request.method == 'POST':
        p1 = request.POST.get('password','')
        p2 = request.POST.get('password2','')
        if not p1 or not p2:
            error = 'Please fill both password fields.'
        elif p1 != p2:
            error = 'Passwords do not match.'
        else:
            register.objects.filter(id=uid).update(password=p1)
            message = 'Password updated successfully. You may now log in.'
            return render(request, 'password_reset_complete.html', {'message': message})

    return render(request, 'reset_password.html', {'error': error, 'token': token})

def admin_login(request):
    error = None
    if request.method=="POST":
        username=request.POST.get('username','').strip()
        passw=request.POST.get('pass','')
        if not is_valid_username(username):
            error = "Invalid username format. Please include letters and avoid only numbers."
        else:
            user = authenticate(request, username=username, password=passw)
            if user is not None:
                try:
                    reg = register.objects.get(uname=username)
                except register.DoesNotExist:
                    reg = None
                # ensure user has admin rights in register table
                if reg and reg.rights == 'admin':
                    auth_login(request, user)
                    request.session['id'] = reg.id
                    request.session['username'] = username
                    request.session['name'] = reg.fname
                    request.session['r'] = reg.rights
                    return redirect("/ap/")
                else:
                    error = "Invalid administrator credentials."
            else:
                error = "Invalid administrator credentials."
                engine=pyttsx3.init()
                msg="sorry invalid admin credentials"
                engine.say(msg)
                try:
                    engine.runAndWait()
                except Exception:
                 pass # Handle potential errors gracefully

    return render(request,"admin_login.html",{"error": error})
def user(request):
    srec=category.objects.all()
    name=request.session['name']
    return render(request,"user2.html",{"srec":srec,"name":name})
def book(request,id):
    cdate=date.today()
    max_bno=schemeapp.objects.aggregate(max_bno=Coalesce(Max('ano'),Value(0)))['max_bno']
    mbno=int(max_bno)+1
    n=request.session['name']
    id1=request.session['id']
    srec=schemesadd.objects.filter(id=id)
    for j in srec:
        sn=j.sname
        ch=j.scode
        sa=j.samount
        a=j.pamount
        b=j.mamount
        c=j.itype
    if request.method=="POST":
        ba=schemeapp(ano=mbno,adate=cdate,userid=id1,uname=n,samount=sa,sname=sn,scode=ch,pamount=a,mamount=b,ldate=cdate,itype=c)
        ba.save()

        engine = pyttsx3.init()
        msg = "Booked"
        engine.say(msg)
        engine.runAndWait()
        return redirect('/us/')
    return render(request,"bookscheme.html",{"mbno":mbno,"cdate":cdate,"sn":sn,"ch":ch,"sa":sa,"a":a,"b":b,"c":c,"n":n})
def adminpage(request):
    schemes=schemesadd.objects.count()
    cate=category.objects.count()
    us=register.objects.filter(rights='user').count()
    return render(request, "adminpage.html",{"schemes":schemes,"cate":cate,"us":us})
def adminviewbooking(request):
    brec = schemeapp.objects.filter(status='New Booking')
    return render(request, "viewapp.html", {"brec": brec})
def uservievbooking(request):
    id=request.session['id']
    brec=schemeapp.objects.filter(userid=id)

    return render(request,"userviewapp.html",{"brec":brec})
def adminapprove(request,id):
    schemeapp.objects.filter(id=id).update(status='Accepted')
    return redirect("/aap/")
def adminreject(request, id):
    schemeapp.objects.filter(id=id).update(status='Rejected')
    return redirect("/aap/")
def changepass(request):
    if request.method=="POST":
        a = request.POST.get('t1')
        b = request.POST.get('t2')
        c = request.POST.get('t3')
        user = request.user
        if not user.is_authenticated:
            return redirect('/ul/')
        if not user.check_password(a):
            engine = pyttsx3.init()
            msg = "sorry invalid password"
            engine.say(msg)
            try:
                engine.runAndWait()
            except Exception:
                pass
        else:
            if b == c:
                user.set_password(b)
                user.save()
                try:
                    reg = register.objects.get(uname=user.username)
                    reg.password = ''
                    reg.save()
                except Exception:
                    pass
                engine = pyttsx3.init()
                msg = "Successfully changed"
                engine.say(msg)
                try:
                    engine.runAndWait()
                except Exception:
                    pass
                return redirect("/us/")
            else:
                engine = pyttsx3.init()
                msg = "sorry password mismatch"
                engine.say(msg)
                try:
                    engine.runAndWait()
                except Exception:
                    pass
    return render(request,"changepass.html")
def payment(request,id):
    brec = schemeapp.objects.filter(id=id)
    return render(request,"payment.html",{"brec":brec})
def userviewpol(request):
    id = request.session['id']
    brec = schemeapp.objects.filter(userid=id,status__in=['Accepted','Due','Pending'])
    return render(request,"userviewpol.html",{"brec":brec})

def changedue(request):
    brec = schemeapp.objects.filter(status__in=['Accepted','Due','Pending'])
    return render(request, "viewpol.html", {"brec": brec})
def admindue(request, id):
    schemeapp.objects.filter(id=id).update(status='Due')
    return redirect("/avp/")
def payed(request, id):
    schemeapp.objects.filter(id=id).update(status='Pending',ldate=date.today())
    return redirect("/uvp/")
def viewuser(request):
    brec = register.objects.filter(rights="user")
    return render(request, "viewuser.html", {"brec": brec})
def dltuser(request,id):
    u=register.objects.get(id=id)
    u.delete()
    return redirect("/vu/")
def addcat(request):
    if request.method=="POST":
        a = request.POST.get('t1')
        sa=category(cname=a)
        sa.save()
        return redirect("/ap/")
    return render(request,"addcat.html")
def viewcat(request):
    brec = category.objects.all()
    return render(request, "viewcat.html", {"brec": brec})
def dltcat(request,id):
    u = category.objects.get(id=id)
    u.delete()
    return redirect("/vc/")
def viewuser1(request,id):
    brec=category.objects.filter(id=id)
    for j in brec:
        name=j.cname
    srec=schemesadd.objects.filter(itype=name)
    return render(request,"viewser1.html",{"srec":srec})
def accpay(request,id):
    schemeapp.objects.filter(id=id).update(status='Accepted', adate=date.today())
    return redirect('/avp/')

def close(request,id):
     u = schemeapp.objects.get(id=id)
     u.delete()
     return redirect("/avp/")

def submit_claim(request):
    if request.method == "POST":
        policy_id = request.POST.get('policy_id')
        claim_type = request.POST.get('claim_type')
        claim_amount = request.POST.get('claim_amount')
        incident_date = request.POST.get('incident_date')
        description = request.POST.get('description')
        supporting_docs = request.FILES.get('supporting_documents')
        
        user_id = request.session['id']
        username = request.session['username']
        
        # Get policy details
        policy = schemeapp.objects.get(id=policy_id)
        
        new_claim = claim(
            policy_id=policy,
            user_id=user_id,
            username=username,
            claim_type=claim_type,
            claim_amount=claim_amount,
            incident_date=incident_date,
            description=description,
            supporting_documents=supporting_docs
        )
        new_claim.save()
        
        engine = pyttsx3.init()
        msg = "Claim submitted successfully"
        engine.say(msg)
        engine.runAndWait()
        return redirect("/uvp/")
    
    # Get user's active policies for dropdown
    user_id = request.session['id']
    policies = schemeapp.objects.filter(userid=user_id, status__in=['Accepted', 'Pending'])
    return render(request, "submit_claim.html", {"policies": policies})

def user_claims(request):
    user_id = request.session['id']
    claims = claim.objects.filter(user_id=user_id).order_by('-submission_date')
    return render(request, "user_claims.html", {"claims": claims})

def admin_claims(request):
    claims = claim.objects.all().order_by('-submission_date')
    return render(request, "admin_claims.html", {"claims": claims})

def process_claim(request, claim_id):
    if request.method == "POST":
        status = request.POST.get('status')
        admin_notes = request.POST.get('admin_notes')
        approved_amount = request.POST.get('approved_amount')
        
        claim_obj = claim.objects.get(claim_id=claim_id)
        claim_obj.status = status
        claim_obj.admin_notes = admin_notes
        claim_obj.processed_date = date.today()
        
        if approved_amount:
            claim_obj.approved_amount = approved_amount
        
        claim_obj.save()
        
        engine = pyttsx3.init()
        msg = f"Claim {status} successfully"
        engine.say(msg)
        engine.runAndWait()
        return redirect("/ac/")
    
    claim_obj = claim.objects.get(claim_id=claim_id)
    return render(request, "process_claim.html", {"claim": claim_obj})

def download_admin_report_pdf(request):
    """Generate a comprehensive PDF report with all relevant admin dashboard details"""
    # Check if user is admin
    if not request.user.is_authenticated:
        return HttpResponseForbidden("Authentication required")
    
    # Check if user has admin rights
    try:
        reg = register.objects.get(uname=request.user.username)
        if reg.rights != 'admin':
            return HttpResponseForbidden("Admin access required")
    except register.DoesNotExist:
        return HttpResponseForbidden("Admin access required")
    
    try:
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import inch
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    except ImportError:
        return HttpResponse("ReportLab is required. Install with: pip install reportlab", status=500)
    
    # Create PDF buffer
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, 
                           rightMargin=40, leftMargin=40, 
                           topMargin=40, bottomMargin=40)
    
    # Container for the 'Flowable' elements
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=10,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=12,
        spaceBefore=20
    )
    
    # Title
    title = Paragraph("Insurance Management System - Admin Report", title_style)
    elements.append(title)
    
    # Report Date
    date_text = f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    date_para = Paragraph(date_text, styles['Normal'])
    elements.append(date_para)
    elements.append(Spacer(1, 0.3*inch))
    
    # Section 1: Summary Statistics
    elements.append(Paragraph("Summary Statistics", heading_style))
    
    total_schemes = schemesadd.objects.count()
    total_categories = category.objects.count()
    total_users = register.objects.filter(rights='user').count()
    total_applications = schemeapp.objects.count()
    total_claims = claim.objects.count()
    accepted_applications = schemeapp.objects.filter(status='Accepted').count()
    pending_applications = schemeapp.objects.filter(status__in=['New Booking', 'Pending']).count()
    total_claim_amount = claim.objects.aggregate(Sum('claim_amount'))['claim_amount__sum'] or 0
    
    # Create summary statistics table
    stats_data = [
        ['Metric', 'Count'],
        ['Total Schemes', str(total_schemes)],
        ['Total Categories', str(total_categories)],
        ['Total Users', str(total_users)],
        ['Total Applications', str(total_applications)],
        ['Accepted Applications', str(accepted_applications)],
        ['Pending Applications', str(pending_applications)],
        ['Total Claims', str(total_claims)],
        ['Total Claim Amount', f'₹{total_claim_amount:,}'],
    ]
    
    stats_table = Table(stats_data, colWidths=[4*inch, 2*inch])
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    elements.append(stats_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Section 2: Categories
    elements.append(PageBreak())
    elements.append(Paragraph("Categories", heading_style))
    
    categories = category.objects.all()
    if categories.exists():
        cat_data = [['#', 'Category Name']]
        for idx, cat in enumerate(categories, 1):
            cat_data.append([str(idx), cat.cname])
        
        cat_table = Table(cat_data, colWidths=[0.5*inch, 5.5*inch])
        cat_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        elements.append(cat_table)
    else:
        elements.append(Paragraph("No categories found", styles['Normal']))
    elements.append(Spacer(1, 0.2*inch))
    
    # Section 3: Insurance Schemes
    elements.append(PageBreak())
    elements.append(Paragraph("Insurance Schemes", heading_style))
    
    schemes = schemesadd.objects.all()
    if schemes.exists():
        scheme_data = [['Scheme Name', 'Code', 'Amount', 'Premium', 'Maturity', 'Type', 'Period']]
        for scheme in schemes:
            scheme_data.append([
                scheme.sname[:20] + '...' if len(scheme.sname) > 20 else scheme.sname,
                scheme.scode,
                f'₹{scheme.samount:,}',
                f'₹{scheme.pamount:,}',
                f'₹{scheme.mamount:,}',
                scheme.itype[:15] if scheme.itype else 'N/A',
                str(scheme.cperiod) if scheme.cperiod else 'N/A'
            ])
        
        scheme_table = Table(scheme_data, colWidths=[1.5*inch, 0.8*inch, 0.9*inch, 0.9*inch, 0.9*inch, 1*inch, 0.8*inch])
        scheme_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (2, 1), (4, -1), 'RIGHT'),  # Right align amounts
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        elements.append(scheme_table)
    else:
        elements.append(Paragraph("No schemes found", styles['Normal']))
    elements.append(Spacer(1, 0.2*inch))
    
    # Section 4: Users
    elements.append(PageBreak())
    elements.append(Paragraph("Users", heading_style))
    
    users = register.objects.filter(rights='user').order_by('id')
    if users.exists():
        user_data = [['#', 'Name', 'Username', 'Email', 'Phone', 'DOB']]
        for idx, user in enumerate(users, 1):
            user_data.append([
                str(idx),
                user.fname[:20] if len(user.fname) > 20 else user.fname,
                user.uname[:15] if len(user.uname) > 15 else user.uname,
                user.email[:25] if len(user.email) > 25 else user.email,
                str(user.phn)[:12] if user.phn else 'N/A',
                str(user.dob) if user.dob else 'N/A'
            ])
        
        user_table = Table(user_data, colWidths=[0.4*inch, 1.2*inch, 1*inch, 1.5*inch, 1*inch, 1.3*inch])
        user_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        elements.append(user_table)
    else:
        elements.append(Paragraph("No users found", styles['Normal']))
    elements.append(Spacer(1, 0.2*inch))
    
    # Section 5: Applications
    elements.append(PageBreak())
    elements.append(Paragraph("Scheme Applications", heading_style))
    
    applications = schemeapp.objects.all().order_by('-adate')
    if applications.exists():
        app_data = [['App #', 'Scheme', 'User', 'Date', 'Amount', 'Status']]
        for app in applications:
            app_data.append([
                str(app.ano),
                app.sname[:20] + '...' if len(app.sname) > 20 else app.sname,
                app.uname[:15] if len(app.uname) > 15 else app.uname,
                str(app.adate) if app.adate else 'N/A',
                f'₹{app.samount:,}',
                app.status[:12] if app.status else 'N/A'
            ])
        
        app_table = Table(app_data, colWidths=[0.8*inch, 1.5*inch, 1.2*inch, 1*inch, 1*inch, 1.3*inch])
        app_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (4, 1), (4, -1), 'RIGHT'),  # Right align amount
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        elements.append(app_table)
    else:
        elements.append(Paragraph("No applications found", styles['Normal']))
    elements.append(Spacer(1, 0.2*inch))
    
    # Section 6: Claims
    elements.append(PageBreak())
    elements.append(Paragraph("Claims", heading_style))
    
    claims = claim.objects.all().order_by('-submission_date')
    if claims.exists():
        claim_data = [['Claim ID', 'Type', 'User', 'Amount', 'Status', 'Date']]
        for clm in claims:
            claim_data.append([
                str(clm.claim_id),
                clm.claim_type[:15] if clm.claim_type else 'N/A',
                clm.username[:15] if len(clm.username) > 15 else clm.username,
                f'₹{clm.claim_amount:,}',
                clm.status[:12] if clm.status else 'N/A',
                str(clm.submission_date) if clm.submission_date else 'N/A'
            ])
        
        claim_table = Table(claim_data, colWidths=[0.8*inch, 1.2*inch, 1.2*inch, 1*inch, 1*inch, 1.2*inch])
        claim_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (3, 1), (3, -1), 'RIGHT'),  # Right align amount
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        elements.append(claim_table)
    else:
        elements.append(Paragraph("No claims found", styles['Normal']))
    
    # Footer
    elements.append(Spacer(1, 0.3*inch))
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.grey,
        alignment=TA_CENTER
    )
    footer = Paragraph("End of Report - Insurance Management System", footer_style)
    elements.append(footer)
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    
    # Create HTTP response
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="admin_report.pdf"'
    return response
