from django.core.management.base import BaseCommand, CommandError
from django.core.mail import send_mail
from django.conf import settings
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from participants.models import Participant

class Command(BaseCommand):
    help = "Create a participant invitation and email its unique link."

    def add_arguments(self, parser):
        parser.add_argument("--name", default="")
        parser.add_argument("--email", required=True)

    def handle(self, *args, **options):
        email = options["email"].strip()
        try:
            validate_email(email)
        except ValidationError as exc:
            raise CommandError("Please provide a valid email address.") from exc

        participant = Participant.objects.create(name=options["name"].strip(), email=email)
        url = f"{settings.FRONTEND_URL}/participant/{participant.token}"
        send_mail(
            subject=f"Your invitation to {settings.EVENT_NAME}",
            message=(
                f"Hello {participant.name or 'there'}!\\n\\n"
                f"You are invited to create your participant poster for {settings.EVENT_NAME}.\\n"
                f"Open this personal link: {url}\\n\\n"
                "If you did not expect this invitation, you can ignore this email."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
        self.stdout.write(self.style.SUCCESS(f"Invitation created for {email}."))
        self.stdout.write(f"Participant link: {url}")
