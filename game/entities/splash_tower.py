from __future__ import annotations

from math import hypot
from typing import List, Optional, Tuple

import pygame

from game.effects import GridBlast
from game.entities.enemy import Enemy
from game.entities.projectile import Projectile
from game.entities.tower import Tower, TowerStats
from game.ui import palette as pal


class SplashTower(Tower):
    SPRITE_PATH: Optional[str] = "assets/sprites/splash_tower.png"
    COST = 200

    def __init__(self, center: Tuple[int, int]):
        # Ice-tower style: effect originates at the tower, so targeting range == AoE radius.
        radius = 96.0
        stats = TowerStats(damage=20, range=radius, fire_rate=0.9)
        super().__init__(center=center, stats=stats, cost=self.COST)
        self._splash_radius = radius
        self._pulse_s = 0.0
        self._blast: Optional[GridBlast] = None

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
        self._blast = GridBlast(
            center_px=(int(self.position[0]), int(self.position[1])),
            radius_px=float(self._splash_radius),
            ttl_s=0.18,
            max_ttl_s=0.18,
            color=pal.POWER_YELLOW,
        )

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
        # Splash VFX is rendered as a grid highlight via the Game's effect queue.

    def pop_effects(self) -> List[GridBlast]:
        if self._blast is None:
            return []
        b = self._blast
        self._blast = None
        return [b]

