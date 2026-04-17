from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import pygame

from game.ui import palette as pal
from game.ui.fonts import press_start


@dataclass(frozen=True)
class TowerCard:
    kind: str
    rect: pygame.Rect
    name: str
    cost: int
    desc: str
    icon_letter: str  # single ASCII — pixel fonts have no emoji glyphs


class Sidebar:
    """
    Persistent right-side tower selector, inspired by the provided HTML blueprint.
    Uses Press Start 2P; tower "icons" are letters (C/M) instead of emoji.
    """

    WIDTH = 160

    def __init__(self, *, origin: Tuple[int, int], size: Tuple[int, int]):
        self._x, self._y = origin
        self._w, self._h = size

        self._font_title = press_start(8)
        self._font = press_start(7)
        self._font_small = press_start(6)
        self._font_icon = press_start(14)

        self._selected_kind = "projectile"

        pad = 10
        card_w = self._w - pad * 2
        card_h = 86
        top = self._y + 70

        self._cards = [
            TowerCard(
                kind="splash",
                rect=pygame.Rect(self._x + pad, top, card_w, card_h),
                name="CANNON",
                cost=200,
                desc="Slow. Big AoE blast.",
                icon_letter="C",
            ),
            TowerCard(
                kind="projectile",
                rect=pygame.Rect(self._x + pad, top + card_h + 12, card_w, card_h),
                name="MONKEY",
                cost=120,
                desc="Fast darts. Good range.",
                icon_letter="M",
            ),
        ]

    @property
    def selected_kind(self) -> str:
        return self._selected_kind

    def contains_point(self, pos: Tuple[int, int]) -> bool:
        x, y = pos
        return self._x <= x < self._x + self._w and self._y <= y < self._y + self._h

    def handle_click(self, pos: Tuple[int, int]) -> bool:
        """Returns True if a tower card was hit (user chose a tower to place)."""
        for card in self._cards:
            if card.rect.collidepoint(pos):
                self._selected_kind = card.kind
                return True
        return False

    def draw(self, surface: pygame.Surface, *, gold: int) -> None:
        panel = pygame.Rect(self._x, self._y, self._w, self._h)
        pygame.draw.rect(surface, pal.SIDEBAR_BROWN, panel)
        pygame.draw.rect(surface, pal.SIDEBAR_BORDER, panel, width=2)

        title = self._font_title.render("SELECT", True, pal.POWER_YELLOW)
        title2 = self._font_title.render("TOWER", True, pal.POWER_YELLOW)
        surface.blit(title, (self._x + (self._w - title.get_width()) // 2, self._y + 16))
        surface.blit(title2, (self._x + (self._w - title2.get_width()) // 2, self._y + 28))

        for card in self._cards:
            affordable = gold >= card.cost
            selected = self._selected_kind == card.kind

            bg = pal.BUTTON_BACKDROP
            border = pal.POWER_YELLOW if selected else pal.SIDEBAR_BORDER
            if not affordable:
                border = pal.SIDEBAR_BORDER

            pygame.draw.rect(surface, bg, card.rect)
            pygame.draw.rect(surface, border, card.rect, width=2)

            icon_surf = self._font_icon.render(
                card.icon_letter,
                True,
                pal.TEXT_DARK if affordable else pal.SIDEBAR_BORDER,
            )
            surface.blit(icon_surf, (card.rect.x + 10, card.rect.y + 10))

            name = self._font.render(card.name, True, pal.TEXT_DARK if affordable else pal.SIDEBAR_BORDER)
            surface.blit(name, (card.rect.x + 48, card.rect.y + 10))

            cost = self._font.render(f"${card.cost}", True, pal.CURRENCY_GOLD if affordable else pal.SIDEBAR_BORDER)
            surface.blit(cost, (card.rect.x + 48, card.rect.y + 30))

            desc = self._font_small.render(card.desc, True, pal.SIDEBAR_BORDER)
            surface.blit(desc, (card.rect.x + 10, card.rect.y + 58))

        info = self._font_small.render("Click grass to place.", True, pal.TEXT_DARK)
        info2 = self._font_small.render("Click tower to remove.", True, pal.TEXT_DARK)
        surface.blit(info, (self._x + 12, self._y + self._h - 40))
        surface.blit(info2, (self._x + 12, self._y + self._h - 28))
