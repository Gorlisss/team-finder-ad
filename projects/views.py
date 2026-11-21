from http import HTTPStatus

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from team_finder.service import paginate

from .constants import PROJECTS_PER_PAGE
from .forms import ProjectForm
from .models import Project
from .service import (
    auth_required_response,
    get_projects_queryset,
    prefetch_favorites,
)


def project_list(request):
    page_obj = paginate(
        get_projects_queryset(), request.GET.get("page"), PROJECTS_PER_PAGE
    )
    prefetch_favorites(request.user)
    return render(
        request,
        "projects/project_list.html",
        {"projects": page_obj, "page_obj": page_obj},
    )


@login_required
def favorite_projects(request):
    projects = get_projects_queryset().filter(interested_users=request.user)
    prefetch_favorites(request.user)
    return render(
        request, "projects/favorite_projects.html", {"projects": projects}
    )


def project_detail(request, project_id):
    project = get_object_or_404(get_projects_queryset(), pk=project_id)
    prefetch_favorites(request.user)
    return render(
        request, "projects/project-details.html", {"project": project}
    )


@login_required
def create_project(request):
    form = ProjectForm(request.POST or None)
    if form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        project.participants.add(request.user)
        return redirect("projects:detail", project_id=project.id)
    return render(
        request,
        "projects/create-project.html",
        {"form": form, "is_edit": False}
    )


@login_required
def edit_project(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id != request.user.id:
        return redirect("projects:detail", project_id=project.id)
    form = ProjectForm(request.POST or None, instance=project)
    if form.is_valid():
        form.save()
        return redirect("projects:detail", project_id=project.id)
    return render(
        request,
        "projects/create-project.html",
        {"form": form, "is_edit": True}
    )


@require_POST
def complete_project(request, project_id):
    if not request.user.is_authenticated:
        return auth_required_response(HTTPStatus.UNAUTHORIZED)
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id != request.user.id:
        return JsonResponse(
            {"status": "error", "message": "Нет прав"},
            status=HTTPStatus.FORBIDDEN,
        )
    if project.status != Project.STATUS_OPEN:
        return JsonResponse(
            {"status": "error", "message": "Проект уже завершён"},
            status=HTTPStatus.BAD_REQUEST,
        )
    project.status = Project.STATUS_CLOSED
    project.save(update_fields=["status"])
    return JsonResponse({"status": "ok", "project_status": project.status})


@require_POST
def toggle_participate(request, project_id):
    if not request.user.is_authenticated:
        return auth_required_response(HTTPStatus.UNAUTHORIZED)
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id == request.user.id:
        return JsonResponse(
            {"status": "error",
             "message": "Автор не может покинуть свой проект"},
            status=HTTPStatus.FORBIDDEN,
        )

    if is_participant := project.participants.filter(
        pk=request.user.pk
    ).exists():
        project.participants.remove(request.user)
    else:
        if project.status != Project.STATUS_OPEN:
            return JsonResponse(
                {
                    "status": "error",
                    "message": "Нельзя вступить в завершённый проект",
                },
                status=HTTPStatus.BAD_REQUEST,
            )
        project.participants.add(request.user)
    return JsonResponse({"status": "ok", "participant": not is_participant})


@require_POST
def toggle_favorite(request, project_id):
    if not request.user.is_authenticated:
        return auth_required_response(HTTPStatus.UNAUTHORIZED)
    project = get_object_or_404(Project, pk=project_id)
    if is_favorite := request.user.favorites.filter(pk=project.pk).exists():
        request.user.favorites.remove(project)
    else:
        request.user.favorites.add(project)
    return JsonResponse({"status": "ok", "favorited": not is_favorite})
