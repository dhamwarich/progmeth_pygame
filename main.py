from __future__ import annotations

import pygame

from game.game import Game
from game.ui.start_screen import StartScreen


def main() -> None:
    screen_size = (832, 580)
    pygame.init()
    pygame.display.set_caption("THE TOWER DEFENSE GAME")
    screen = pygame.display.set_mode(screen_size)
    clock = pygame.time.Clock()

    while True:
        difficulty = StartScreen(screen_size=screen_size).run(screen, clock)
        if difficulty is None:
            pygame.quit()
            return

        back_to_menu = Game(screen_size=screen_size, difficulty=difficulty).run()
        if not back_to_menu:
            return


if __name__ == "__main__":
    main()

