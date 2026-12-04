import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    COLOR_P1, COLOR_P2, CAR_MODELS, GameState
)
from model.car import build_car_surface
from model.circuit_maps import CIRCUITS, LEGEND
from model.game_model import GameModel
import math


class GameView:
    """Gère tout l'affichage graphique du jeu (menu, course, informations et fin de partie)."""

    def __init__(self, screen: pygame.Surface):
        """Initialise la fenêtre d'affichage et les différentes polices d'écriture."""
        self.screen = screen
        # SysFont = charge une police d'écriture installée sur l'ordinateur
        self.font = pygame.font.SysFont("Arial", 24)
        self.title_font = pygame.font.SysFont("Arial", 36, bold=True)
        self.small_font = pygame.font.SysFont("Arial", 16)
        self.countdown_font = pygame.font.SysFont("Arial", 140, bold=True)

    def draw(self, model: GameModel) -> None:
        """Efface l'écran et dessine le menu ou la course selon l'état actuel du jeu."""
        self.screen.fill(COLOR_BG)  # remplit tout l'écran avec la couleur de fond
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        pygame.display.flip()  # rafraîchit l'écran pour afficher ce qu'on vient de dessiner

    def _draw_circuit_preview(self, layout: list[str], x: int, y: int) -> None:
        """Dessine un aperçu miniature du circuit aux coordonnées (x, y)."""
        cell = 8
        for r, line in enumerate(layout):
            for c, letter in enumerate(line):
                _, color = LEGEND[letter]
                # dessine un rectangle : (surface, couleur, (x, y, largeur, hauteur))
                pygame.draw.rect(self.screen, color, (x + c * cell, y + r * cell, cell, cell))

    def _draw_player_card(self, title: str, color: tuple, model_idx: int, x: int, y: int) -> None:
        """Dessine la carte de sélection d'un joueur à la position (x, y)."""
        spec = CAR_MODELS[model_idx]
        pygame.draw.rect(self.screen, COLOR_PANEL, (x, y, 320, 380), border_radius=10)
        pygame.draw.rect(self.screen, color, (x, y, 320, 380), 3, border_radius=10)  # 3 = épaisseur du contour

        # render() transforme un texte en image (True = lisse les lettres) et blit() la colle sur l'écran
        self.screen.blit(self.font.render(title, True, color), (x + 65, y + 20))
        self.screen.blit(self.font.render(f"< {spec['name']} >", True, COLOR_TEXT), (x + 85, y + 165))

        # tourne l'image de la voiture de 90° pour qu'elle pointe vers le haut dans le menu
        car_img = pygame.transform.rotate(build_car_surface(color, spec["design"]), 90)
        self.screen.blit(car_img, (x + 145, y + 80))

        # 3 barres de statistiques
        stats = [
            ("Accélération", spec["acceleration"]),
            ("Maniabilité", spec["handling"]),
            ("Aérodynamisme", spec["aerodynamics"]),
        ]
        for i, (label, val) in enumerate(stats):
            bar_y = y + 215 + i * 50
            self.screen.blit(self.small_font.render(label, True, COLOR_TEXT), (x + 25, bar_y))
            pygame.draw.rect(self.screen, (20, 20, 35), (x + 25, bar_y + 22, 270, 12))
            pygame.draw.rect(self.screen, color, (x + 25, bar_y + 22, int(val * 180), 12))

    def _draw_menu(self, model: GameModel) -> None:
        """Affiche le menu de sélection des voitures et du circuit."""
        title = self.title_font.render("PERSONNALISATION DES VOITURES", True, COLOR_ACCENT)
        self.screen.blit(title, (220, 40))

        # Cartes Joueur 1 (gauche) et Joueur 2 (droite)
        self._draw_player_card("JOUEUR 1 (Q / D)", COLOR_P1, model.selected_models[0], 40, 130)
        self._draw_player_card("JOUEUR 2 (← / →)", COLOR_P2, model.selected_models[1], 664, 130)

        # Carte centrale : choix du circuit
        c_idx = model.selected_circuit
        c_data = CIRCUITS[c_idx]
        pygame.draw.rect(self.screen, COLOR_PANEL, (392, 180, 240, 260), border_radius=10)
        pygame.draw.rect(self.screen, COLOR_ACCENT, (392, 180, 240, 260), 2, border_radius=10)

        c_title = self.font.render(f"Circuit {c_idx + 1} / {len(CIRCUITS)}", True, COLOR_ACCENT)
        self.screen.blit(c_title, (450, 195))
        self._draw_circuit_preview(c_data["layout"], 448, 240)
        self.screen.blit(self.small_font.render(f"Objectif : {c_data['laps']} tours", True, COLOR_TEXT), (450, 355))
        self.screen.blit(self.small_font.render("Changer : Z / S ou ↑ / ↓", True, (170, 170, 185)), (430, 390))

        # Instructions en bas
        start_txt = self.font.render("DÉMARRER LA COURSE (Entrée)  |  Quitter (Échap)", True, COLOR_ACCENT)
        self.screen.blit(start_txt, (250, 580))

    def _draw_hud(self, model: GameModel) -> None:
        """Affiche la barre d'informations en haut pendant la course (ATH / HUD)."""
        pygame.draw.rect(self.screen, (15, 15, 25), (0, 0, WINDOW_WIDTH, 36))

        item1 = model.cars[0].held_item.name if model.cars[0].held_item else "Aucun"
        item2 = model.cars[1].held_item.name if model.cars[1].held_item else "Aucun"

        p1_txt = self.small_font.render(f"J1 — Tours : {model.laps[0]}/{model.laps_to_win} | Objet (E) : {item1}", True, COLOR_P1)
        mid_txt = self.small_font.render(f"Circuit {model.selected_circuit + 1}/{len(CIRCUITS)} | Échap : Menu", True, COLOR_ACCENT)
        p2_txt = self.small_font.render(f"J2 — Tours : {model.laps[1]}/{model.laps_to_win} | Objet (Shift D) : {item2}", True, COLOR_P2)

        self.screen.blit(p1_txt, (15, 9))
        self.screen.blit(mid_txt, (415, 9))
        self.screen.blit(p2_txt, (680, 9))

    def _draw_winner_overlay(self, model: GameModel) -> None:
        """Affiche le message de victoire au centre de l'écran."""
        win_color = COLOR_P1 if model.winner == 1 else COLOR_P2
        pygame.draw.rect(self.screen, COLOR_PANEL, (262, 299, 500, 170), border_radius=12)
        pygame.draw.rect(self.screen, win_color, (262, 299, 500, 170), 4, border_radius=12)

        win_txt = self.title_font.render(f"VICTOIRE DU JOUEUR {model.winner} !", True, win_color)
        sub_txt = self.small_font.render("Entrée : Rejouer   |   Échap : Retour au menu", True, COLOR_TEXT)
        self.screen.blit(win_txt, (315, 335))
        self.screen.blit(sub_txt, (355, 410))

    def _draw_racing(self, model: GameModel) -> None:
        """Dessine le circuit, les objets, les pièges, les voitures et les informations en course."""
        if model.circuit is None:
            return
        for row_idx, row in enumerate(model.circuit.grid):
            for col_idx, tile in enumerate(row):
                sprite = tile.get_sprite(TILE_SIZE)  # récupère l'image de la case
                self.screen.blit(
                    sprite, (col_idx * TILE_SIZE, row_idx * TILE_SIZE))
        # Prochain checkpoint de chaque joueur : rouge (J1) ou bleu (J2)
        for i in range(len(model.cars)):
            if i == 0:
                color = COLOR_P1
                radius = TILE_SIZE // 3
            else:
                color = COLOR_P2
                radius = TILE_SIZE // 5
            order = model.circuit.order[i]
            if model.next_cp[i] < len(order):
                numero = order[model.next_cp[i]]
                for (col, row) in model.circuit.checkpoints[numero]:
                    center = (col * TILE_SIZE + TILE_SIZE // 2, row * TILE_SIZE + TILE_SIZE // 2)
                    # draw.circle = dessine un rond plein : (surface, couleur, centre, rayon)
                    pygame.draw.circle(self.screen, color, center, radius)

        for box in model.item_boxes:
            box.draw(self.screen)
        for hazard in model.hazards:
            hazard.draw(self.screen)
        for car in model.cars:
            surf, rect = car.get_rotated_sprite()  # surf = image tournée, rect = position à l'écran
            self.screen.blit(surf, rect)
        self._draw_hud(model)
        self._draw_countdown(model)
        if model.winner is not None:
            self._draw_winner_overlay(model)

    def _draw_countdown(self, model: GameModel) -> None:
        """Affiche 3, 2, 1 puis GO ! au centre de l'écran."""
        if model.countdown > 0:
            # math.ceil = arrondit à l'entier supérieur (ex : 2.1 devient 3)
            text = str(math.ceil(model.countdown))
        elif model.countdown > -1:
            text = "GO !"
        else:
            return
        surf = self.countdown_font.render(text, True, COLOR_ACCENT)
        self.screen.blit(surf, surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)))