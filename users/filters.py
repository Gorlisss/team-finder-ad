from .constants import (
    FILTER_INTERESTED_IN_MY,
    FILTER_OWNERS_OF_FAVORITES,
    FILTER_OWNERS_OF_PARTICIPATING,
    FILTER_PARTICIPANTS_OF_MY,
)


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
