from __future__ import annotations

from math import hypot
from typing import Optional, Tuple

import pygame

from game.entities.enemy import Enemy
from game.entities.entity import Entity
from game.sprite_sheet import SpriteSheet


class Projectile(Entity):
    SPRITE_PATH: Optional[str] = "assets/sprites/projectile.png"
    SPRITE_SIZE: Optional[Tuple[int, int]] = (10, 10)

    def __init__(
        self,
        *,
        position: Tuple[float, float],
        target: Enemy,
        speed: float,
        damage: int,
        hit_radius: float = 10.0,
    ):
        self._x = float(position[0])
        self._y = float(position[1])
        self._target = target
        self._speed = float(speed)
        self._damage = int(damage)
        self._hit_radius = float(hit_radius)

        self._alive = True
        self._sprite = SpriteSheet(self.SPRITE_PATH)

    @property
    def position(self) -> Tuple[float, float]:
        return (self._x, self._y)

    @property
    def is_alive(self) -> bool:
        return self._alive

    def update(self, dt: float) -> None:
        if not self._alive:
            return

        if not self._target.is_alive:
            self._alive = False
            return

        tx, ty = self._target.position
        dx = float(tx) - self._x
        dy = float(ty) - self._y
        dist = hypot(dx, dy)

        if dist <= self._hit_radius:
            self._target.take_damage(self._damage)
            self._alive = False
            return

        step = self._speed * dt
        if step >= dist:
            self._x = float(tx)
            self._y = float(ty)
        else:
            self._x += dx / dist * step
            self._y += dy / dist * step

    def draw(self, surface: pygame.Surface) -> None:
        if not self._alive:
            return

        sprite = self._sprite.get_surface(for_display=surface, size=self.SPRITE_SIZE)
        if sprite is not None:
            rect = sprite.get_rect(center=(int(self._x), int(self._y)))
            surface.blit(sprite, rect)
        else:
            pygame.draw.circle(surface, (245, 220, 90), (int(self._x), int(self._y)), 5)

