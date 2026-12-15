from django.urls import path
from . import views

urlpatterns = [
    path("invitations/<str:token>/", views.invitation_detail, name="invitation-detail"),
    path("invitations/<str:token>/generate/", views.generate_participant_poster, name="generate-poster"),
]
