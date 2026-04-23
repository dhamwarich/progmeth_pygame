from __future__ import annotations

from dataclasses import dataclass


@dataclass
class GameState:
    DEFAULT_LIVES: int = 32
    lives: int = DEFAULT_LIVES
    gold: int = 650
    wave: int = 0
    phase: str = "between_waves"  # between_waves | in_wave | victory | game_over

    def lose_life(self, amount: int = 1) -> None:
        self.lives = max(0, self.lives - int(amount))
        if self.lives <= 0:
            self.phase = "game_over"

    def earn_gold(self, amount: int) -> None:
        if amount <= 0:
            return
        self.gold += int(amount)

    def spend_gold(self, amount: int) -> bool:
        amount = int(amount)
        if amount <= 0:
            return True
        if self.gold < amount:
            return False
        self.gold -= amount
        return True

    def set_victory(self) -> None:
        self.phase = "victory"

