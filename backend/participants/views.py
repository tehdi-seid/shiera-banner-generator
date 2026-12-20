
import uuid
import tempfile
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from django.conf import settings
from django.core.files import File
from django.shortcuts import get_object_or_404

from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status

from .models import Participant
from .poster_engine.templates import POSTER_TEMPLATES
from .poster_engine.generator import generate_poster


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
        "name": participant.name,
        "templates": POSTER_TEMPLATES,
        "event": {
            "name": settings.EVENT_NAME,
            "date": settings.EVENT_DATE,
            "location": settings.EVENT_LOCATION,
            "tagline": settings.EVENT_TAGLINE,
        },
        "completed": participant.is_completed,
        "poster_url": (
            request.build_absolute_uri(participant.poster.url)
            if participant.poster else None
        ),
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

        return Response({
            "message": "Your poster is ready!",
            "name": participant.name,
            "template": participant.template,
            "poster_url": request.build_absolute_uri(
                participant.poster.url
            ),
        }, status=status.HTTP_201_CREATED)

    except Exception:
        import logging
        logging.exception("Poster generation failed")

        return Response(
            {"detail": "Poster generation failed. Please try again."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
