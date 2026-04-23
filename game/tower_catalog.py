from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, List

from game.entities.projectile_tower import ProjectileTower
from game.entities.splash_tower import SplashTower
from game.entities.tower import Tower


@dataclass(frozen=True)
class TowerDef:
    kind: str
    name: str
    cost: int
    desc: str
    thumbnail_path: str
    factory: Callable[[tuple[int, int]], Tower]


TOWERS: List[TowerDef] = [
    TowerDef(
        kind="splash",
        name="CANNON",
        cost=SplashTower.COST,
        desc="Slow. Big AoE blast.",
        thumbnail_path="assets/sprites/splash_tower.png",
        factory=SplashTower,
    ),
    TowerDef(
        kind="projectile",
        name="TURRET",
        cost=ProjectileTower.COST,
        desc="Fast shots. Good range.",
        thumbnail_path="assets/sprites/projectile_tower.png",
        factory=ProjectileTower,
    ),
]


def get_tower_def(kind: str) -> TowerDef:
    for t in TOWERS:
        if t.kind == kind:
            return t
    raise KeyError(f"Unknown tower kind: {kind!r}")

