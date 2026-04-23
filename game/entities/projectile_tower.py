from __future__ import annotations

from typing import List, Optional, Tuple

from game.entities.enemy import Enemy
from game.entities.entity import Entity
from game.entities.projectile import Projectile
from game.entities.tower import Tower, TowerStats


class ProjectileTower(Tower):
    SPRITE_PATH: Optional[str] = "assets/sprites/projectile_tower.png"
    COST = 120

    def __init__(self, center: Tuple[int, int]):
        stats = TowerStats(damage=20, range=140.0, fire_rate=1.2)
        super().__init__(center=center, stats=stats, cost=self.COST)

        self._projectile_speed = 320.0

    def attack(self, enemies: List[Enemy]) -> List[Entity]:
        if not self._ready_to_fire():
            return []

        target = self._pick_target(enemies)
        if target is None:
            return []

        self._reset_cooldown()
        return [
            Projectile(
                position=self.position,
                target=target,
                speed=self._projectile_speed,
                damage=self.damage,
            )
        ]

