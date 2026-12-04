import math
import pygame
from model.terrain_tempo import ROAD
from constants import (
    CAR_ACCELERATION, CAR_TURN_RATE, CAR_AIR_DRAG, WALL_BOUNCE,
    CAR_WIDTH, CAR_HEIGHT, TILE_SIZE
)


def build_car_surface(color: tuple[int, int, int], design: str = "sport") -> pygame.Surface:
    """Dessine la voiture pointée vers la droite selon le modèle choisi dans le menu."""
    # SRCALPHA = active la transparence autour de la voiture pour éviter un rectangle noir sur la route
    surf = pygame.Surface((CAR_HEIGHT, CAR_WIDTH), pygame.SRCALPHA)
    w, h = CAR_HEIGHT, CAR_WIDTH  # w = longueur (50px), h = largeur (30px)

    # 4 roues noires aux quatre coins : (x, y, largeur, hauteur)
    pygame.draw.rect(surf, (20, 20, 20), (6, 0, 10, 4))
    pygame.draw.rect(surf, (20, 20, 20), (w - 16, 0, 10, 4))
    pygame.draw.rect(surf, (20, 20, 20), (6, h - 4, 10, 4))
    pygame.draw.rect(surf, (20, 20, 20), (w - 16, h - 4, 10, 4))

    if design == "formula":
        # Formule 1 : aileron arrière, corps fin, aileron avant blanc
        pygame.draw.rect(surf, color, (2, 4, 6, h - 8))
        pygame.draw.rect(surf, color, (8, 8, w - 14, h - 16))
        pygame.draw.rect(surf, (255, 255, 255), (w - 6, 4, 4, h - 8))
    elif design == "muscle":
        # Dragster : carrosserie large avec une bande blanche au milieu
        pygame.draw.rect(surf, color, (2, 3, w - 4, h - 6))
        pygame.draw.rect(surf, (255, 255, 255), (4, h // 2 - 2, w - 8, 4))
    elif design == "compact":
        # Agile : voiture plus courte avec coins arrondis (border_radius)
        pygame.draw.rect(surf, color, (8, 4, w - 14, h - 8), border_radius=8)
    else:
        # Équilibrée ("sport") : carrosserie classique avec pare-brise à droite (l'avant)
        pygame.draw.rect(surf, color, (3, 4, w - 6, h - 8), border_radius=5)
        pygame.draw.rect(surf, (40, 50, 70), (25, 7, 10, h - 14))

    return surf


class Car:
    """Voiture pilotée par un joueur.

    La position et la vitesse sont des vecteurs en pixels, vitesse en pixels
    par image. L'angle est en degrés, en convention trigonométrique 0 = vers la droite, 90 = vers le haut de l'écran.
    """

    def __init__(self, start_col: int, start_row: int,
                 color: tuple[int, int, int] = (255, 0, 0),
                 model_spec: dict | None = None):
        """Initialise la position, la physique, les effets et le modèle choisi de la voiture."""
        # Vector2 stocke deux coordonnées (x, y) pour faciliter les calculs de déplacement
        self.position = pygame.Vector2(start_col * TILE_SIZE + TILE_SIZE / 2, start_row * TILE_SIZE + TILE_SIZE / 2)
        self.velocity = pygame.Vector2(0, 0)
        self.angle = 270.0
        self.throttle = 0  # gaz : 1 = accélère, -1 = freine/recule, 0 = rien
        self.steering = 0  # volant : 1 = gauche, -1 = droite, 0 = tout droit
        self.terrain = ROAD
        self.drifting = False
        self.color = color
        self.effects = []
        self.acceleration_factor = 1.0
        self.invincible = False
        self.held_item = None  # objet actuellement tenu par le joueur (None si aucun)

        # Caractéristiques et design du modèle choisi dans le menu
        spec = model_spec or {}
        self.model_name = spec.get("name", "Équilibrée")
        self.model_acceleration = spec.get("acceleration", 1.0)
        self.model_handling = spec.get("handling", 1.0)
        self.model_aerodynamics = spec.get("aerodynamics", 1.0)
        self.design = spec.get("design", "sport")
        self.sprite = self.build_sprite()

    def accelerate(self) -> None:
        """Demande une accélération pour la prochaine mise à jour."""
        self.throttle = 1

    def brake(self) -> None:
        """Demande un freinage ou une marche arrière si la voiture est arrêtée."""
        self.throttle = -1

    def turn_left(self) -> None:
        """Augmente l'angle de braquage sens trigonométrique."""
        self.steering = 1

    def turn_right(self) -> None:
        """Diminue l'angle de braquage."""
        self.steering = -1

    def add_effect(self, effect) -> None:
        """Ajoute un effet à la voiture, sauf s'il est négatif et qu'elle est invincible."""
        if effect.harmful and self.invincible:
            return
        effect.on_start(self)
        self.effects.append(effect)

    def update_effects(self) -> None:
        """Applique les effets actifs pour cette image et retire ceux qui sont finis."""
        self.acceleration_factor = 1.0
        self.invincible = False
        for effect in self.effects:
            effect.apply(self)
            effect.tick()
        self.effects = [e for e in self.effects if not e.is_finished()]

    def forward(self) -> pygame.Vector2:
        """Vecteur unitaire dans la direction où pointe la voiture.
        Le signe moins vient de l'axe y de l'écran, qui va vers le bas.
        """
        # math.radians() convertit les degrés en radians (obligatoire pour cos et sin)
        rad = math.radians(self.angle)
        return pygame.Vector2(math.cos(rad), -math.sin(rad))

    # frozenset() = ensemble vide non modifiable utilisé par défaut si aucun mur n'est donné
    def update_position(self, walls: set = frozenset()) -> None:
        """Met à jour l'orientation, la vitesse et la position pour une image.
        La vitesse est décomposée en une partie longitudinale, dans l'axe de
        la voiture et une partie latérale. La partie latérale
        décide si la voiture adhère ou dérape, selon le terrain.
        """
        self.update_effects()
        # dot() = produit scalaire : mesure la vitesse réelle dans l'axe où pointe la voiture
        speed = self.velocity.dot(self.forward())
        # Prise en compte de la maniabilité du modèle choisi
        self.angle += self.steering * CAR_TURN_RATE * self.model_handling * speed
        front = self.forward()
        side = pygame.Vector2(-front.y, front.x)  # vecteur perpendiculaire (sur le côté)
        v_long = self.velocity.dot(front)  # vitesse vers l'avant
        v_lat = self.velocity.dot(side)    # vitesse de glissade sur le côté
        # Prise en compte de l'accélération du modèle choisi
        v_long += (self.throttle * CAR_ACCELERATION * self.model_acceleration * self.terrain.traction * self.acceleration_factor)
        self.drifting = abs(v_lat) > self.terrain.drift_threshold
        if self.drifting:
            v_lat *= 1 - self.terrain.drift_friction
        else:
            v_lat = 0
        self.velocity = front * v_long + side * v_lat
        # Réduction des frottements de l'air selon l'aérodynamisme du modèle
        self.velocity *= 1 - (CAR_AIR_DRAG / self.model_aerodynamics)
        self.move(walls)
        self.throttle = 0
        self.steering = 0

    def hits_wall(self, pos: pygame.Vector2, walls: set) -> bool:
        """Indique si la voiture placée en pos toucherait une case mur.
        On teste les 4 coins d'un carré centré sur la voiture.
        """
        r = CAR_WIDTH / 2
        for dx in (-r, r):
            for dy in (-r, r):
                cell = (int((pos.x + dx) // TILE_SIZE), int((pos.y + dy) // TILE_SIZE))
                if cell in walls:
                    return True
        return False

    def move(self, walls: set) -> None:
        """Déplace la voiture axe par axe et la fait rebondir contre les murs."""
        next_x = pygame.Vector2(self.position.x + self.velocity.x, self.position.y)
        if self.hits_wall(next_x, walls):
            self.velocity.x *= -WALL_BOUNCE
        else:
            self.position.x = next_x.x

        next_y = pygame.Vector2(self.position.x, self.position.y + self.velocity.y)
        if self.hits_wall(next_y, walls):
            self.velocity.y *= -WALL_BOUNCE
        else:
            self.position.y = next_y.y

    def build_sprite(self) -> pygame.Surface:
        """Dessine la voiture pointée vers la droite (angle 0)."""
        return build_car_surface(self.color, self.design)

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Renvoie l'image tournée selon l'angle et son rectangle centré."""
        rotated = pygame.transform.rotate(self.sprite, self.angle)
        # get_rect(center=...) place le centre de l'image pile sur la position de la voiture
        rect = rotated.get_rect(center=(int(self.position.x), int(self.position.y)))
        return rotated, rect