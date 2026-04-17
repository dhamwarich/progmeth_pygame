from __future__ import annotations

from dataclasses import dataclass


@dataclass
class GameState:
    lives: int = 10
    gold: int = 0
    wave: int = 0
    phase: str = "between_waves"  # between_waves | in_wave | victory | game_over

    def lose_life(self, amount: int = 1) -> None:
        self.lives = max(0, self.lives - int(amount))
        if self.lives <= 0:
            self.phase = "game_over"

    def set_victory(self) -> None:
        self.phase = "victory"

