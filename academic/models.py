from django.conf import settings
from django.db import models


class Student(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date_of_birth = models.DateField("Date de naissance")
    address = models.CharField("Adresse", max_length=255, blank=True)
    parents = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="children",
        verbose_name="Parents",
    )

    class Meta:
        verbose_name = "Étudiant"
        verbose_name_plural = "Étudiants"

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}"


class Teacher(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    specialty = models.CharField("Spécialité", max_length=100, blank=True)

    class Meta:
        verbose_name = "Enseignant"
        verbose_name_plural = "Enseignants"

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}"


class Course(models.Model):
    name = models.CharField("Nom du cours", max_length=100)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    description = models.TextField("Description", blank=True)

    class Meta:
        verbose_name = "Cours"
        verbose_name_plural = "Cours"

    def __str__(self):
        return self.name


class Class(models.Model):
    name = models.CharField("Nom de la classe", max_length=50)
    year = models.IntegerField("Année")
    students = models.ManyToManyField(Student, blank=True, verbose_name="Étudiants")
    courses = models.ManyToManyField(Course, blank=True, verbose_name="Cours")

    class Meta:
        verbose_name = "Classe"
        verbose_name_plural = "Classes"

    def __str__(self):
        return f"{self.name} ({self.year})"


class Exam(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name="Cours")
    school_class = models.ForeignKey(Class, on_delete=models.CASCADE, verbose_name="Classe")
    title = models.CharField("Titre", max_length=150)
    exam_date = models.DateField("Date de l'examen")
    max_score = models.DecimalField("Note maximale", max_digits=5, decimal_places=2, default=20)

    class Meta:
        verbose_name = "Examen"
        verbose_name_plural = "Examens"
        ordering = ["-exam_date", "course__name"]

    def __str__(self):
        return f"{self.title} - {self.course}"


class Grade(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, verbose_name="Étudiant")
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, verbose_name="Examen")
    score = models.DecimalField("Note obtenue", max_digits=5, decimal_places=2)
    comment = models.TextField("Appréciation", blank=True)
    created_at = models.DateTimeField("Date de saisie", auto_now_add=True)

    class Meta:
        verbose_name = "Note"
        verbose_name_plural = "Notes"
        unique_together = ("student", "exam")
        ordering = ["exam", "student__user__last_name"]

    def __str__(self):
        return f"{self.student} - {self.exam}: {self.score}"


class Absence(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, verbose_name="Étudiant")
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Cours")
    absence_date = models.DateField("Date d'absence")
    reason = models.CharField("Motif", max_length=255, blank=True)
    justified = models.BooleanField("Justifiée", default=False)

    class Meta:
        verbose_name = "Absence"
        verbose_name_plural = "Absences"
        ordering = ["-absence_date"]

    def __str__(self):
        return f"{self.student} - {self.absence_date}"


class ReportCard(models.Model):
    PERIOD_CHOICES = (
        ("trimester_1", "Trimestre 1"),
        ("trimester_2", "Trimestre 2"),
        ("trimester_3", "Trimestre 3"),
        ("annual", "Annuel"),
    )

    student = models.ForeignKey(Student, on_delete=models.CASCADE, verbose_name="Étudiant")
    school_class = models.ForeignKey(Class, on_delete=models.CASCADE, verbose_name="Classe")
    period = models.CharField("Période", max_length=20, choices=PERIOD_CHOICES)
    average = models.DecimalField("Moyenne", max_digits=5, decimal_places=2, null=True, blank=True)
    rank = models.PositiveIntegerField("Rang", null=True, blank=True)
    appreciation = models.TextField("Appréciation générale", blank=True)
    generated_at = models.DateTimeField("Date de génération", auto_now_add=True)

    class Meta:
        verbose_name = "Bulletin scolaire"
        verbose_name_plural = "Bulletins scolaires"
        unique_together = ("student", "school_class", "period")
        ordering = ["school_class", "student__user__last_name", "period"]

    def __str__(self):
        return f"Bulletin {self.get_period_display()} - {self.student}"
