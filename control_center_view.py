"""Presentation-only sizing for the Control Center."""
from help_view_settings import DEFAULT_FONT_PT, MIN_FONT_PT, MAX_FONT_PT, font_size, screen_limits


def preferred_dimensions(width, height):
    try:
        width, height = int(width), int(height)
    except (TypeError, ValueError, OverflowError):
        return 1120, 820
    if not (1 <= width <= 32768 and 1 <= height <= 32768):
        return 1120, 820
    return width, height


def fitted_dimensions(width, height, screen_width, screen_height):
    width, height = preferred_dimensions(width, height)
    max_w, max_h = screen_limits(screen_width, screen_height)
    return min(max_w, max(min(640, max_w), width)), min(max_h, max(min(400, max_h), height))


def columns_for_width(width, font_pt):
    """Allow more room for enlarged module labels; keep a single-column fallback."""
    size = font_size(font_pt)
    card_width = max(270, round(310 * size / DEFAULT_FONT_PT))
    tile_width = max(180, round(230 * size / DEFAULT_FONT_PT))
    usable = max(1, width - 72)
    cards = max(1, min(3, (usable + 14) // (card_width + 14)))
    tiles = max(1, min(4, (usable + 12) // (tile_width + 12)))
    return cards, tiles


def font_roles(value):
    base = font_size(value)
    return {"body": base, "title": base + 10, "heading": base + 2,
            "value": base + 5, "number": base + 3}
