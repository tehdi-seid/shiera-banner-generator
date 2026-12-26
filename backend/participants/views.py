
import logging
import uuid
import tempfile
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from django.conf import settings
from django.core import signing
from django.core.files import File
from django.shortcuts import get_object_or_404

from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from rest_framework import status

from .models import Participant
from .poster_engine.templates import POSTER_TEMPLATES
from .poster_engine.generator import generate_poster

logger = logging.getLogger(__name__)
POSTER_CLEAR_SALT = "participant-poster-clear"


@api_view(["GET"])
def health_check(request):
    return Response({"status": "ok"})


@api_view(["GET"])
def invitation_detail(request, token):
    participant = get_object_or_404(Participant, token=token)

    if participant.is_expired():
        return Response(
            {
                "detail": "This invitation has expired. Please contact the event organizers."
            },
            status=410
        )

    return Response({
        "email": participant.email,
        "name": "" if participant.is_completed else participant.name,
        "templates": POSTER_TEMPLATES,
        "event": {
            "name": settings.EVENT_NAME,
            "date": settings.EVENT_DATE,
            "location": settings.EVENT_LOCATION,
            "tagline": settings.EVENT_TAGLINE,
        },
        "completed": participant.is_completed,
        "poster_url": None,
    })


@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def generate_participant_poster(request, token):

    participant = get_object_or_404(Participant, token=token)

    if participant.is_expired():
        return Response(
            {"detail": "This invitation has expired."},
            status=410
        )

    # Ensure production uses Cloudinary.
    if not settings.DEBUG and not getattr(
        settings, "CLOUDINARY_CONFIGURED", False
    ):
        return Response(
            {"detail": "Cloudinary storage is not configured."},
            status=500
        )

    name = str(request.data.get("name", "")).strip()
    template_id = str(request.data.get("template", "cinematic")).strip()
    photo = request.FILES.get("photo")

    if not name or len(name) > 120:
        return Response(
            {"detail": "Enter a name between 1 and 120 characters."},
            status=400
        )

    valid_templates = {item["id"] for item in POSTER_TEMPLATES}

    if template_id not in valid_templates:
        return Response(
            {"detail": "Choose a valid poster design."},
            status=400
        )

    if photo is None:
        return Response(
            {"detail": "Please upload a photo."},
            status=400
        )

    if photo.size > settings.MAX_UPLOAD_MB * 1024 * 1024:
        return Response(
            {"detail": f"Image must be {settings.MAX_UPLOAD_MB} MB or smaller."},
            status=400
        )

    # Validate uploaded image.
    try:
        photo.seek(0)

        with Image.open(photo) as img:
            if img.format not in ("JPEG", "PNG", "WEBP"):
                return Response(
                    {"detail": "Upload a JPG, PNG, or WEBP image."},
                    status=400
                )
            img.verify()

        photo.seek(0)

    except (UnidentifiedImageError, OSError, ValueError):
        return Response(
            {"detail": "The uploaded file is not a valid image."},
            status=400
        )

    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_dir = Path(temp_dir)

            # Save uploaded photo temporarily for Pillow.
            extension = Path(photo.name).suffix or ".jpg"
            source_path = temp_dir / f"source_{uuid.uuid4().hex}{extension}"

            with open(source_path, "wb") as source:
                for chunk in photo.chunks():
                    source.write(chunk)

            # Generate poster using Pillow.
            output_path = temp_dir / f"{uuid.uuid4().hex}.png"

            generate_poster(
                source_path,
                name,
                template_id,
                output_path
            )

            if not output_path.exists():
                raise FileNotFoundError(
                    "Poster generator did not create the output image."
                )

            # Upload original participant photo to configured storage.
            with open(source_path, "rb") as source:
                participant.photo.save(
                    f"{uuid.uuid4().hex}{extension}",
                    File(source),
                    save=False
                )

            # Upload generated poster to configured storage.
            with open(output_path, "rb") as output:
                participant.poster.save(
                    f"{uuid.uuid4().hex}.png",
                    File(output),
                    save=False
                )

            participant.name = name
            participant.template = template_id
            participant.is_completed = True
            participant.save()

        poster_token = signing.dumps(
            {
                "token": participant.token,
                "poster_name": participant.poster.name,
            },
            salt=POSTER_CLEAR_SALT,
        )

        return Response({
            "message": "Your poster is ready!",
            "name": participant.name,
            "template": participant.template,
            "poster_url": request.build_absolute_uri(
                participant.poster.url
            ),
            "poster_token": poster_token,
        }, status=status.HTTP_201_CREATED)

    except Exception as exc:
        logger.exception("Poster generation failed")

        detail = (
            f"Poster generation failed: {exc}"
            if settings.DEBUG
            else "Poster generation failed. Please try again."
        )
        return Response(
            {"detail": detail},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(["POST"])
@parser_classes([JSONParser])
def clear_participant_poster(request, token):
    participant = get_object_or_404(Participant, token=token)

    if participant.is_expired():
        return Response(
            {"detail": "This invitation has expired."},
            status=410
        )

    poster_token = request.data.get("poster_token")
    if not poster_token or not isinstance(poster_token, str):
        return Response(
            {"detail": "Missing poster cleanup token."},
            status=400
        )

    try:
        payload = signing.loads(
            poster_token,
            salt=POSTER_CLEAR_SALT,
            max_age=60 * 60 * 24,
        )
    except signing.BadSignature:
        return Response(
            {"detail": "Invalid or expired poster cleanup token."},
            status=400
        )

    poster_name = payload.get("poster_name")
    if payload.get("token") != participant.token or not poster_name or not isinstance(poster_name, str):
        return Response(
            {"detail": "Invalid poster cleanup token."},
            status=400
        )

    try:
        participant.poster.storage.delete(poster_name)
    except Exception:
        logger.exception("Failed to delete generated poster from storage: %s", poster_name)

    if participant.poster and participant.poster.name == poster_name:
        participant.poster = ""
        participant.save(update_fields=["poster", "updated_at"])

    return Response({"cleared": True})
