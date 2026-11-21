import random
import uuid
from io import BytesIO

from django.conf import settings
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont

AVATAR_SIZE = 256
FONT_PATH = settings.BASE_DIR / "static" / "fonts" / (
    "Neue_Haas_Grotesk_Display_Pro_75_Bold.otf"
)

# Спокойные пастельные фоны, на которых хорошо читается тёмная буква.
BACKGROUND_COLORS = [
    (186, 214, 255),
    (255, 214, 186),
    (204, 235, 204),
    (235, 204, 235),
    (255, 240, 186),
    (204, 235, 235),
    (255, 204, 204),
    (221, 221, 238),
]
LETTER_COLOR = (50, 50, 60)


def _load_font(size):
    try:
        return ImageFont.truetype(str(FONT_PATH), size)
    except OSError:
        return ImageFont.load_default(size)


def generate_avatar(name):
    """Возвращает ContentFile с PNG: первая буква имени на однотонном фоне."""
    letter = (name or "?").strip()[:1].upper() or "?"
    image = Image.new("RGB", (AVATAR_SIZE, AVATAR_SIZE),
                      random.choice(BACKGROUND_COLORS))
    draw = ImageDraw.Draw(image)
    font = _load_font(int(AVATAR_SIZE * 0.55))
    draw.text(
        (AVATAR_SIZE / 2, AVATAR_SIZE / 2), letter, font=font,
        fill=LETTER_COLOR, anchor="mm"
    )
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue(), name=f"avatar_{uuid.uuid4()}.png")
