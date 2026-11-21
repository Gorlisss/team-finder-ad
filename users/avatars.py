import random
import uuid
from io import BytesIO

from django.conf import settings
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont

from .constants import (
    AVATAR_BACKGROUND_COLORS,
    AVATAR_FONT_FILE,
    AVATAR_LETTER_COLOR,
    AVATAR_LETTER_SCALE,
    AVATAR_SIZE,
)

FONT_PATH = settings.BASE_DIR / "static" / "fonts" / AVATAR_FONT_FILE


def _load_font(size):
    try:
        return ImageFont.truetype(str(FONT_PATH), size)
    except OSError:
        return ImageFont.load_default(size)


def generate_avatar(name):
    """Возвращает ContentFile с PNG: первая буква имени на однотонном фоне."""
    letter = (name or "?").strip()[:1].upper() or "?"
    image = Image.new(
        "RGB",
        (AVATAR_SIZE, AVATAR_SIZE),
        random.choice(AVATAR_BACKGROUND_COLORS),
    )
    draw = ImageDraw.Draw(image)
    font = _load_font(int(AVATAR_SIZE * AVATAR_LETTER_SCALE))
    draw.text(
        (AVATAR_SIZE / 2, AVATAR_SIZE / 2),
        letter,
        font=font,
        fill=AVATAR_LETTER_COLOR,
        anchor="mm",
    )
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue(), name=f"avatar_{uuid.uuid4()}.png")
