import pygame
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, TITLE
from game import Game


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(TITLE)
    Game(screen).run()
    pygame.quit()


if __name__ == "__main__":
    main()
