from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import pygame

from game.game_state import GameState
from game.ui import palette as pal
from game.ui.fonts import press_start


@dataclass
class Button:
    rect: pygame.Rect
    label: str

    def draw(
        self,
        surface: pygame.Surface,
        font: pygame.font.Font,
        *,
        enabled: bool = True,
        bg: Tuple[int, int, int] = (85, 85, 119),
        fg: Tuple[int, int, int] = (200, 212, 224),
        border: Tuple[int, int, int] = (74, 78, 107),
    ) -> None:
        if not enabled:
            bg = (55, 55, 60)
            fg = (165, 165, 170)
        pygame.draw.rect(surface, bg, self.rect, border_radius=8)
        pygame.draw.rect(surface, border, self.rect, width=2, border_radius=8)
        text = font.render(self.label, True, fg)
        surface.blit(text, text.get_rect(center=self.rect.center))

    def hit_test(self, pos: Tuple[int, int]) -> bool:
        return self.rect.collidepoint(pos)


class HUD:
    """
    HUD uses Press Start 2P and ASCII-only labels (no emoji) so glyphs always exist.
    """

    def __init__(self, *, screen_size: Tuple[int, int]):
        self._w, self._h = screen_size
        self._font = press_start(10)
        self._font_small = press_start(8)
        self._font_badge = press_start(8)
        self._font_big = press_start(22)

        self.speed_button = Button(pygame.Rect(self._w - 300, 8, 128, 36), "FAST")
        self.start_wave_button = Button(pygame.Rect(self._w - 164, 8, 148, 36), "START")

    def draw(
        self,
        surface: pygame.Surface,
        state: GameState,
        *,
        wave_number: int,
        total_waves: int,
        speed: int,
    ) -> None:
        bg = pal.SIDEBAR_BROWN
        border = pal.SIDEBAR_BORDER
        text_dark = pal.TEXT_DARK
        green = pal.GO_GREEN

        panel = pygame.Rect(0, 0, self._w, 52)
        pygame.draw.rect(surface, bg, panel)
        pygame.draw.line(surface, border, (0, 52), (self._w, 52), 2)

        # ASCII labels — pixel fonts do not include color emoji
        lives = self._font.render(f"HP {state.lives}", True, pal.HEALTH_RED)
        gold = self._font.render(f"${state.gold}", True, pal.CURRENCY_GOLD)
        surface.blit(lives, (12, 18))
        surface.blit(gold, (100, 18))

        badge_text = self._font_badge.render(f"ROUND {wave_number}/{total_waves}", True, pal.POWER_YELLOW)
        badge_pad_x = 10
        badge_pad_y = 5
        badge_rect = pygame.Rect(
            0,
            0,
            badge_text.get_width() + badge_pad_x * 2,
            badge_text.get_height() + badge_pad_y * 2,
        )
        badge_rect.center = (self._w // 2, 26)
        pygame.draw.rect(surface, pal.BUTTON_BACKDROP, badge_rect, border_radius=6)
        pygame.draw.rect(surface, border, badge_rect, width=2, border_radius=6)
        surface.blit(badge_text, (badge_rect.x + badge_pad_x, badge_rect.y + badge_pad_y))

        self.speed_button.label = "NORM" if speed > 1 else "FAST"
        self.speed_button.draw(
            surface,
            self._font_small,
            enabled=True,
            bg=pal.BUTTON_BACKDROP,
            fg=text_dark,
            border=border,
        )

        can_start = state.phase == "between_waves"
        self.start_wave_button.draw(
            surface,
            self._font_small,
            enabled=can_start,
            bg=green,
            fg=pal.TEXT_LIGHT,
            border=green,
        )

        if state.phase in ("game_over", "victory"):
            self._draw_overlay(surface, state.phase)

    def _draw_overlay(self, surface: pygame.Surface, phase: str) -> None:
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        surface.blit(overlay, (0, 0))

        title = "VICTORY!" if phase == "victory" else "GAME OVER"
        subtitle = "PRESS R TO RESTART"
        t = self._font_big.render(title, True, (245, 245, 250))
        s = self._font_small.render(subtitle, True, (220, 220, 230))
        surface.blit(t, t.get_rect(center=(self._w // 2, self._h // 2 - 24)))
        surface.blit(s, s.get_rect(center=(self._w // 2, self._h // 2 + 22)))
