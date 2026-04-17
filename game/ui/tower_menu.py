from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import pygame


@dataclass
class TowerChoice:
    kind: str  # "projectile" | "splash"


class TowerMenu:
    """
    Simple popover that appears near a clicked tower spot.
    """

    def __init__(self):
        self._visible = False
        self._pos: Tuple[int, int] = (0, 0)
        self._font = pygame.font.SysFont("arial", 16)

        self._btn_projectile = pygame.Rect(0, 0, 120, 34)
        self._btn_splash = pygame.Rect(0, 0, 120, 34)

    @property
    def visible(self) -> bool:
        return self._visible

    def open(self, at: Tuple[int, int]) -> None:
        self._visible = True
        self._pos = at
        x, y = at
        self._btn_projectile.topleft = (x, y)
        self._btn_splash.topleft = (x, y + 40)

    def close(self) -> None:
        self._visible = False

    def handle_click(self, pos: Tuple[int, int]) -> Optional[TowerChoice]:
        if not self._visible:
            return None
        if self._btn_projectile.collidepoint(pos):
            self.close()
            return TowerChoice(kind="projectile")
        if self._btn_splash.collidepoint(pos):
            self.close()
            return TowerChoice(kind="splash")
        # click outside closes
        self.close()
        return None

    def draw(self, surface: pygame.Surface) -> None:
        if not self._visible:
            return

        for rect, label in (
            (self._btn_projectile, "Projectile Tower"),
            (self._btn_splash, "Splash Tower"),
        ):
            pygame.draw.rect(surface, (30, 30, 36), rect, border_radius=8)
            pygame.draw.rect(surface, (80, 90, 110), rect, width=2, border_radius=8)
            t = self._font.render(label, True, (240, 240, 245))
            surface.blit(t, t.get_rect(center=rect.center))

