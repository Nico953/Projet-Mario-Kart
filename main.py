import pygame
from controller.game_controller import GameController


def main():
    """Point d'entrée : initialise Pygame, lance le jeu puis ferme proprement."""
    pygame.init()
    # set_caption = définit le titre affiché tout en haut de la fenêtre
    pygame.display.set_caption("Projet Python - Jeu de course 2D")

    controller = GameController()
    controller.run()

    pygame.quit()


if __name__ == "__main__":
    main()