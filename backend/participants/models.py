import secrets
from django.db import models
from django.utils import timezone

def make_invitation_token():
    return secrets.token_urlsafe(32)

class Participant(models.Model):
    TEMPLATE_CHOICES = [
        ("cinematic", "Dark Cinematic"),
        ("bold", "Bold Graphic"),
        ("minimal", "Clean Minimal"),
    ]
    name = models.CharField(max_length=120, blank=True)
    email = models.EmailField()
    token = models.CharField(max_length=64, unique=True, default=make_invitation_token, editable=False)
    photo = models.ImageField(upload_to="participant_photos/", blank=True)
    poster = models.ImageField(upload_to="generated_posters/", blank=True)
    template = models.CharField(max_length=20, choices=TEMPLATE_CHOICES, default="cinematic")
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def is_expired(self):
        # Invitations expire 30 days after creation.
        return timezone.now() > self.created_at + timezone.timedelta(days=30)

    def __str__(self):
        return f"{self.name or 'Invited participant'} ({self.email})"
