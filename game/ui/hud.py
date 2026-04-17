from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import pygame

from game.game_state import GameState


@dataclass(frozen=True)
class Button:
    rect: pygame.Rect
    label: str

    def draw(self, surface: pygame.Surface, font: pygame.font.Font, *, enabled: bool = True) -> None:
        bg = (60, 80, 120) if enabled else (55, 55, 60)
        fg = (235, 235, 245) if enabled else (165, 165, 170)
        pygame.draw.rect(surface, bg, self.rect, border_radius=8)
        pygame.draw.rect(surface, (25, 25, 28), self.rect, width=2, border_radius=8)
        text = font.render(self.label, True, fg)
        surface.blit(text, text.get_rect(center=self.rect.center))

    def hit_test(self, pos: Tuple[int, int]) -> bool:
        return self.rect.collidepoint(pos)


class HUD:
    def __init__(self, *, screen_size: Tuple[int, int]):
        self._w, self._h = screen_size
        self._font = pygame.font.SysFont("arial", 18)
        self._font_big = pygame.font.SysFont("arial", 34, bold=True)

        self.start_wave_button = Button(pygame.Rect(self._w - 170, 16, 150, 40), "Start Wave")

    def draw(self, surface: pygame.Surface, state: GameState, *, wave_number: int, total_waves: int) -> None:
        panel = pygame.Rect(0, 0, self._w, 70)
        pygame.draw.rect(surface, (18, 18, 20), panel)
        pygame.draw.line(surface, (45, 45, 52), (0, 70), (self._w, 70), 2)

        info = f"Lives: {state.lives}    Wave: {wave_number}/{total_waves}"
        surface.blit(self._font.render(info, True, (235, 235, 245)), (16, 24))

        if state.phase == "between_waves":
            self.start_wave_button.draw(surface, self._font, enabled=True)
        else:
            self.start_wave_button.draw(surface, self._font, enabled=False)

        if state.phase in ("game_over", "victory"):
            self._draw_overlay(surface, state.phase)

    def _draw_overlay(self, surface: pygame.Surface, phase: str) -> None:
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        surface.blit(overlay, (0, 0))

        title = "Victory!" if phase == "victory" else "Game Over"
        subtitle = "Press R to restart"
        t = self._font_big.render(title, True, (245, 245, 250))
        s = self._font.render(subtitle, True, (220, 220, 230))
        surface.blit(t, t.get_rect(center=(self._w // 2, self._h // 2 - 20)))
        surface.blit(s, s.get_rect(center=(self._w // 2, self._h // 2 + 22)))

