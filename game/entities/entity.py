from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Tuple

import pygame


class Entity(ABC):
    """
    Base class for all game objects that participate in the update/draw loop.

    Implementations should encapsulate their own state and expose behavior via methods.
    """

    @abstractmethod
    def update(self, dt: float) -> None:
        raise NotImplementedError

    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None:
        raise NotImplementedError

    @property
    @abstractmethod
    def is_alive(self) -> bool:
        """If False, the Game should remove this entity."""
        raise NotImplementedError

    @property
    @abstractmethod
    def position(self) -> Tuple[float, float]:
        raise NotImplementedError

