from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import pygame

from game.difficulty import Difficulty, EASY, HARD, MEDIUM
from game.ui import palette as pal
from game.ui.fonts import press_start


@dataclass(frozen=True)
class ChoiceButton:
    rect: pygame.Rect
    label: str
    difficulty: Difficulty


class StartScreen:
    def __init__(self, *, screen_size: Tuple[int, int]):
        self._w, self._h = screen_size
        self._font_title = press_start(24)
        self._font_title_big = press_start(30)
        self._font = press_start(12)
        self._font_small = press_start(9)

        bw, bh = 380, 76
        gap = 16
        x = (self._w - bw) // 2
        y0 = (self._h - (bh * 3 + gap * 2)) // 2 + 40

        self._buttons = [
            ChoiceButton(pygame.Rect(x, y0 + (bh + gap) * 0, bw, bh), "EASY", EASY),
            ChoiceButton(pygame.Rect(x, y0 + (bh + gap) * 1, bw, bh), "MEDIUM", MEDIUM),
            ChoiceButton(pygame.Rect(x, y0 + (bh + gap) * 2, bw, bh), "HARD", HARD),
        ]

    def run(self, screen: pygame.Surface, clock: pygame.time.Clock) -> Optional[Difficulty]:
        while True:
            dt = clock.tick(60) / 1000.0
            _ = dt
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_q):
                        return None
                    if event.key == pygame.K_1:
                        return EASY
                    if event.key == pygame.K_2:
                        return MEDIUM
                    if event.key == pygame.K_3:
                        return HARD
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mx, my = event.pos
                    for b in self._buttons:
                        if b.rect.collidepoint(mx, my):
                            return b.difficulty

            self.draw(screen)
            pygame.display.flip()

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(pal.GRASS_BASE)

        title = self._font_title_big.render("THE TOWER DEFENSE GAME", True, pal.POWER_YELLOW)
        subtitle = self._font.render("CHOOSE DIFFICULTY", True, pal.BUTTON_BACKDROP)
        screen.blit(title, title.get_rect(center=(self._w // 2, 88)))
        screen.blit(subtitle, subtitle.get_rect(center=(self._w // 2, 130)))

        mx, my = pygame.mouse.get_pos()
        for b in self._buttons:
            hovered = b.rect.collidepoint(mx, my)
            bg = pal.BUTTON_BACKDROP
            border = pal.POWER_YELLOW if hovered else pal.SIDEBAR_BORDER
            pygame.draw.rect(screen, bg, b.rect, border_radius=10)
            pygame.draw.rect(screen, border, b.rect, width=3, border_radius=10)

            label = self._font_title_big.render(b.label, True, pal.TEXT_DARK)
            screen.blit(label, label.get_rect(center=b.rect.center))

            info = ""
            if b.difficulty.name == "EASY":
                info = f"LIVES {b.difficulty.lives} | BLOONS x{b.difficulty.enemy_hp_mult:.2g} HP"
            elif b.difficulty.name == "MEDIUM":
                info = f"LIVES {b.difficulty.lives} | BLOONS x{b.difficulty.enemy_hp_mult:.2g} HP"
            else:
                info = f"LIVES {b.difficulty.lives} | BLOONS x{b.difficulty.enemy_hp_mult:.2g} HP"

            info_s = self._font_small.render(info, True, pal.SIDEBAR_BORDER)
            screen.blit(info_s, info_s.get_rect(center=(b.rect.centerx, b.rect.bottom - 16)))

        hint = self._font_small.render("1/2/3 TO PICK  |  ESC TO QUIT", True, pal.BUTTON_BACKDROP)
        screen.blit(hint, hint.get_rect(center=(self._w // 2, self._h - 34)))

