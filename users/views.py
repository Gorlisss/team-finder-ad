from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import ChangePasswordForm, EditProfileForm, LoginForm, RegisterForm
from .models import User

USERS_PER_PAGE = 12

# Критерии фильтрации из варианта 1 (значения GET-параметра ?filter=...)
FILTER_OWNERS_OF_FAVORITES = "owners-of-favorite-projects"
FILTER_OWNERS_OF_PARTICIPATING = "owners-of-participating-projects"
FILTER_INTERESTED_IN_MY = "interested-in-my-projects"
FILTER_PARTICIPANTS_OF_MY = "participants-of-my-projects"


def register(request):
    if request.user.is_authenticated:
        return redirect("projects:list")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("users:login")
    return render(request, "users/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("projects:list")
    form = LoginForm(request.POST or None, request=request)
    if request.method == "POST" and form.is_valid():
        login(request, form.user)
        next_url = request.GET.get("next", "")
        if next_url and url_has_allowed_host_and_scheme(
            next_url, allowed_hosts={request.get_host()}
        ):
            return redirect(next_url)
        return redirect("projects:list")
    return render(request, "users/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("projects:list")


def user_detail(request, user_id):
    profile = get_object_or_404(
        User.objects.prefetch_related("owned_projects__participants"),
        pk=user_id
    )
    return render(request, "users/user-details.html", {"user": profile})


@login_required
def edit_profile(request):
    instance = User.objects.get(pk=request.user.pk)
    form = EditProfileForm(request.POST or None, request.FILES or None,
                           instance=instance)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("users:detail", user_id=request.user.id)
    return render(request, "users/edit_profile.html", {"form": form})


@login_required
def change_password(request):
    form = ChangePasswordForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        return redirect("users:detail", user_id=user.id)
    return render(request, "users/change_password.html", {"form": form})


def filter_users(users, me, active_filter):
    """Фильтрация списка пользователей по одному из четырёх критериев."""
    if active_filter == FILTER_OWNERS_OF_FAVORITES:
        users = users.filter(owned_projects__interested_users=me)
    elif active_filter == FILTER_OWNERS_OF_PARTICIPATING:
        users = users.filter(owned_projects__participants=me).exclude(pk=me.pk)
    elif active_filter == FILTER_INTERESTED_IN_MY:
        users = users.filter(favorites__owner=me)
    elif active_filter == FILTER_PARTICIPANTS_OF_MY:
        users = users.filter(participated_projects__owner=me).exclude(pk=me.pk)
    return users.distinct()


def user_list(request):
    users = User.objects.order_by("-id")
    active_filter = None
    if request.user.is_authenticated:
        requested = request.GET.get("filter")
        if requested in (
            FILTER_OWNERS_OF_FAVORITES,
            FILTER_OWNERS_OF_PARTICIPATING,
            FILTER_INTERESTED_IN_MY,
            FILTER_PARTICIPANTS_OF_MY,
        ):
            active_filter = requested
            users = filter_users(users, request.user, active_filter)

    page_obj = Paginator(
        users, USERS_PER_PAGE).get_page(request.GET.get("page"))

    query_prefix = (
        f"filter={active_filter}&" if active_filter else ""
    )

    context = {
        "participants": page_obj,
        "page_obj": page_obj,
        "active_filter": active_filter,
        "query_prefix": query_prefix,
    }
    return render(request, "users/participants.html", context)
