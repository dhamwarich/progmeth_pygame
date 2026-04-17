from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional, Tuple

import pygame


@dataclass(frozen=True)
class SpriteSheet:
    """
    Tiny wrapper around loading a single sprite image.

    During development, assets can be missing; in that case we return None so
    entity classes can draw placeholder shapes instead.
    """

    image_path: Optional[str]
    _cached_surfaces: Optional[Dict[Optional[Tuple[int, int]], pygame.Surface]] = None

    def get_surface(
        self,
        *,
        for_display: Optional[pygame.Surface] = None,
        size: Optional[Tuple[int, int]] = None,
    ) -> Optional[pygame.Surface]:
        """
        Return a loaded pygame Surface, or None if the file is missing/unloadable.

        If `for_display` is provided (any display surface), we will attempt to
        convert the loaded surface for faster blits.
        """
        if self.image_path is None:
            return None

        if self._cached_surfaces is None:
            object.__setattr__(self, "_cached_surfaces", {})
        cached = self._cached_surfaces.get(size)
        if cached is not None:
            return cached

        path = Path(self.image_path)
        if not path.exists() or not path.is_file():
            return None

        try:
            surf = pygame.image.load(str(path))
            if for_display is not None:
                # convert_alpha requires display init; caller controls timing by passing for_display.
                try:
                    surf = surf.convert_alpha()
                except pygame.error:
                    # If display isn't ready, still return the unconverted surface.
                    pass

            if size is not None:
                try:
                    surf = pygame.transform.smoothscale(surf, size)
                except Exception:
                    # Fallback if smoothscale fails for some reason
                    surf = pygame.transform.scale(surf, size)

            self._cached_surfaces[size] = surf
            return surf
        except Exception:
            return None

