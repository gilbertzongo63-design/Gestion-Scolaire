from io import BytesIO

from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse
from django.contrib import messages

from administration.models import Payment, Scholarship
from communication.models import InternalMessage, Notification

from config.permissions import role_required

from .models import Absence, Class, Course, Exam, Grade, ReportCard, Student, Teacher


def home(request):
    from users.models import User
    
    context = {
        'total_users': User.objects.count(),
        'students': User.objects.filter(role='student').count(),
        'teachers': User.objects.filter(role='teacher').count(),
        'parents': User.objects.filter(role='parent').count(),
        'admins': User.objects.filter(role='admin').count(),
        'total_absences': Absence.objects.count(),
        'unjustified_absences': Absence.objects.filter(justified=False).count(),
    }
    return render(request, "academic/home.html", context)


def student_list(request):
    students = Student.objects.select_related("user")
    return render(request, "academic/student_list.html", {"students": students})


def teacher_list(request):
    teachers = Teacher.objects.select_related("user")
    return render(request, "academic/teacher_list.html", {"teachers": teachers})


def course_list(request):
    courses = Course.objects.select_related("teacher__user")
    return render(request, "academic/course_list.html", {"courses": courses})


def class_list(request):
    classes = Class.objects.prefetch_related("students")
    return render(request, "academic/class_list.html", {"classes": classes})


def exam_list(request):
    exams = Exam.objects.select_related("course", "school_class")
    return render(request, "academic/exam_list.html", {"exams": exams})


def grade_list(request):
    grades = Grade.objects.select_related("student__user", "exam__course", "exam__school_class")
    return render(request, "academic/grade_list.html", {"grades": grades})


def absence_list(request):
    absences = Absence.objects.select_related("student__user", "course")
    return render(request, "academic/absence_list.html", {"absences": absences})


@role_required('student')
def absence_report(request):
    from .forms import AbsenceReportForm

    student = Student.objects.filter(user=request.user).first()
    if not student:
        return redirect('academic:absence_list')

    form = AbsenceReportForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        absence = form.save(commit=False)
        absence.student = student
        absence.justified = False
        absence.save()
        return redirect('academic:absence_list')

    return render(request, 'academic/absence_form.html', {'form': form, 'action': 'Signaler une absence'})


@role_required('admin')
def absence_approve(request, pk):
    absence = get_object_or_404(Absence, pk=pk)
    if request.method == 'POST':
        absence.justified = True
        absence.save()
        return redirect('academic:absence_list')

    return render(request, 'academic/absence_approve.html', {'absence': absence})


def payment_list(request):
    payments = Payment.objects.select_related("student__user")
    return render(request, "academic/payment_list.html", {"payments": payments})


def scholarship_list(request):
    scholarships = Scholarship.objects.select_related("student__user")
    return render(request, "academic/scholarship_list.html", {"scholarships": scholarships})


def message_list(request):
    messages = InternalMessage.objects.select_related("sender", "recipient")
    return render(request, "academic/message_list.html", {"messages": messages})


def notification_list(request):
    notifications = Notification.objects.select_related("recipient")
    return render(request, "academic/notification_list.html", {"notifications": notifications})


def report_card_list(request):
    report_cards = ReportCard.objects.select_related("student__user", "school_class")
    return render(request, "academic/report_card_list.html", {"report_cards": report_cards})


