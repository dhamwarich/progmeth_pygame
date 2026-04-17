from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

import pygame

from game.sprite_sheet import SpriteSheet
from game.ui import palette as pal
from game.ui.fonts import press_start


@dataclass(frozen=True)
class TowerCard:
    kind: str
    rect: pygame.Rect
    name: str
    cost: int
    desc: str
    thumbnail: SpriteSheet


class Sidebar:
    """
    Persistent right-side tower selector, inspired by the provided HTML blueprint.
    Uses Press Start 2P; thumbnails come from the real tower sprites.
    """

    WIDTH = 160

    def __init__(self, *, origin: Tuple[int, int], size: Tuple[int, int]):
        self._x, self._y = origin
        self._w, self._h = size

        self._font_title = press_start(9)
        self._font = press_start(8)
        self._font_small = press_start(7)

        self._selected_kind = "projectile"

        pad = 10
        card_w = self._w - pad * 2
        card_h = 86
        top = self._y + 70
        thumb_size = (28, 28)

        self._thumb_splash = SpriteSheet("assets/sprites/splash_tower.png")
        self._thumb_projectile = SpriteSheet("assets/sprites/projectile_tower.png")
        self._thumb_size = thumb_size

        self._cards = [
            TowerCard(
                kind="splash",
                rect=pygame.Rect(self._x + pad, top, card_w, card_h),
                name="CANNON",
                cost=200,
                desc="Slow. Big AoE blast.",
                thumbnail=self._thumb_splash,
            ),
            TowerCard(
                kind="projectile",
                rect=pygame.Rect(self._x + pad, top + card_h + 12, card_w, card_h),
                name="TURRET",
                cost=120,
                desc="Fast shots. Good range.",
                thumbnail=self._thumb_projectile,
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

            thumb = card.thumbnail.get_surface(for_display=surface, size=self._thumb_size)
            if thumb is not None:
                t_rect = thumb.get_rect()
                t_rect.x = card.rect.x + 10
                t_rect.y = card.rect.y + 10
                surface.blit(thumb, t_rect)
            else:
                # fallback: simple placeholder box
                pygame.draw.rect(surface, pal.SIDEBAR_BORDER, pygame.Rect(card.rect.x + 10, card.rect.y + 10, *self._thumb_size), width=2)

            name = self._font.render(card.name, True, pal.TEXT_DARK if affordable else pal.SIDEBAR_BORDER)
            surface.blit(name, (card.rect.x + 48, card.rect.y + 10))

            cost = self._font.render(f"${card.cost}", True, pal.CURRENCY_GOLD if affordable else pal.SIDEBAR_BORDER)
            surface.blit(cost, (card.rect.x + 48, card.rect.y + 30))

            desc_lines = self._wrap_text(card.desc, self._font_small, max_width=card.rect.w - 20)
            y = card.rect.y + 58
            for line in desc_lines[:2]:
                surf = self._font_small.render(line, True, pal.SIDEBAR_BORDER)
                surface.blit(surf, (card.rect.x + 10, y))
                y += surf.get_height() + 2

        info = self._font_small.render("Click grass to place.", True, pal.TEXT_DARK)
        info2 = self._font_small.render("Click tower to remove.", True, pal.TEXT_DARK)
        surface.blit(info, (self._x + 12, self._y + self._h - 40))
        surface.blit(info2, (self._x + 12, self._y + self._h - 28))

    @staticmethod
    def _wrap_text(text: str, font: pygame.font.Font, *, max_width: int) -> List[str]:
        words = text.split()
        if not words:
            return [""]
        lines: List[str] = []
        cur = words[0]
        for w in words[1:]:
            trial = f"{cur} {w}"
            if font.size(trial)[0] <= max_width:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        return lines
