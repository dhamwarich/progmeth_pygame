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
    range_px: float
    factory: Callable[[tuple[int, int]], Tower]
    splash_radius_px: float = 0.0


TOWERS: List[TowerDef] = [
    TowerDef(
        kind="splash",
        name="CANNON",
        cost=SplashTower.COST,
        desc="Slow. Big AoE blast.",
        thumbnail_path="assets/sprites/splash_tower.png",
        range_px=96.0,
        splash_radius_px=96.0,
        factory=SplashTower,
    ),
    TowerDef(
        kind="projectile",
        name="TURRET",
        cost=ProjectileTower.COST,
        desc="Fast shots. Good range.",
        thumbnail_path="assets/sprites/projectile_tower.png",
        range_px=140.0,
        factory=ProjectileTower,
    ),
]


def get_tower_def(kind: str) -> TowerDef:
    for t in TOWERS:
        if t.kind == kind:
            return t
    raise KeyError(f"Unknown tower kind: {kind!r}")

