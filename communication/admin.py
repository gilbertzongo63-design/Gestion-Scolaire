import csv

from django.contrib import admin
from django.http import HttpResponse

from .models import InternalMessage, Notification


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


@admin.register(InternalMessage)
class InternalMessageAdmin(admin.ModelAdmin):
    list_display = ("subject", "sender", "recipient", "sent_at", "read")
    search_fields = ("subject", "body", "sender__username", "recipient__username")
    list_filter = ("read", "sent_at")
    actions = (export_as_csv,)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("title", "recipient", "channel", "sent", "created_at")
    search_fields = ("title", "message", "recipient__username")
    list_filter = ("channel", "sent", "created_at")
    actions = (export_as_csv,)
