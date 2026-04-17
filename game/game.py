from __future__ import annotations

from typing import Dict, List, Optional, Set, Tuple

import pygame

from game.game_state import GameState
from game.map import Grid
from game.ui.hud import HUD
from game.ui.sidebar import Sidebar
from game.wave_manager import WaveManager

from game.entities.entity import Entity
from game.entities.enemy import Enemy
from game.entities.projectile_tower import ProjectileTower
from game.entities.splash_tower import SplashTower
from game.entities.tower import Tower


class Game:
    def __init__(self, *, screen_size: Tuple[int, int] = (832, 580)):
        pygame.init()
        pygame.display.set_caption("Tower Defense (dev)")

        self._screen = pygame.display.set_mode(screen_size)
        self._clock = pygame.time.Clock()

        self._grid = Grid()
        self._state = GameState(lives=32)
        self._hud = HUD(screen_size=screen_size)
        self._sidebar = Sidebar(origin=(Grid.COLS * Grid.CELL_SIZE, Grid.HUD_H), size=(Grid.SIDEBAR_W, Grid.ROWS * Grid.CELL_SIZE))

        self._wave_manager = WaveManager(self._grid.path_nodes)

        self._enemies: List[Enemy] = []
        self._towers: List[Tower] = []
        self._projectiles: List[Entity] = []

        self._cell_to_tower: Dict[Tuple[int, int], Tower] = {}

        # Glow / placement mode only after picking a tower in the sidebar; cleared after one place
        self._placement_active = False

        self._running = True
        self._speed = 1

        # Economy tuning
        self._gold_per_kill = 40
        self._gold_wave_clear_bonus = 120

    def run(self) -> None:
        while self._running:
            dt = self._clock.tick(60) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()

        pygame.quit()

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._running = False
                return

            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                if self._state.phase in ("game_over", "victory"):
                    self._reset()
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
            refund = 0
            if isinstance(tower, ProjectileTower):
                refund = ProjectileTower.COST // 2
            elif isinstance(tower, SplashTower):
                refund = SplashTower.COST // 2
            if refund:
                self._state.earn_gold(refund)
            return

        if not self._placement_active:
            return

        if not self._grid.is_buildable_grass(cell):
            return

        center = Grid.cell_to_pixel(*cell)
        kind = self._sidebar.selected_kind
        if kind == "projectile":
            cost = ProjectileTower.COST
            if not self._state.spend_gold(cost):
                return
            tower: Tower = ProjectileTower(center)
        else:
            cost = SplashTower.COST
            if not self._state.spend_gold(cost):
                return
            tower = SplashTower(center)

        self._cell_to_tower[cell] = tower
        self._towers.append(tower)
        self._placement_active = False

    def update(self, dt: float) -> None:
        if self._state.phase in ("game_over", "victory"):
            return

        dt *= float(self._speed)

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
        self._grid.draw(
            self._screen,
            occupied_cells=occupied,
            hovered_cell=hovered,
            placing=placing,
        )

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
        )

        pygame.display.flip()

    def _reset(self) -> None:
        self._state = GameState(lives=10)
        self._wave_manager = WaveManager(self._grid.path_nodes)
        self._enemies.clear()
        self._towers.clear()
        self._projectiles.clear()
        self._cell_to_tower.clear()
        self._placement_active = False
        self._speed = 1

