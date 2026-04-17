from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import pygame

from game.game_state import GameState
from game.map import Map, TowerSpot
from game.ui.hud import HUD
from game.ui.tower_menu import TowerMenu
from game.wave_manager import WaveManager

from game.entities.entity import Entity
from game.entities.enemy import Enemy
from game.entities.projectile_tower import ProjectileTower
from game.entities.splash_tower import SplashTower
from game.entities.tower import Tower


class Game:
    def __init__(self, *, screen_size: Tuple[int, int] = (820, 520)):
        pygame.init()
        pygame.display.set_caption("Tower Defense (dev)")

        self._screen = pygame.display.set_mode(screen_size)
        self._clock = pygame.time.Clock()

        self._map = Map()
        self._state = GameState(lives=10)
        self._hud = HUD(screen_size=screen_size)
        self._tower_menu = TowerMenu()

        self._wave_manager = WaveManager(self._map.path_nodes)

        self._enemies: List[Enemy] = []
        self._towers: List[Tower] = []
        self._projectiles: List[Entity] = []

        self._spot_to_tower: Dict[int, Tower] = {}
        self._menu_spot_idx: Optional[int] = None

        self._running = True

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

        if self._tower_menu.visible:
            choice = self._tower_menu.handle_click(pos)
            if choice is not None and self._menu_spot_idx is not None:
                spot = self._map.tower_spots[self._menu_spot_idx]
                if self._menu_spot_idx not in self._spot_to_tower:
                    if choice.kind == "projectile":
                        tower: Tower = ProjectileTower(spot.center)
                    else:
                        tower = SplashTower(spot.center)
                    self._spot_to_tower[self._menu_spot_idx] = tower
                    self._towers.append(tower)
                self._menu_spot_idx = None
            return

        if self._state.phase == "between_waves" and self._hud.start_wave_button.hit_test(pos):
            started = self._wave_manager.start_next_wave()
            if started:
                self._state.phase = "in_wave"
                self._state.wave = self._wave_manager.wave_number
            return

        # Clicking a tower spot opens menu if empty
        for idx, spot in enumerate(self._map.tower_spots):
            if spot.contains_point(pos):
                if idx in self._spot_to_tower:
                    return
                self._menu_spot_idx = idx
                self._tower_menu.open((spot.center[0] + 22, spot.center[1] - 18))
                return

    def update(self, dt: float) -> None:
        if self._state.phase in ("game_over", "victory"):
            return

        # Spawn enemies during an active wave
        if self._state.phase == "in_wave":
            self._enemies.extend(self._wave_manager.update(dt))

        # Update enemies and apply base hits
        for e in self._enemies:
            e.update(dt)
            if e.reached_base and e.hp > 0:
                # count as a hit once
                e.take_damage(e.hp)
                self._state.lose_life(1)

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
            if self._wave_manager.wave_number >= self._wave_manager.total_waves:
                self._state.set_victory()
            else:
                self._state.phase = "between_waves"

    def draw(self) -> None:
        self._map.draw(self._screen)

        for t in self._towers:
            t.draw(self._screen)
        for e in self._enemies:
            e.draw(self._screen)
        for p in self._projectiles:
            p.draw(self._screen)

        self._tower_menu.draw(self._screen)
        self._hud.draw(
            self._screen,
            self._state,
            wave_number=self._wave_manager.wave_number,
            total_waves=self._wave_manager.total_waves,
        )

        pygame.display.flip()

    def _reset(self) -> None:
        self._state = GameState(lives=10)
        self._wave_manager = WaveManager(self._map.path_nodes)
        self._enemies.clear()
        self._towers.clear()
        self._projectiles.clear()
        self._spot_to_tower.clear()
        self._tower_menu.close()
        self._menu_spot_idx = None

