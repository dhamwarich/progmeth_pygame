from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import pygame

from game.game_state import GameState
from game.sprite_sheet import SpriteSheet
from game.ui import palette as pal
from game.ui.fonts import press_start


@dataclass
class Button:
    rect: pygame.Rect
    label: str
    icon: SpriteSheet | None = None

    def draw(
        self,
        surface: pygame.Surface,
        font: pygame.font.Font,
        *,
        enabled: bool = True,
        bg: Tuple[int, int, int] = (85, 85, 119),
        fg: Tuple[int, int, int] = (200, 212, 224),
        border: Tuple[int, int, int] = (74, 78, 107),
        icon_size: Tuple[int, int] = (16, 16),
    ) -> None:
        if not enabled:
            bg = (55, 55, 60)
            fg = (165, 165, 170)
        pygame.draw.rect(surface, bg, self.rect, border_radius=8)
        pygame.draw.rect(surface, border, self.rect, width=2, border_radius=8)

        x_cursor = self.rect.x + 10
        if self.icon is not None:
            icon_surf = self.icon.get_surface(for_display=surface, size=icon_size)
            if icon_surf is not None:
                icon_rect = icon_surf.get_rect()
                icon_rect.centery = self.rect.centery
                icon_rect.x = x_cursor
                surface.blit(icon_surf, icon_rect)
                x_cursor = icon_rect.right + 8

        text = font.render(self.label, True, fg)
        text_rect = text.get_rect()
        text_rect.centery = self.rect.centery
        text_rect.x = x_cursor
        surface.blit(text, text_rect)

    def hit_test(self, pos: Tuple[int, int]) -> bool:
        return self.rect.collidepoint(pos)


class HUD:
    """
    HUD uses Press Start 2P and ASCII-only labels (no emoji) so glyphs always exist.
    """

    def __init__(self, *, screen_size: Tuple[int, int]):
        self._w, self._h = screen_size
        self._font = press_start(12)
        self._font_small = press_start(9)
        self._font_badge = press_start(9)
        self._font_big = press_start(26)

        self._icon_hp = SpriteSheet("assets/icons/bx-heart.png")
        self._icon_gold = SpriteSheet("assets/icons/bx-dollar-circle.png")
        self._icon_speed = SpriteSheet("assets/icons/bx-fast-forward.png")
        self._icon_start = SpriteSheet("assets/icons/bx-play.png")

        self.speed_button = Button(
            pygame.Rect(self._w - 300, 8, 128, 36),
            "FAST",
            icon=self._icon_speed,
        )
        self.start_wave_button = Button(
            pygame.Rect(self._w - 164, 8, 148, 36),
            "START",
            icon=self._icon_start,
        )

    def draw(
        self,
        surface: pygame.Surface,
        state: GameState,
        *,
        wave_number: int,
        total_waves: int,
        speed: int,
        wave_banner_text: str | None = None,
        wave_banner_t: float = 0.0,
    ) -> None:
        bg = pal.SIDEBAR_BROWN
        border = pal.SIDEBAR_BORDER
        text_dark = pal.TEXT_DARK
        green = pal.GO_GREEN

        panel = pygame.Rect(0, 0, self._w, 52)
        pygame.draw.rect(surface, bg, panel)
        pygame.draw.line(surface, border, (0, 52), (self._w, 52), 2)

        # Left stats: icon + value (no emoji glyph dependency)
        icon_size = (16, 16)
        x = 12
        y_center = 26

        hp_icon = self._icon_hp.get_surface(for_display=surface, size=icon_size)
        if hp_icon is not None:
            hp_rect = hp_icon.get_rect()
            hp_rect.x = x
            hp_rect.centery = y_center
            surface.blit(hp_icon, hp_rect)
            x = hp_rect.right + 8
        lives = self._font.render(f"{state.lives}", True, pal.HEALTH_RED)
        surface.blit(lives, (x, 18))

        x = x + lives.get_width() + 18
        gold_icon = self._icon_gold.get_surface(for_display=surface, size=icon_size)
        if gold_icon is not None:
            g_rect = gold_icon.get_rect()
            g_rect.x = x
            g_rect.centery = y_center
            surface.blit(gold_icon, g_rect)
            x = g_rect.right + 8
        gold = self._font.render(f"{state.gold}", True, pal.CURRENCY_GOLD)
        surface.blit(gold, (x, 18))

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
            icon_size=(16, 16),
        )

        can_start = state.phase == "between_waves"
        self.start_wave_button.draw(
            surface,
            self._font_small,
            enabled=can_start,
            bg=green,
            fg=pal.TEXT_LIGHT,
            border=green,
            icon_size=(16, 16),
        )

        if state.phase in ("game_over", "victory"):
            self._draw_overlay(surface, state.phase)
            return

        if wave_banner_text and wave_banner_t > 0:
            self._draw_wave_banner(surface, wave_banner_text, wave_banner_t)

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

    def _draw_wave_banner(self, surface: pygame.Surface, text: str, t_left_s: float) -> None:
        total = 1.15
        t = max(0.0, min(total, float(t_left_s)))
        progress = 1.0 - (t / total)

        fade_in = 0.18
        fade_out = 0.32
        alpha = 255
        if progress < fade_in:
            alpha = int(255 * (progress / fade_in))
        elif progress > 1.0 - fade_out:
            alpha = int(255 * ((1.0 - progress) / fade_out))

        alpha = max(0, min(255, alpha))
        if alpha <= 0:
            return

        text_surf = self._font_big.render(text, True, pal.POWER_YELLOW)
        shadow = self._font_big.render(text, True, pal.TEXT_DARK)

        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay_alpha = int(40 * (alpha / 255.0))
        overlay.fill((0, 0, 0, overlay_alpha))

        # Slight upward drift as it fades.
        y = 52 + 52 + int((1.0 - (alpha / 255.0)) * 10)
        x = self._w // 2

        s_rect = shadow.get_rect(center=(x + 3, y + 3))
        t_rect = text_surf.get_rect(center=(x, y))

        shadow.set_alpha(alpha)
        text_surf.set_alpha(alpha)

        overlay.blit(shadow, s_rect)
        overlay.blit(text_surf, t_rect)
        surface.blit(overlay, (0, 0))
