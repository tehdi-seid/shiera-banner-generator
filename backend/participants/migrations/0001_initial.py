import participants.models
from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Participant",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(blank=True, max_length=120)),
                ("email", models.EmailField(max_length=254)),
                ("token", models.CharField(default=participants.models.make_invitation_token, editable=False, max_length=64, unique=True)),
                ("photo", models.ImageField(blank=True, upload_to="participant_photos/")),
                ("poster", models.ImageField(blank=True, upload_to="generated_posters/")),
                ("template", models.CharField(choices=[("cinematic", "Dark Cinematic"), ("bold", "Bold Graphic"), ("minimal", "Clean Minimal")], default="cinematic", max_length=20)),
                ("is_completed", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
        ),
    ]
