from __future__ import annotations

from dataclasses import dataclass
from math import hypot
from typing import List, Optional, Tuple

import pygame

from game.entities.entity import Entity
from game.sprite_sheet import SpriteSheet


@dataclass
class EnemyStats:
    hp: int
    speed: float  # pixels per second


class Enemy(Entity):
    SPRITE_PATH: Optional[str] = "assets/sprites/enemy.png"
    SPRITE_SIZE: Optional[Tuple[int, int]] = (28, 28)

    def __init__(self, path_nodes: List[Tuple[int, int]], stats: EnemyStats):
        self._path_nodes = path_nodes
        self._stats = stats
        self._hp = int(stats.hp)

        self._node_idx = 0
        self._x = float(path_nodes[0][0])
        self._y = float(path_nodes[0][1])
        self._reached_base = False

        self._sprite = SpriteSheet(self.SPRITE_PATH)
        self._radius = 14

    @property
    def position(self) -> Tuple[float, float]:
        return (self._x, self._y)

    @property
    def hp(self) -> int:
        return self._hp

    @property
    def reached_base(self) -> bool:
        return self._reached_base

    @property
    def is_alive(self) -> bool:
        return (self._hp > 0) and (not self._reached_base)

    def take_damage(self, amount: int) -> None:
        if amount <= 0 or self._hp <= 0:
            return
        self._hp = max(0, self._hp - int(amount))

    def update(self, dt: float) -> None:
        if self._hp <= 0 or self._reached_base:
            return

        if self._node_idx >= len(self._path_nodes) - 1:
            self._reached_base = True
            return

        tx, ty = self._path_nodes[self._node_idx + 1]
        dx = float(tx) - self._x
        dy = float(ty) - self._y
        dist = hypot(dx, dy)
        if dist <= 0.001:
            self._node_idx += 1
            return

        step = self._stats.speed * dt
        if step >= dist:
            self._x = float(tx)
            self._y = float(ty)
            self._node_idx += 1
        else:
            self._x += dx / dist * step
            self._y += dy / dist * step

    def draw(self, surface: pygame.Surface) -> None:
        sprite = self._sprite.get_surface(for_display=surface, size=self.SPRITE_SIZE)
        if sprite is not None:
            rect = sprite.get_rect(center=(int(self._x), int(self._y)))
            surface.blit(sprite, rect)
        else:
            pygame.draw.circle(surface, (220, 70, 70), (int(self._x), int(self._y)), self._radius)

        # Simple health pip
        if self._hp > 0:
            bar_w = 26
            bar_h = 4
            x0 = int(self._x) - bar_w // 2
            y0 = int(self._y) - self._radius - 10
            pygame.draw.rect(surface, (30, 30, 30), pygame.Rect(x0, y0, bar_w, bar_h))
            ratio = max(0.0, min(1.0, self._hp / max(1, self._stats.hp)))
            pygame.draw.rect(surface, (70, 220, 120), pygame.Rect(x0, y0, int(bar_w * ratio), bar_h))

