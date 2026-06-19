from django.conf import settings
from django.db import models

from academic.models import Class, Student


class Enrollment(models.Model):
    STATUS_CHOICES = (
        ("pending", "En attente"),
        ("active", "Validée"),
        ("cancelled", "Annulée"),
    )

    student = models.ForeignKey(Student, on_delete=models.CASCADE, verbose_name="Élève")
    school_class = models.ForeignKey(Class, on_delete=models.CASCADE, verbose_name="Classe")
    enrollment_date = models.DateField("Date d'inscription")
    status = models.CharField("Statut", max_length=20, choices=STATUS_CHOICES, default="active")

    class Meta:
        verbose_name = "Inscription"
        verbose_name_plural = "Inscriptions"
        unique_together = ("student", "school_class", "enrollment_date")
        ordering = ["-enrollment_date"]

    def __str__(self):
        return f"{self.student} - {self.school_class}"


class Payment(models.Model):
    STATUS_CHOICES = (
        ("pending", "En attente"),
        ("paid", "Payé"),
        ("late", "En retard"),
        ("cancelled", "Annulé"),
    )

    student = models.ForeignKey(Student, on_delete=models.CASCADE, verbose_name="Élève")
    amount = models.DecimalField("Montant", max_digits=10, decimal_places=2)
    due_date = models.DateField("Date d'échéance")
    paid_date = models.DateField("Date de paiement", null=True, blank=True)
    status = models.CharField("Statut", max_length=20, choices=STATUS_CHOICES, default="pending")
    reference = models.CharField("Référence", max_length=100, blank=True)

    class Meta:
        verbose_name = "Paiement"
        verbose_name_plural = "Paiements"
        ordering = ["-due_date"]

    def __str__(self):
        return f"{self.student} - {self.amount}"


class Scholarship(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, verbose_name="Élève")
    label = models.CharField("Libellé", max_length=150)
    amount = models.DecimalField("Montant", max_digits=10, decimal_places=2)
    awarded_date = models.DateField("Date d'attribution")
    active = models.BooleanField("Active", default=True)

    class Meta:
        verbose_name = "Bourse"
        verbose_name_plural = "Bourses"
        ordering = ["-awarded_date"]

    def __str__(self):
        return f"{self.label} - {self.student}"


class StaffMember(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Utilisateur")
    position = models.CharField("Poste", max_length=120)
    hire_date = models.DateField("Date d'embauche", null=True, blank=True)
    active = models.BooleanField("Actif", default=True)

    class Meta:
        verbose_name = "Membre du personnel"
        verbose_name_plural = "Personnel"
        ordering = ["user__last_name", "user__first_name"]

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.position}"
