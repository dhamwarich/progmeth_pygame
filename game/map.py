from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

import pygame


@dataclass(frozen=True)
class TowerSpot:
    center: Tuple[int, int]
    radius: int = 18

    def contains_point(self, pos: Tuple[int, int]) -> bool:
        x, y = pos
        cx, cy = self.center
        dx = x - cx
        dy = y - cy
        return (dx * dx + dy * dy) <= (self.radius * self.radius)


class Map:
    def __init__(self):
        # Hardcoded path nodes: start -> base
        self.path_nodes: List[Tuple[int, int]] = [
            (40, 140),
            (220, 140),
            (220, 360),
            (520, 360),
            (520, 180),
            (760, 180),
        ]

        # Hardcoded tower spots near the path
        self.tower_spots: List[TowerSpot] = [
            TowerSpot((140, 90)),
            TowerSpot((140, 230)),
            TowerSpot((300, 260)),
            TowerSpot((360, 420)),
            TowerSpot((460, 300)),
            TowerSpot((600, 420)),
            TowerSpot((640, 120)),
        ]

        self.base_pos = self.path_nodes[-1]

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill((24, 26, 30))

        # Draw enemy path
        pygame.draw.lines(surface, (140, 120, 90), False, self.path_nodes, width=18)
        pygame.draw.lines(surface, (70, 60, 45), False, self.path_nodes, width=3)

        # Draw base
        bx, by = self.base_pos
        pygame.draw.rect(surface, (200, 200, 220), pygame.Rect(bx - 18, by - 18, 36, 36), border_radius=6)
        pygame.draw.rect(surface, (60, 60, 75), pygame.Rect(bx - 18, by - 18, 36, 36), width=2, border_radius=6)

        # Draw tower placement spots
        for spot in self.tower_spots:
            cx, cy = spot.center
            pygame.draw.circle(surface, (65, 75, 90), (cx, cy), spot.radius)
            pygame.draw.circle(surface, (110, 125, 150), (cx, cy), spot.radius, width=2)

