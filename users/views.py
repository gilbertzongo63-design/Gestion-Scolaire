from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse

from academic.models import Absence, Course, Exam, Grade, ReportCard, Student, Teacher
from administration.models import Payment, Scholarship
from communication.models import InternalMessage, Notification
from .forms import UserLoginForm, UserPasswordChangeForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect('users:dashboard')

    form = UserLoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        messages.success(request, 'Connexion réussie.')
        return redirect(request.GET.get('next') or reverse('users:dashboard'))

    return render(request, 'auth/login.html', {'form': form})


def signup_view(request):
    from .forms import UserSignupForm

    if request.user.is_authenticated:
        return redirect('users:dashboard')

    form = UserSignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        messages.success(request, 'Inscription réussie. Veuillez vous connecter.')
        return redirect('users:login')

    return render(request, 'auth/signup.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'Vous avez été déconnecté.')
    return redirect('users:login')


@login_required
def dashboard(request):
    user = request.user

    if user.is_admin():
        return render(
            request,
            'dashboards/admin_dashboard.html',
            {
                'total_students': Student.objects.count(),
                'total_teachers': Teacher.objects.count(),
                'total_courses': Course.objects.count(),
                'total_payments': Payment.objects.count(),
                'total_scholarships': Scholarship.objects.count(),
                'unread_messages': InternalMessage.objects.filter(recipient=user, read=False).count(),
                'notifications': Notification.objects.filter(recipient=user, sent=False).count(),
            },
        )

    if user.is_teacher():
        teacher = Teacher.objects.filter(user=user).first()
        teacher_courses = Course.objects.filter(teacher=teacher)
        teacher_exams = Exam.objects.filter(course__teacher=teacher)
        return render(
            request,
            'dashboards/teacher_dashboard.html',
            {
                'teacher': teacher,
                'courses_count': teacher_courses.count(),
                'exams_count': teacher_exams.count(),
                'grades_count': Grade.objects.filter(exam__course__teacher=teacher).count(),
                'messages_count': InternalMessage.objects.filter(recipient=user, read=False).count(),
            },
        )

    if user.is_student():
        student = Student.objects.filter(user=user).first()
        grades_count = Grade.objects.filter(student=student).count() if student else 0
        absences_count = Absence.objects.filter(student=student).count() if student else 0
        report_cards_count = ReportCard.objects.filter(student=student).count() if student else 0
        return render(
            request,
            'dashboards/student_dashboard.html',
            {
                'student': student,
                'grades_count': grades_count,
                'absences_count': absences_count,
                'report_cards_count': report_cards_count,
            },
        )

    if user.is_parent():
        children = Student.objects.filter(parents=user).select_related('user')
        return render(
            request,
            'dashboards/parent_dashboard.html',
            {
                'my_children': children,
                'total_children': children.count(),
            },
        )

    return render(request, 'dashboards/admin_dashboard.html', {'total_students': Student.objects.count()})


@login_required
def profile(request):
    return render(request, 'auth/profile.html')


@login_required
def change_password(request):
    form = UserPasswordChangeForm(user=request.user, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        update_session_auth_hash(request, form.user)
        messages.success(request, 'Votre mot de passe a bien été modifié.')
        return redirect('users:profile')

    return render(request, 'auth/change_password.html', {'form': form})
