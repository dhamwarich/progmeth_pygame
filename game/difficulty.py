from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Difficulty:
    name: str
    lives: int
    enemy_hp_mult: float


EASY = Difficulty(name="EASY", lives=32, enemy_hp_mult=1.0)
MEDIUM = Difficulty(name="MEDIUM", lives=24, enemy_hp_mult=1.25)
HARD = Difficulty(name="HARD", lives=16, enemy_hp_mult=1.6)

