from __future__ import annotations

from math import hypot
from typing import List, Optional, Tuple

import pygame

from game.entities.enemy import Enemy
from game.entities.projectile import Projectile
from game.entities.tower import Tower, TowerStats


class SplashTower(Tower):
    SPRITE_PATH: Optional[str] = "assets/sprites/splash_tower.png"
    COST = 200

    def __init__(self, center: Tuple[int, int]):
        stats = TowerStats(damage=20, range=140.0, fire_rate=0.9)
        super().__init__(center=center, stats=stats, cost=self.COST)
        self._splash_radius = 55.0
        self._pulse_s = 0.0

    def update(self, dt: float) -> None:
        super().update(dt)
        if self._pulse_s > 0:
            self._pulse_s = max(0.0, self._pulse_s - dt)

    def attack(self, enemies: List[Enemy]) -> List[Projectile]:
        if not self._ready_to_fire():
            return []

        # Only fire if at least one enemy is within tower range.
        has_target = any(e.is_alive and self._is_in_range(e) for e in enemies)
        if not has_target:
            return []

        self._reset_cooldown()
        self._pulse_s = 0.18

        tx, ty = self.position
        for e in enemies:
            if not e.is_alive:
                continue
            ex, ey = e.position
            if hypot(ex - tx, ey - ty) <= self._splash_radius:
                e.take_damage(self.damage)

        return []

    def draw(self, surface: pygame.Surface) -> None:
        super().draw(surface)
        if self._pulse_s > 0:
            x, y = self.position
            r = int(self._splash_radius)
            pygame.draw.circle(surface, (120, 220, 250), (int(x), int(y)), r, width=2)

