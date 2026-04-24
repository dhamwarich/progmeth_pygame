from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Set, Tuple

import pygame

from game.ui import palette as pal


Coord = Tuple[int, int]  # (col, row)


@dataclass(frozen=True)
class CellOverlay:
    cells: Set[Coord]
    color: Tuple[int, int, int]
    fill_alpha: int = 80
    border_width: int = 0
    border_alpha: int = 200


@dataclass(frozen=True)
class GridTheme:
    # Environment: two grass tones (elevation illusion — path-adjacent is darker)
    grass: Tuple[int, int, int] = pal.GRASS_BASE
    grass_adjacent: Tuple[int, int, int] = pal.GRASS_NEAR_PATH
    path: Tuple[int, int, int] = pal.PATH_STONE

    border: Tuple[int, int, int] = pal.SIDEBAR_BORDER  # base marker trim only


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

    def draw(
        self,
        surface: pygame.Surface,
        *,
        occupied_cells: Optional[Set[Coord]] = None,
        hovered_cell: Optional[Coord] = None,
        placing: bool = False,
        overlays: Optional[List[CellOverlay]] = None,
    ) -> None:
        t = self.theme
        occupied_cells = occupied_cells or set()
        surface.fill(t.grass)

        for row in range(self.ROWS):
            for col in range(self.COLS):
                rect = self.cell_rect(col, row)
                cell = (col, row)
                if cell in self.path_cell_set:
                    pygame.draw.rect(surface, t.path, rect)
                else:
                    if self.is_buildable_grass(cell):
                        pygame.draw.rect(surface, t.grass_adjacent, rect)
                    else:
                        pygame.draw.rect(surface, t.grass, rect)

        if overlays:
            for ov in overlays:
                for cell in ov.cells:
                    col, row = cell
                    if not (0 <= col < self.COLS and 0 <= row < self.ROWS):
                        continue
                    rect = self.cell_rect(col, row)
                    fill = pygame.Surface((self.CELL_SIZE, self.CELL_SIZE), pygame.SRCALPHA)
                    fill.fill((ov.color[0], ov.color[1], ov.color[2], int(ov.fill_alpha)))
                    surface.blit(fill, rect.topleft)
                    if ov.border_width > 0:
                        border = pygame.Surface((self.CELL_SIZE, self.CELL_SIZE), pygame.SRCALPHA)
                        pygame.draw.rect(
                            border,
                            (ov.color[0], ov.color[1], ov.color[2], int(ov.border_alpha)),
                            border.get_rect(),
                            width=int(ov.border_width),
                        )
                        surface.blit(border, rect.topleft)

        if placing and hovered_cell is not None:
            hc = hovered_cell
            if hc not in occupied_cells and self.is_buildable_grass(hc):
                rect = self.cell_rect(hc[0], hc[1])
                glow = pygame.Surface((self.CELL_SIZE, self.CELL_SIZE), pygame.SRCALPHA)
                glow.fill((pal.GO_GREEN[0], pal.GO_GREEN[1], pal.GO_GREEN[2], 90))
                surface.blit(glow, rect.topleft)
                pygame.draw.rect(surface, pal.GO_GREEN, rect, width=3)

        # Base marker (at final path cell)
        bx, by = self.base_pos
        base_rect = pygame.Rect(0, 0, 34, 34)
        base_rect.center = (bx, by)
        pygame.draw.rect(surface, pal.BUTTON_BACKDROP, base_rect, border_radius=6)
        pygame.draw.rect(surface, t.border, base_rect, width=2, border_radius=6)


# Backwards-compatible alias (old code used Map)
Map = Grid
