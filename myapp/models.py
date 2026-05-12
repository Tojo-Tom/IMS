from django.db import models
from datetime import date
# Create your models here.
class register(models.Model):
    fname=models.CharField(max_length=50)
    address = models.CharField(max_length=300)
    email=models.CharField(max_length=50)
    phn=models.CharField(max_length=12)
    aadhar= models.CharField(max_length=12)
    dob= models.CharField(max_length=12)
    photo = models.ImageField(upload_to='images/')
    uname= models.CharField(max_length=50)
    password = models.CharField(max_length=50)
    rights=models.CharField(max_length=15,default='user')

class schemesadd(models.Model):
    scode=models.CharField(max_length=50)
    sname = models.CharField(max_length=100)
    desc = models.CharField(max_length=300)
    samount=models.IntegerField()
    cdetails = models.CharField(max_length=300)
    mamount = models.IntegerField()
    pamount = models.IntegerField()
    mode = models.CharField(max_length=50)
    cperiod = models.CharField(max_length=50)
    plimits = models.CharField(max_length=300)
    exclu = models.CharField(max_length=300)
    dreq = models.CharField(max_length=300)
    photo = models.ImageField(upload_to='images/')
    email = models.CharField(max_length=300)
    itype = models.CharField(max_length=50)
class schemeapp(models.Model):
    ano=models.IntegerField()
    adate=models.DateField(default=date.today)
    userid= models.IntegerField()
    uname=models.CharField(max_length=50)
    samount=models.IntegerField()
    sname=models.CharField(max_length=50)
    scode=models.CharField(max_length=50)
    pamount=models.IntegerField()
    mamount=models.IntegerField()
    ldate=models.DateField()
    itype=models.CharField(max_length=50)
    status = models.CharField(max_length=20, default='New Booking')
class category(models.Model):
    cname=models.CharField(max_length=50)

class claim(models.Model):
    claim_id = models.AutoField(primary_key=True)
    policy_id = models.ForeignKey(schemeapp, on_delete=models.CASCADE)
    user_id = models.IntegerField()
    username = models.CharField(max_length=50)
    claim_type = models.CharField(max_length=100)
    claim_amount = models.IntegerField()
    incident_date = models.DateField()
    description = models.TextField()
    supporting_documents = models.FileField(upload_to='claims/', blank=True, null=True)
    status = models.CharField(max_length=20, default='Submitted')
    submission_date = models.DateField(default=date.today)
    processed_date = models.DateField(blank=True, null=True)
    admin_notes = models.TextField(blank=True, null=True)
    approved_amount = models.IntegerField(blank=True, null=True)



