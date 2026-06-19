import csv

from django.contrib import admin
from django.http import HttpResponse

from .models import Enrollment, Payment, Scholarship, StaffMember


@admin.action(description="Exporter la sélection en CSV")
def export_as_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="{modeladmin.model._meta.model_name}.csv"'
    writer = csv.writer(response)

    fields = [field for field in modeladmin.model._meta.fields]
    writer.writerow([field.verbose_name for field in fields])
    for obj in queryset:
        writer.writerow([getattr(obj, field.name) for field in fields])

    return response


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "school_class", "enrollment_date", "status")
    search_fields = ("student__user__first_name", "student__user__last_name", "school_class__name")
    list_filter = ("status", "school_class", "enrollment_date")
    actions = (export_as_csv,)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("student", "amount", "due_date", "paid_date", "status", "reference")
    search_fields = ("student__user__first_name", "student__user__last_name", "reference")
    list_filter = ("status", "due_date", "paid_date")
    actions = (export_as_csv,)


@admin.register(Scholarship)
class ScholarshipAdmin(admin.ModelAdmin):
    list_display = ("student", "label", "amount", "awarded_date", "active")
    search_fields = ("student__user__first_name", "student__user__last_name", "label")
    list_filter = ("active", "awarded_date")
    actions = (export_as_csv,)


@admin.register(StaffMember)
class StaffMemberAdmin(admin.ModelAdmin):
    list_display = ("user", "position", "hire_date", "active")
    search_fields = ("user__first_name", "user__last_name", "user__username", "position")
    list_filter = ("active", "position")
    actions = (export_as_csv,)
