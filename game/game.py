from __future__ import annotations

from typing import Dict, List, Optional, Set, Tuple

import pygame

from game.game_state import GameState
from game.map import CellOverlay, Grid
from game.sprite_sheet import SpriteSheet
from game.ui.hud import HUD
from game.ui.sidebar import Sidebar
from game.ui import palette as pal
from game.wave_manager import WaveManager

from game.difficulty import Difficulty, EASY
from game.effects import GridBlast
from game.entities.enemy import Enemy
from game.entities.projectile import Projectile
from game.entities.tower import Tower
from game.tower_catalog import get_tower_def


class Game:
    def __init__(self, *, screen_size: Tuple[int, int] = (832, 580), difficulty: Difficulty = EASY):
        if not pygame.get_init():
            pygame.init()
        pygame.display.set_caption("THE TOWER DEFENSE GAME")

        # If `main.py` already created a window (start screen), reuse it to avoid
        # tearing the display down (which can cause a one-frame "flash").
        if pygame.display.get_surface() is None:
            self._screen = pygame.display.set_mode(screen_size)
        else:
            self._screen = pygame.display.get_surface()
        self._clock = pygame.time.Clock()

        self._grid = Grid()
        self._difficulty = difficulty
        self._state = GameState(lives=int(difficulty.lives))
        self._hud = HUD(screen_size=screen_size)
        self._sidebar = Sidebar(origin=(Grid.COLS * Grid.CELL_SIZE, Grid.HUD_H), size=(Grid.SIDEBAR_W, Grid.ROWS * Grid.CELL_SIZE))

        self._wave_manager = WaveManager(self._grid.path_nodes, hp_mult=float(difficulty.enemy_hp_mult))

        self._enemies: List[Enemy] = []
        self._towers: List[Tower] = []
        self._projectiles: List[Projectile] = []

        self._cell_to_tower: Dict[Tuple[int, int], Tower] = {}

        # Glow / placement mode only after picking a tower in the sidebar; cleared after one place
        self._placement_active = False

        self._running = True
        self._speed = 1
        self._return_to_menu = False

        self._ghost_sprites: Dict[str, SpriteSheet] = {}
        self._grid_blasts: List[GridBlast] = []

        self._wave_banner_s = 0.0
        self._wave_banner_text: Optional[str] = None

        # Economy tuning
        self._gold_per_kill = 40
        self._gold_wave_clear_bonus = 120

    def run(self) -> bool:
        while self._running:
            dt = self._clock.tick(60) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()

        # `bool` return value is used by `main.py` to choose between:
        # - return to the start screen (True)
        # - fully quit the app (False, window closed, etc)
        if self._return_to_menu:
            return True
        pygame.quit()
        return False

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._running = False
                return

            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                if self._state.phase in ("game_over", "victory"):
                    self._reset()
                return

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                # First ESC cancels a pending tower placement; a second press returns
                # to the main menu. This avoids "surprise" menu exits while selecting.
                if self._placement_active:
                    self._placement_active = False
                    return
                self._return_to_menu = True
                self._running = False
                return

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_click(event.pos)

    def _handle_click(self, pos: Tuple[int, int]) -> None:
        if self._state.phase in ("game_over", "victory"):
            return

        # Sidebar: choosing a tower card enters placement mode
        if self._sidebar.contains_point(pos):
            if self._sidebar.handle_click(pos):
                self._placement_active = True
            return

        # HUD buttons
        if self._hud.speed_button.hit_test(pos):
            self._speed = 1 if self._speed > 1 else 2
            return

        if self._state.phase == "between_waves" and self._hud.start_wave_button.hit_test(pos):
            started = self._wave_manager.start_next_wave()
            if started:
                self._state.phase = "in_wave"
                self._state.wave = self._wave_manager.wave_number
                self._wave_banner_text = f"WAVE {self._wave_manager.wave_number}"
                self._wave_banner_s = 1.15
            return

        # Grid click: place/remove tower
        cell = Grid.pixel_to_cell(pos[0], pos[1])
        if cell is None:
            return

        if cell in self._cell_to_tower:
            # remove + refund half
            tower = self._cell_to_tower.pop(cell)
            if tower in self._towers:
                self._towers.remove(tower)
            refund = tower.refund_value()
            if refund > 0:
                self._state.earn_gold(refund)
            return

        if not self._placement_active:
            return

        if not self._grid.is_buildable_grass(cell):
            return

        center = Grid.cell_to_pixel(*cell)
        kind = self._sidebar.selected_kind
        tower_def = get_tower_def(kind)
        if not self._state.spend_gold(tower_def.cost):
            return
        tower: Tower = tower_def.factory(center)

        self._cell_to_tower[cell] = tower
        self._towers.append(tower)
        self._placement_active = False

    def update(self, dt: float) -> None:
        if self._state.phase in ("game_over", "victory"):
            return

        dt *= float(self._speed)

        if self._wave_banner_s > 0:
            self._wave_banner_s = max(0.0, self._wave_banner_s - dt)
            if self._wave_banner_s <= 0:
                self._wave_banner_text = None

        # Spawn enemies during an active wave
        if self._state.phase == "in_wave":
            self._enemies.extend(self._wave_manager.update(dt))

        # Update enemies and apply base hits
        prev_alive = {id(e): e.is_alive for e in self._enemies}
        for e in self._enemies:
            e.update(dt)
            if e.reached_base and e.hp > 0:
                # count as a hit once
                e.take_damage(e.hp)
                self._state.lose_life(1)

        # Reward kills
        for e in self._enemies:
            if prev_alive.get(id(e), False) and (not e.is_alive) and (not e.reached_base):
                self._state.earn_gold(self._gold_per_kill)

        # Update towers + attacks
        for t in self._towers:
            t.update(dt)
            spawned = t.attack(self._enemies)
            if spawned:
                self._projectiles.extend(spawned)
            effects = t.pop_effects()
            if effects:
                self._grid_blasts.extend(effects)

        for b in self._grid_blasts:
            b.ttl_s = max(0.0, float(b.ttl_s) - dt)
        self._grid_blasts = [b for b in self._grid_blasts if b.ttl_s > 0]

        # Update projectiles
        for p in self._projectiles:
            p.update(dt)

        # Cleanup
        self._enemies = [e for e in self._enemies if e.is_alive or e.reached_base]
        self._projectiles = [p for p in self._projectiles if p.is_alive]

        # Wave completion & victory
        if self._state.phase == "in_wave" and self._wave_manager.is_wave_complete(self._enemies):
            # Clear bonus so each wave can fund at least one new tower.
            self._state.earn_gold(self._gold_wave_clear_bonus)
            if self._wave_manager.wave_number >= self._wave_manager.total_waves:
                self._state.set_victory()
            else:
                self._state.phase = "between_waves"

    def draw(self) -> None:
        occupied: Set[Tuple[int, int]] = set(self._cell_to_tower.keys())
        mx, my = pygame.mouse.get_pos()
        hovered = Grid.pixel_to_cell(mx, my)
        placing = self._placement_active and self._state.phase not in ("game_over", "victory")

        overlays: List[CellOverlay] = []
        ghost_surface: Optional[pygame.Surface] = None
        ghost_center: Optional[Tuple[int, int]] = None
        ghost_valid = False

        if placing and hovered is not None:
            ghost_valid = hovered not in occupied and self._grid.is_buildable_grass(hovered)
            ghost_center = Grid.cell_to_pixel(*hovered)

            kind = self._sidebar.selected_kind
            tower_def = get_tower_def(kind)

            # Splash towers: preview their AoE radius (ice-tower style) rather than showing
            # a separate targeting ring.
            preview_primary_radius: Optional[float] = None
            preview_primary_color = pal.POWER_YELLOW
            preview_primary_fill = 60
            preview_primary_border = 2
            preview_primary_border_alpha = 230

            if tower_def.splash_radius_px > 0:
                preview_primary_radius = float(tower_def.splash_radius_px)
                preview_primary_color = pal.POWER_YELLOW
                preview_primary_fill = 80
                preview_primary_border = 3
                preview_primary_border_alpha = 240
            elif tower_def.range_px > 0:
                preview_primary_radius = float(tower_def.range_px)

            if ghost_valid and preview_primary_radius is not None and preview_primary_radius > 0:
                cx, cy = ghost_center
                r = float(preview_primary_radius)
                in_range: Set[Tuple[int, int]] = set()
                for row in range(Grid.ROWS):
                    for col in range(Grid.COLS):
                        px, py = Grid.cell_to_pixel(col, row)
                        dx = float(px) - float(cx)
                        dy = float(py) - float(cy)
                        if (dx * dx + dy * dy) <= r * r:
                            in_range.add((col, row))

                overlays.append(
                    CellOverlay(
                        cells=in_range,
                        color=preview_primary_color,
                        fill_alpha=preview_primary_fill,
                        border_width=preview_primary_border,
                        border_alpha=preview_primary_border_alpha,
                    )
                )

            if tower_def.thumbnail_path:
                sheet = self._ghost_sprites.get(tower_def.thumbnail_path)
                if sheet is None:
                    sheet = SpriteSheet(tower_def.thumbnail_path)
                    self._ghost_sprites[tower_def.thumbnail_path] = sheet

                ghost_surface = sheet.get_surface(for_display=self._screen, size=(48, 48))
                if ghost_surface is not None:
                    ghost_surface = ghost_surface.copy()
                    ghost_surface.set_alpha(175 if ghost_valid else 110)

        if self._grid_blasts:
            blast_cells: Set[Tuple[int, int]] = set()
            best_alpha = 0
            best_border_alpha = 0
            blast_color = pal.POWER_YELLOW
            for b in self._grid_blasts:
                if b.max_ttl_s <= 0:
                    continue
                blast_color = b.color
                t_norm = max(0.0, min(1.0, float(b.ttl_s) / float(b.max_ttl_s)))
                alpha = int(35 + 140 * t_norm)
                border_alpha = int(80 + 170 * t_norm)
                best_alpha = max(best_alpha, alpha)
                best_border_alpha = max(best_border_alpha, border_alpha)

                cx, cy = b.center_px
                r = float(b.radius_px)
                for row in range(Grid.ROWS):
                    for col in range(Grid.COLS):
                        cell = (col, row)
                        if not self._grid.is_path(cell):
                            continue
                        px, py = Grid.cell_to_pixel(col, row)
                        dx = float(px) - float(cx)
                        dy = float(py) - float(cy)
                        if (dx * dx + dy * dy) <= r * r:
                            blast_cells.add(cell)

            if blast_cells:
                overlays.append(
                    CellOverlay(
                        cells=blast_cells,
                        color=blast_color,
                        fill_alpha=best_alpha,
                        border_width=2,
                        border_alpha=best_border_alpha,
                    )
                )

        self._grid.draw(
            self._screen,
            occupied_cells=occupied,
            hovered_cell=hovered,
            placing=placing,
            overlays=overlays or None,
        )

        if placing and ghost_surface is not None and ghost_center is not None:
            rect = ghost_surface.get_rect(center=ghost_center)
            self._screen.blit(ghost_surface, rect)

        for t in self._towers:
            t.draw(self._screen)
        for e in self._enemies:
            e.draw(self._screen)
        for p in self._projectiles:
            p.draw(self._screen)

        self._sidebar.draw(self._screen, gold=self._state.gold)
        self._hud.draw(
            self._screen,
            self._state,
            wave_number=self._wave_manager.wave_number,
            total_waves=self._wave_manager.total_waves,
            speed=self._speed,
            wave_banner_text=self._wave_banner_text,
            wave_banner_t=self._wave_banner_s,
        )

        pygame.display.flip()

    def _reset(self) -> None:
        self._state = GameState(lives=int(self._difficulty.lives))
        self._wave_manager = WaveManager(self._grid.path_nodes, hp_mult=float(self._difficulty.enemy_hp_mult))
        self._enemies.clear()
        self._towers.clear()
        self._projectiles.clear()
        self._cell_to_tower.clear()
        self._placement_active = False
        self._speed = 1