def export_report_cards_excel(request):
    try:
        from openpyxl import Workbook
    except ImportError as exc:
        raise Http404("L'export Excel nécessite openpyxl.") from exc

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Bulletins"
    sheet.append(["Étudiant", "Classe", "Période", "Moyenne", "Rang", "Appréciation"])

    report_cards = ReportCard.objects.select_related("student__user", "school_class")
    for report_card in report_cards:
        sheet.append([
            str(report_card.student),
            report_card.school_class.name,
            report_card.get_period_display(),
            report_card.average,
            report_card.rank,
            report_card.appreciation,
        ])

    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    response = HttpResponse(
        output.read(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = 'attachment; filename="bulletins.xlsx"'
    return response


def report_card_pdf(request, pk):
    report_card = get_object_or_404(
        ReportCard.objects.select_related("student__user", "school_class"),
        pk=pk,
    )
    pdf = _minimal_pdf([
        "EduManage - Bulletin scolaire",
        f"Étudiant : {report_card.student}",
        f"Classe : {report_card.school_class}",
        f"Période : {report_card.get_period_display()}",
        f"Moyenne : {report_card.average or '-'}",
        f"Rang : {report_card.rank or '-'}",
        f"Appréciation : {report_card.appreciation or '-'}",
    ])

    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="bulletin-{report_card.pk}.pdf"'
    return response


def _minimal_pdf(lines):
    escaped_lines = [_pdf_escape(line) for line in lines]
    text_commands = ["BT", "/F1 14 Tf", "72 770 Td"]
    for index, line in enumerate(escaped_lines):
        if index:
            text_commands.append("0 -24 Td")
        text_commands.append(f"({line}) Tj")
    text_commands.append("ET")
    stream = "\n".join(text_commands).encode("latin-1", "replace")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
    ]

    pdf = BytesIO()
    pdf.write(b"%PDF-1.4\n")
    offsets = []
    for number, obj in enumerate(objects, start=1):
        offsets.append(pdf.tell())
        pdf.write(f"{number} 0 obj\n".encode())
        pdf.write(obj)
        pdf.write(b"\nendobj\n")

    xref_offset = pdf.tell()
    pdf.write(f"xref\n0 {len(objects) + 1}\n".encode())
    pdf.write(b"0000000000 65535 f \n")
    for offset in offsets:
        pdf.write(f"{offset:010d} 00000 n \n".encode())
    pdf.write(
        f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF".encode()
    )
    return pdf.getvalue()


def _pdf_escape(value):
    return str(value).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


# --- CRUD pour Examens et Notes ---


@role_required('teacher', 'admin')
def exam_create(request):
    from .forms import ExamForm

    form = ExamForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Examen créé.')
        return redirect(reverse('academic:exam_list'))

    return render(request, 'academic/exam_form.html', {'form': form, 'action': 'Créer un examen'})


@role_required('teacher', 'admin')
def exam_update(request, pk):
    from .forms import ExamForm

    exam = get_object_or_404(Exam, pk=pk)
    form = ExamForm(request.POST or None, instance=exam)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Examen mis à jour.')
        return redirect(reverse('academic:exam_list'))

    return render(request, 'academic/exam_form.html', {'form': form, 'action': "Modifier l'examen"})


@role_required('teacher', 'admin')
def exam_delete(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    if request.method == 'POST':
        exam.delete()
        messages.success(request, 'Examen supprimé.')
        return redirect(reverse('academic:exam_list'))

    return render(request, 'academic/exam_confirm_delete.html', {'object': exam})


@role_required('teacher', 'admin')
def grade_create(request):
    from .forms import GradeForm

    form = GradeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Note enregistrée.')
        return redirect(reverse('academic:grade_list'))

    return render(request, 'academic/grade_form.html', {'form': form, 'action': 'Enregistrer une note'})


@role_required('teacher', 'admin')
def grade_update(request, pk):
    from .forms import GradeForm

    grade = get_object_or_404(Grade, pk=pk)
    form = GradeForm(request.POST or None, instance=grade)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Note mise à jour.')
        return redirect(reverse('academic:grade_list'))

    return render(request, 'academic/grade_form.html', {'form': form, 'action': 'Modifier la note'})


@role_required('teacher', 'admin')
def grade_delete(request, pk):
    grade = get_object_or_404(Grade, pk=pk)
    if request.method == 'POST':
        grade.delete()
        messages.success(request, 'Note supprimée.')
        return redirect(reverse('academic:grade_list'))

    return render(request, 'academic/grade_confirm_delete.html', {'object': grade})


# --- CRUD pour Course ---


@role_required('teacher', 'admin')
def course_create(request):
    from django import forms

    class CourseForm(forms.ModelForm):
        class Meta:
            model = Course
            fields = ['name', 'teacher', 'description']

    form = CourseForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Cours créé.')
        return redirect(reverse('academic:course_list'))

    return render(request, 'academic/course_form.html', {'form': form, 'action': 'Créer un cours'})


@role_required('teacher', 'admin')
def course_update(request, pk):
    from django import forms

    course = get_object_or_404(Course, pk=pk)

    class CourseForm(forms.ModelForm):
        class Meta:
            model = Course
            fields = ['name', 'teacher', 'description']

    form = CourseForm(request.POST or None, instance=course)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Cours mis à jour.')
        return redirect(reverse('academic:course_list'))

    return render(request, 'academic/course_form.html', {'form': form, 'action': "Modifier le cours"})


@role_required('teacher', 'admin')
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        course.delete()
        messages.success(request, 'Cours supprimé.')
        return redirect(reverse('academic:course_list'))

    return render(request, 'academic/course_confirm_delete.html', {'object': course})


# --- CRUD pour Class ---


@role_required('admin')
def class_create(request):
    from django import forms

    class ClassForm(forms.ModelForm):
        class Meta:
            model = Class
            fields = ['name', 'year', 'students', 'courses']

    form = ClassForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Classe créée.')
        return redirect(reverse('academic:class_list'))

    return render(request, 'academic/class_form.html', {'form': form, 'action': 'Créer une classe'})


@role_required('admin')
def class_update(request, pk):
    from django import forms

    klass = get_object_or_404(Class, pk=pk)

    class ClassForm(forms.ModelForm):
        class Meta:
            model = Class
            fields = ['name', 'year', 'students', 'courses']

    form = ClassForm(request.POST or None, instance=klass)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Classe mise à jour.')
        return redirect(reverse('academic:class_list'))

    return render(request, 'academic/class_form.html', {'form': form, 'action': "Modifier la classe"})


@role_required('admin')
def class_delete(request, pk):
    klass = get_object_or_404(Class, pk=pk)
    if request.method == 'POST':
        klass.delete()
        messages.success(request, 'Classe supprimée.')
        return redirect(reverse('academic:class_list'))

    return render(request, 'academic/class_confirm_delete.html', {'object': klass})


# --- Aide roles/permissions ---


def roles_help(request):
    return render(request, 'academic/roles_help.html')
