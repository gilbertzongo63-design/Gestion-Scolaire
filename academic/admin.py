import csv

from django.contrib import admin
from django.http import HttpResponse

from .models import Absence, Class, Course, Exam, Grade, ReportCard, Student, Teacher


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


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("user", "date_of_birth", "address")
    search_fields = ("user__first_name", "user__last_name", "user__username", "address")
    filter_horizontal = ("parents",)
    actions = (export_as_csv,)


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ("user", "specialty")
    search_fields = ("user__first_name", "user__last_name", "user__username", "specialty")
    actions = (export_as_csv,)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("name", "teacher")
    search_fields = ("name", "teacher__user__first_name", "teacher__user__last_name")
    list_filter = ("teacher",)
    actions = (export_as_csv,)


@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ("name", "year")
    search_fields = ("name",)
    list_filter = ("year",)
    filter_horizontal = ("students", "courses")
    actions = (export_as_csv,)


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "school_class", "exam_date", "max_score")
    search_fields = ("title", "course__name", "school_class__name")
    list_filter = ("course", "school_class", "exam_date")
    actions = (export_as_csv,)


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ("student", "exam", "score", "created_at")
    search_fields = ("student__user__first_name", "student__user__last_name", "exam__title")
    list_filter = ("exam__course", "exam__school_class", "created_at")
    actions = (export_as_csv,)


@admin.register(Absence)
class AbsenceAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "absence_date", "justified")
    search_fields = ("student__user__first_name", "student__user__last_name", "reason")
    list_filter = ("course", "justified", "absence_date")
    actions = (export_as_csv,)


@admin.register(ReportCard)
class ReportCardAdmin(admin.ModelAdmin):
    list_display = ("student", "school_class", "period", "average", "rank", "generated_at")
    search_fields = ("student__user__first_name", "student__user__last_name", "school_class__name")
    list_filter = ("school_class", "period", "generated_at")
    actions = (export_as_csv,)
