from django.urls import path
from . import views

app_name = "academic"

urlpatterns = [
    path("", views.home, name="home"),
    path("students/", views.student_list, name="student_list"),
    path("teachers/", views.teacher_list, name="teacher_list"),
    path("courses/", views.course_list, name="course_list"),
    path("courses/create/", views.course_create, name="course_create"),
    path("courses/<int:pk>/edit/", views.course_update, name="course_update"),
    path("courses/<int:pk>/delete/", views.course_delete, name="course_delete"),
    path("classes/", views.class_list, name="class_list"),
    path("classes/create/", views.class_create, name="class_create"),
    path("classes/<int:pk>/edit/", views.class_update, name="class_update"),
    path("classes/<int:pk>/delete/", views.class_delete, name="class_delete"),
    path("exams/", views.exam_list, name="exam_list"),
    path("exams/create/", views.exam_create, name="exam_create"),
    path("exams/<int:pk>/edit/", views.exam_update, name="exam_update"),
    path("exams/<int:pk>/delete/", views.exam_delete, name="exam_delete"),
    path("grades/", views.grade_list, name="grade_list"),
    path("grades/create/", views.grade_create, name="grade_create"),
    path("grades/<int:pk>/edit/", views.grade_update, name="grade_update"),
    path("grades/<int:pk>/delete/", views.grade_delete, name="grade_delete"),
    path("absences/", views.absence_list, name="absence_list"),
    path("absences/report/", views.absence_report, name="absence_report"),
    path("absences/<int:pk>/approve/", views.absence_approve, name="absence_approve"),
    path("payments/", views.payment_list, name="payment_list"),
    path("scholarships/", views.scholarship_list, name="scholarship_list"),
    path("messages/", views.message_list, name="message_list"),
    path("notifications/", views.notification_list, name="notification_list"),
    path("report-cards/", views.report_card_list, name="report_card_list"),
    path("report-cards/export/excel/", views.export_report_cards_excel, name="report_cards_excel"),
    path("report-cards/<int:pk>/pdf/", views.report_card_pdf, name="report_card_pdf"),
    path("help/roles/", views.roles_help, name="roles_help"),
]
