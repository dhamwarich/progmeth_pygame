from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import pygame

from game.ui import palette as pal


@dataclass(frozen=True)
class TowerCard:
    kind: str
    rect: pygame.Rect
    name: str
    cost: int
    desc: str


class Sidebar:
    """
    Persistent right-side tower selector, inspired by the provided HTML blueprint.
    """

    WIDTH = 160

    def __init__(self, *, origin: Tuple[int, int], size: Tuple[int, int]):
        self._x, self._y = origin
        self._w, self._h = size

        self._font_title = pygame.font.SysFont("arial", 14, bold=True)
        self._font = pygame.font.SysFont("arial", 16)
        self._font_small = pygame.font.SysFont("arial", 13)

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
            ),
            TowerCard(
                kind="projectile",
                rect=pygame.Rect(self._x + pad, top + card_h + 12, card_w, card_h),
                name="MONKEY",
                cost=120,
                desc="Fast darts. Good range.",
            ),
        ]

    @property
    def selected_kind(self) -> str:
        return self._selected_kind

    def contains_point(self, pos: Tuple[int, int]) -> bool:
        x, y = pos
        return self._x <= x < self._x + self._w and self._y <= y < self._y + self._h

    def handle_click(self, pos: Tuple[int, int]) -> None:
        for card in self._cards:
            if card.rect.collidepoint(pos):
                self._selected_kind = card.kind
                return

    def draw(self, surface: pygame.Surface, *, gold: int) -> None:
        panel = pygame.Rect(self._x, self._y, self._w, self._h)
        pygame.draw.rect(surface, pal.SIDEBAR_BROWN, panel)
        pygame.draw.rect(surface, pal.SIDEBAR_BORDER, panel, width=2)

        title = self._font_title.render("SELECT", True, pal.POWER_YELLOW)
        title2 = self._font_title.render("TOWER", True, pal.POWER_YELLOW)
        surface.blit(title, (self._x + (self._w - title.get_width()) // 2, self._y + 16))
        surface.blit(title2, (self._x + (self._w - title2.get_width()) // 2, self._y + 34))

        for card in self._cards:
            affordable = gold >= card.cost
            selected = self._selected_kind == card.kind

            bg = pal.BUTTON_BACKDROP
            border = pal.POWER_YELLOW if selected else pal.SIDEBAR_BORDER
            if not affordable:
                border = pal.SIDEBAR_BORDER

            pygame.draw.rect(surface, bg, card.rect)
            pygame.draw.rect(surface, border, card.rect, width=2)

            icon = "💣" if card.kind == "splash" else "🐒"
            icon_surf = self._font.render(icon, True, pal.TEXT_DARK if affordable else pal.SIDEBAR_BORDER)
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
        surface.blit(info2, (self._x + 12, self._y + self._h - 24))

