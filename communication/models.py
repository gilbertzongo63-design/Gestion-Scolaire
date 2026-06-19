from django.conf import settings
from django.db import models


class InternalMessage(models.Model):
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_messages",
        verbose_name="Expéditeur",
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="received_messages",
        verbose_name="Destinataire",
    )
    subject = models.CharField("Objet", max_length=180)
    body = models.TextField("Message")
    sent_at = models.DateTimeField("Date d'envoi", auto_now_add=True)
    read = models.BooleanField("Lu", default=False)

    class Meta:
        verbose_name = "Message interne"
        verbose_name_plural = "Messages internes"
        ordering = ["-sent_at"]

    def __str__(self):
        return self.subject


class Notification(models.Model):
    CHANNEL_CHOICES = (
        ("email", "Email"),
        ("sms", "SMS"),
        ("internal", "Interne"),
    )

    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Destinataire")
    title = models.CharField("Titre", max_length=150)
    message = models.TextField("Message")
    channel = models.CharField("Canal", max_length=20, choices=CHANNEL_CHOICES, default="internal")
    sent = models.BooleanField("Envoyée", default=False)
    created_at = models.DateTimeField("Date de création", auto_now_add=True)

    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
