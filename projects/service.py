from django.db.models import prefetch_related_objects
from django.http import JsonResponse
from django.urls import reverse

from .models import Project


def get_projects_queryset():
    return Project.objects.select_related("owner").prefetch_related(
        "participants"
    )


def prefetch_favorites(user):
    if user.is_authenticated:
        prefetch_related_objects([user], "favorites")


def auth_required_response(status):
    return JsonResponse(
        {
            "status": "error",
            "message": "Войдите или зарегистрируйтесь",
            "login_url": reverse("users:login"),
        },
        status=status,
    )
