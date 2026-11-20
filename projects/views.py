from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import prefetch_related_objects
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import ProjectForm
from .models import Project

PROJECTS_PER_PAGE = 12


def _projects_queryset():
    return (
        Project.objects
        .select_related("owner")
        .prefetch_related("participants"))


def _prefetch_favorites(request):
    """Один запрос вместо проверки избранного отдельно для каждой карточки."""
    if request.user.is_authenticated:
        prefetch_related_objects([request.user], "favorites")


def _auth_required_json(request):
    return JsonResponse(
        {
            "status": "error",
            "message": "Войдите или зарегистрируйтесь",
            "login_url": reverse("users:login"),
        },
        status=401,
    )


def project_list(request):
    page_obj = Paginator(_projects_queryset(), PROJECTS_PER_PAGE).get_page(
        request.GET.get("page")
    )
    _prefetch_favorites(request)
    return render(
        request,
        "projects/project_list.html",
        {"projects": page_obj, "page_obj": page_obj},
    )


@login_required
def favorite_projects(request):
    projects = _projects_queryset().filter(interested_users=request.user)
    _prefetch_favorites(request)
    return render(request, "projects/favorite_projects.html",
                  {"projects": projects})


def project_detail(request, project_id):
    project = get_object_or_404(_projects_queryset(), pk=project_id)
    _prefetch_favorites(request)
    return render(request, "projects/project-details.html",
                  {"project": project})


@login_required
def create_project(request):
    form = ProjectForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        project.participants.add(request.user)
        return redirect("projects:detail", project_id=project.id)
    return render(
        request, "projects/create-project.html",
        {"form": form, "is_edit": False}
    )


@login_required
def edit_project(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id != request.user.id:
        return redirect("projects:detail", project_id=project.id)
    form = ProjectForm(request.POST or None, instance=project)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("projects:detail", project_id=project.id)
    return render(
        request, "projects/create-project.html",
        {"form": form, "is_edit": True}
    )


@require_POST
def complete_project(request, project_id):
    if not request.user.is_authenticated:
        return _auth_required_json(request)
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id != request.user.id:
        return JsonResponse({"status": "error", "message": "Нет прав"},
                            status=403)
    if project.status != Project.STATUS_OPEN:
        return JsonResponse(
            {"status": "error", "message": "Проект уже завершён"}, status=400
        )
    project.status = Project.STATUS_CLOSED
    project.save(update_fields=["status"])
    return JsonResponse({"status": "ok", "project_status": project.status})


@require_POST
def toggle_participate(request, project_id):
    if not request.user.is_authenticated:
        return _auth_required_json(request)
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id == request.user.id:
        return JsonResponse(
            {"status": "error",
             "message": "Автор не может покинуть свой проект"},
            status=403,
        )

    is_participant = project.participants.filter(
        pk=request.user.pk
    ).exists()

    if is_participant:
        project.participants.remove(request.user)
        participant = False
    else:
        if project.status != Project.STATUS_OPEN:
            return JsonResponse(
                {
                    "status": "error",
                    "message": "Нельзя вступить в завершённый проект"
                },
                status=400,
            )
        project.participants.add(request.user)
        participant = True
    return JsonResponse({"status": "ok", "participant": participant})


@require_POST
def toggle_favorite(request, project_id):
    if not request.user.is_authenticated:
        return _auth_required_json(request)
    project = get_object_or_404(Project, pk=project_id)
    if request.user.favorites.filter(pk=project.pk).exists():
        request.user.favorites.remove(project)
        favorited = False
    else:
        request.user.favorites.add(project)
        favorited = True
    return JsonResponse({"status": "ok", "favorited": favorited})
