from django.contrib import admin
from django.core.mail import send_mail
from django.conf import settings
from .models import Participant

@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ("email", "name", "template", "is_completed", "created_at")
    search_fields = ("email", "name")
    list_filter = ("is_completed", "template", "created_at")
    readonly_fields = ("token", "created_at", "updated_at")
    actions = ["send_invitation"]

    @admin.action(description="Send / resend invitation email")
    def send_invitation(self, request, queryset):
        for participant in queryset:
            url = f"{settings.FRONTEND_URL}/participant/{participant.token}"
            send_mail(
                subject=f"Your invitation to {settings.EVENT_NAME}",
                message=f"Hello! Complete your participant poster here: {url}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[participant.email],
                fail_silently=False,
            )
        self.message_user(request, f"Invitation email sent to {queryset.count()} participant(s).")
