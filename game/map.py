from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Set, Tuple

import pygame

from game.ui import palette as pal


Coord = Tuple[int, int]  # (col, row)


@dataclass(frozen=True)
class GridTheme:
    # Environment
    grass_highlight: Tuple[int, int, int] = pal.GRASS_HIGHLIGHT
    grass_base: Tuple[int, int, int] = pal.GRASS_BASE
    grass_shadow: Tuple[int, int, int] = pal.GRASS_SHADOW
    path: Tuple[int, int, int] = pal.PATH_STONE

    # UI-ish accents used on the grid
    border: Tuple[int, int, int] = pal.SIDEBAR_BORDER
    accent: Tuple[int, int, int] = pal.POWER_YELLOW


class Grid:
    CELL_SIZE = 48
    COLS = 14
    ROWS = 11
    HUD_H = 52
    SIDEBAR_W = 160

    # Ordered path cells (col,row) matching the provided HTML blueprint.
    PATH_CELLS: List[Coord] = [
        (0, 1),
        (1, 1),
        (2, 1),
        (3, 1),
        (4, 1),
        (5, 1),
        (6, 1),
        (6, 2),
        (6, 3),
        (7, 3),
        (8, 3),
        (9, 3),
        (10, 3),
        (10, 4),
        (10, 5),
        (9, 5),
        (8, 5),
        (7, 5),
        (6, 5),
        (5, 5),
        (4, 5),
        (3, 5),
        (2, 5),
        (2, 6),
        (2, 7),
        (3, 7),
        (4, 7),
        (5, 7),
        (6, 7),
        (7, 7),
        (8, 7),
        (9, 7),
        (10, 7),
        (11, 7),
        (11, 8),
        (11, 9),
        (12, 9),
        (13, 9),
    ]

    def __init__(self, *, theme: Optional[GridTheme] = None):
        self.theme = theme or GridTheme()

        self.path_cell_set: Set[Coord] = set(self.PATH_CELLS)
        self.path_nodes: List[Tuple[int, int]] = [self.cell_to_pixel(c, r) for (c, r) in self.PATH_CELLS]
        self.base_cell: Coord = self.PATH_CELLS[-1]
        self.base_pos: Tuple[int, int] = self.cell_to_pixel(*self.base_cell)

    @classmethod
    def cell_to_pixel(cls, col: int, row: int) -> Tuple[int, int]:
        x = col * cls.CELL_SIZE + cls.CELL_SIZE // 2
        y = cls.HUD_H + row * cls.CELL_SIZE + cls.CELL_SIZE // 2
        return (x, y)

    @classmethod
    def pixel_to_cell(cls, x: int, y: int) -> Optional[Coord]:
        if y < cls.HUD_H:
            return None
        col = x // cls.CELL_SIZE
        row = (y - cls.HUD_H) // cls.CELL_SIZE
        if 0 <= col < cls.COLS and 0 <= row < cls.ROWS:
            return (int(col), int(row))
        return None

    @classmethod
    def cell_rect(cls, col: int, row: int) -> pygame.Rect:
        return pygame.Rect(col * cls.CELL_SIZE, cls.HUD_H + row * cls.CELL_SIZE, cls.CELL_SIZE, cls.CELL_SIZE)

    def is_path(self, cell: Coord) -> bool:
        return cell in self.path_cell_set

    def is_buildable_grass(self, cell: Coord) -> bool:
        if self.is_path(cell):
            return False
        col, row = cell
        # buildable only if adjacent (4-neighbor) to a path tile
        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (col + dc, row + dr)
            if n in self.path_cell_set:
                return True
        return False

    def draw(self, surface: pygame.Surface, *, occupied_cells: Optional[Set[Coord]] = None) -> None:
        t = self.theme
        surface.fill(t.grass_shadow)

        occupied_cells = occupied_cells or set()

        # Draw cells
        for row in range(self.ROWS):
            for col in range(self.COLS):
                rect = self.cell_rect(col, row)
                cell = (col, row)
                if cell in self.path_cell_set:
                    pygame.draw.rect(surface, t.path, rect)
                    inner = rect.inflate(-10, -10)
                    pygame.draw.rect(surface, t.border, inner, width=1)
                else:
                    # 3-tone deterministic tiling for toy-like depth
                    if (col + row) % 7 == 0:
                        grass = t.grass_highlight
                    elif (col * 3 + row) % 5 == 0:
                        grass = t.grass_shadow
                    else:
                        grass = t.grass_base

                    pygame.draw.rect(surface, grass, rect)

                    pygame.draw.rect(surface, t.border, rect, width=1)

                    if cell in occupied_cells:
                        pygame.draw.rect(surface, t.accent, rect, width=3)
                    elif self.is_buildable_grass(cell):
                        # subtle highlight for buildable grass tiles
                        pygame.draw.rect(surface, pal.GO_GREEN, rect, width=2)

        # Base marker (at final path cell)
        bx, by = self.base_pos
        base_rect = pygame.Rect(0, 0, 34, 34)
        base_rect.center = (bx, by)
        pygame.draw.rect(surface, pal.BUTTON_BACKDROP, base_rect, border_radius=6)
        pygame.draw.rect(surface, t.border, base_rect, width=2, border_radius=6)


# Backwards-compatible alias (old code used Map)
Map = Grid

