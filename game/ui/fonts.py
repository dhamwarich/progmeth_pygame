from __future__ import annotations

from pathlib import Path
from typing import Optional

import pygame

# Bundled with the project (Google Fonts OFL — Press Start 2P)
_FONT_FILE = Path(__file__).resolve().parent.parent.parent / "assets" / "fonts" / "PressStart2P-Regular.ttf"


def press_start(size: int) -> pygame.font.Font:
    """
    Press Start 2P pixel font. Falls back to pygame default bitmap font if the
    TTF is missing (e.g. incomplete checkout).
    """
    if _FONT_FILE.is_file():
        return pygame.font.Font(str(_FONT_FILE), size)
    return pygame.font.Font(None, max(8, size))
