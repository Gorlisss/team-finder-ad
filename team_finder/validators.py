from urllib.parse import urlparse

from django.core.exceptions import ValidationError

from .constants import ALLOWED_URL_SCHEMES, GITHUB_HOSTS


def validate_github_url(value):
    """Ссылка должна быть корректным URL и вести именно на github.com"""
    if not value:
        return
    parsed = urlparse(value)
    if (
        parsed.scheme not in ALLOWED_URL_SCHEMES
        or parsed.hostname not in GITHUB_HOSTS
    ):
        raise ValidationError(
            "Укажите корректную ссылку на GitHub (https://github.com/...)."
        )
