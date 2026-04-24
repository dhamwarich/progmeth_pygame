from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from math import hypot
from typing import List, Optional, Tuple

import pygame

from game.entities.enemy import Enemy
from game.entities.projectile import Projectile
from game.sprite_sheet import SpriteSheet

from game.effects import GridBlast


@dataclass(frozen=True)
class TowerStats:
    damage: int
    range: float
    fire_rate: float  # shots per second (for cooldown-based towers)


class Tower(ABC):
    SPRITE_PATH: Optional[str] = None
    SPRITE_SIZE: Optional[Tuple[int, int]] = (48, 48)
    COST: int = 0

    def __init__(self, center: Tuple[int, int], stats: TowerStats, *, cost: int):
        self._x = float(center[0])
        self._y = float(center[1])
        self._stats = stats
        self._cost = int(cost)
        self._alive = True

        self._sprite = SpriteSheet(self.SPRITE_PATH)
        self._cooldown_s = 0.0

    @property
    def position(self) -> Tuple[float, float]:
        return (self._x, self._y)

    @property
    def range(self) -> float:
        return float(self._stats.range)

    @property
    def damage(self) -> int:
        return int(self._stats.damage)

    @property
    def cost(self) -> int:
        return int(self._cost)

    def refund_value(self) -> int:
        return int(self._cost) // 2

    def _is_in_range(self, enemy: Enemy) -> bool:
        ex, ey = enemy.position
        return hypot(ex - self._x, ey - self._y) <= self.range

    def _pick_target(self, enemies: List[Enemy]) -> Optional[Enemy]:
        # Simple targeting: first alive enemy in range.
        for e in enemies:
            if e.is_alive and self._is_in_range(e):
                return e
        return None

    def update(self, dt: float) -> None:
        if self._cooldown_s > 0:
            self._cooldown_s = max(0.0, self._cooldown_s - dt)

    def _ready_to_fire(self) -> bool:
        return self._cooldown_s <= 0.0 and self._stats.fire_rate > 0

    def _reset_cooldown(self) -> None:
        self._cooldown_s = 1.0 / float(self._stats.fire_rate) if self._stats.fire_rate > 0 else 0.0

    @abstractmethod
    def attack(self, enemies: List[Enemy]) -> List[Projectile]:
        """
        Perform an attack. Returns any spawned entities (e.g., projectiles).
        """
        raise NotImplementedError

    def draw(self, surface: pygame.Surface) -> None:
        sprite = self._sprite.get_surface(for_display=surface, size=self.SPRITE_SIZE)
        if sprite is not None:
            rect = sprite.get_rect(center=(int(self._x), int(self._y)))
            surface.blit(sprite, rect)
        else:
            pygame.draw.circle(surface, (90, 150, 240), (int(self._x), int(self._y)), 16)

    def pop_effects(self) -> List[GridBlast]:
        return []

