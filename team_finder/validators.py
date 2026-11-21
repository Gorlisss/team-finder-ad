from urllib.parse import urlparse

from django.core.exceptions import ValidationError

GITHUB_HOSTS = {"github.com", "www.github.com"}


def validate_github_url(value):
    """Ссылка должна быть корректным URL и вести именно на github.com"""
    if not value:
        return
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https"
                             ) or parsed.hostname not in GITHUB_HOSTS:
        raise ValidationError(
            "Укажите корректную ссылку на GitHub (https://github.com/...)."
        )
