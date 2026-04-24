from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from game.entities.enemy import Enemy, EnemyStats


@dataclass(frozen=True)
class WaveConfig:
    count: int
    hp: int
    speed: float


WAVES: List[WaveConfig] = [
    WaveConfig(count=5, hp=60, speed=90.0),
    WaveConfig(count=8, hp=80, speed=105.0),
    WaveConfig(count=12, hp=100, speed=115.0),
    WaveConfig(count=16, hp=120, speed=125.0),
    WaveConfig(count=20, hp=150, speed=135.0),
]


@dataclass
class WaveManager:
    path_nodes: List[tuple[int, int]]
    hp_mult: float = 1.0

    def __post_init__(self) -> None:
        self._wave_idx = -1
        self._to_spawn = 0
        self._spawn_timer_s = 0.0
        self._spawn_interval_s = 0.75
        self._current_stats: Optional[EnemyStats] = None

    @property
    def wave_number(self) -> int:
        return max(0, self._wave_idx + 1)

    @property
    def total_waves(self) -> int:
        return len(WAVES)

    @property
    def active(self) -> bool:
        return self._to_spawn > 0

    def start_next_wave(self) -> bool:
        if self._wave_idx + 1 >= len(WAVES):
            return False
        self._wave_idx += 1
        cfg = WAVES[self._wave_idx]
        self._to_spawn = int(cfg.count)
        hp = int(max(1, round(float(cfg.hp) * float(self.hp_mult))))
        self._current_stats = EnemyStats(hp=hp, speed=float(cfg.speed))
        self._spawn_timer_s = 0.0
        return True

    def update(self, dt: float) -> List[Enemy]:
        spawned: List[Enemy] = []
        if self._to_spawn <= 0 or self._current_stats is None:
            return spawned

        self._spawn_timer_s -= dt
        while self._to_spawn > 0 and self._spawn_timer_s <= 0.0:
            spawned.append(Enemy(self.path_nodes, self._current_stats))
            self._to_spawn -= 1
            self._spawn_timer_s += self._spawn_interval_s
        return spawned

    def is_wave_complete(self, enemies: List[Enemy]) -> bool:
        if self._to_spawn > 0:
            return False
        return all((not e.is_alive) for e in enemies)

