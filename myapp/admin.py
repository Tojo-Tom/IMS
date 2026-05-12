from django.contrib import admin, messages
from django.http import HttpResponse, HttpResponseForbidden
from django.urls import path, reverse
from django.utils.html import format_html
import io

from myapp.models import register,schemesadd,schemeapp,category


def export_all_users_pdf_view(request):
    """Admin-protected view to export all register rows to a single PDF.
    Visible/usable only by superusers.
    """
    if not request.user.is_active or not request.user.is_staff:
        return HttpResponseForbidden("Forbidden")
    if not request.user.is_superuser:
        messages.error(request, "You do not have permission to download PDFs.")
        return HttpResponseForbidden("Forbidden")
    qs = register.objects.all()
    return export_users_pdf(None, request, qs)


# Admin action: export selected users and their plans to a PDF
def export_users_pdf(modeladmin, request, queryset):
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
    except Exception:
        messages.error(request, "ReportLab is required to export PDFs. Install with: pip install reportlab")
        return

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 40

    for reg in queryset:
        p.setFont("Helvetica-Bold", 14)
        p.drawString(40, y, f"User ID: {reg.id} - {reg.fname}")
        y -= 20

        p.setFont("Helvetica", 11)
        lines = [
            f"Name: {reg.fname}",
            f"Username: {reg.uname}",
            f"Email: {reg.email}",
            f"Phone: {reg.phn}",
            f"Address: {reg.address}",
            f"Aadhar: {reg.aadhar}",
            f"DOB: {reg.dob}",
            f"Rights: {reg.rights}",
        ]
        for ln in lines:
            p.drawString(50, y, ln)
            y -= 16

        # Related plans (schemeapp) — stored with userid integer reference
        apps = schemeapp.objects.filter(userid=reg.id)
        if apps.exists():
            p.setFont("Helvetica-Bold", 12)
            p.drawString(50, y, "Plans:")
            y -= 16
            for app in apps:
                p.setFont("Helvetica", 10)
                plan_lines = [
                    f"Plan ANO: {app.ano} | {app.sname} ({app.scode})",
                    f"  Amounts - SAmount: {app.samount} | PAmount: {app.pamount} | MAmount: {app.mamount}",
                    f"  Dates - Applied: {app.adate} | Ldate: {app.ldate}",
                    f"  Type: {app.itype} | Status: {app.status}",
                ]
                for pl in plan_lines:
                    p.drawString(60, y, pl)
                    y -= 14
                y -= 6
        else:
            p.drawString(50, y, "Plans: None")
            y -= 16

        # Separator and page break handling
        p.line(40, y, width - 40, y)
        y -= 20
        if y < 120:
            p.showPage()
            y = height - 40

    p.save()
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="users_export.pdf"'
    return response


class registeradmin(admin.ModelAdmin):
    list_display = ('id','fname','address','email','phn','aadhar','dob','photo','uname','password','rights','download_link')
    actions = [export_users_pdf]
    export_users_pdf.short_description = "Export selected users and plans to PDF"

    def get_list_display(self, request):
        base = ('id','fname','address','email','phn','aadhar','dob','photo','uname','password','rights')
        if request.user.is_superuser:
            return base + ('download_link',)
        return base

    class Media:
        css = {
            'all': ('admin/css/custom_admin.css',)
        }

    def download_link(self, obj):
        try:
            url = reverse('admin:myapp_register_export_pdf', args=[obj.id])
            # open in new tab and have a client-side confirmation
            return format_html(
                '<a class="download-btn button" href="{}" target="_blank" rel="noopener noreferrer" onclick="return confirm(\'Download PDF for {}?\')">\u2B07 Download</a>',
                url, obj.fname
            )
        except Exception:
            return '-'
    download_link.short_description = 'Download PDF'

    # Add a custom admin URL for per-user PDF export
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('<int:object_id>/export_pdf/', self.admin_site.admin_view(self.export_single_user_pdf), name='myapp_register_export_pdf'),
        ]
        return custom_urls + urls

    def export_single_user_pdf(self, request, object_id):
        # Only allow superusers to export per-user PDFs
        if not request.user.is_superuser:
            messages.error(request, "You do not have permission to download PDFs.")
            return HttpResponseForbidden("Forbidden")
        qs = register.objects.filter(id=object_id)
        if not qs.exists():
            messages.error(request, "User not found")
            return HttpResponse(status=404)
        # Reuse the bulk export function by sending a single-item queryset
        try:
            return export_users_pdf(self, request, qs)
        except Exception as e:
            messages.error(request, f"Error generating PDF: {e}")
            return HttpResponse(status=500)

admin.site.register(register,registeradmin)
class schemesaddadmin(admin.ModelAdmin):
    list_display = ('id','scode','sname','desc','samount','cdetails','mamount','pamount','mode','cperiod','plimits',
                    'exclu',
                    'dreq','photo','email','itype')
admin.site.register(schemesadd,schemesaddadmin)
class bookadmin(admin.ModelAdmin):
    list_display = ('id','ano','adate','userid','uname','samount','sname','scode','pamount','mamount','ldate','itype')
admin.site.register(schemeapp,bookadmin)
class cadmin(admin.ModelAdmin):
    list_display = ('id','cname')
admin.site.register(category,cadmin)