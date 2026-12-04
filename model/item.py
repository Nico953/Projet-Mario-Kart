from abc import ABC, abstractmethod
import random
import pygame
from constants import TILE_SIZE
from model.effects import BoostEffect, SlowEffect, StunEffect, InvincibilityEffect


class Rarity:
    """Niveaux de rareté des objets et couleurs associées."""
    COMMUN = "Commun"
    RARE = "Rare"
    EPIQUE = "Épique"
    LEGENDAIRE = "Légendaire"

    COLORS = {
        COMMUN: (185, 185, 195),
        RARE: (65, 155, 255),
        EPIQUE: (185, 75, 245),
        LEGENDAIRE: (255, 195, 0),
    }


# ABC = classe abstraite : sert de modèle, on ne peut pas créer un "Item()" tout seul
class Item(ABC):
    """Classe mère abstraite représentant un objet récupérable par un joueur."""

    def __init__(self, name: str, rarity: str):
        """Enregistre le nom, la rareté et la couleur de l'objet."""
        self.name = name
        self.rarity = rarity
        self.color = Rarity.COLORS[rarity]

    @abstractmethod  # oblige chaque classe enfant à écrire sa propre méthode use()
    def use(self, user_car, model) -> None:
        """Déclenche l'effet de l'objet lors de son activation par le joueur."""


class MushroomItem(Item):
    """Objet commun : applique un boost d'accélération temporaire."""

    def __init__(self):
        """Crée un champignon de rareté commune."""
        super().__init__("Champignon", Rarity.COMMUN)  # appelle le __init__ de Item

    def use(self, user_car, model) -> None:
        """Donne un boost de vitesse pendant 1,5 seconde au joueur."""
        user_car.add_effect(BoostEffect(seconds=1.5, factor=2.0))


class BananaItem(Item):
    """Objet commun : dépose une banane derrière la voiture."""

    def __init__(self):
        """Crée une banane de rareté commune."""
        super().__init__("Banane", Rarity.COMMUN)

    def use(self, user_car, model) -> None:
        """Pose une banane juste derrière la voiture sur la piste."""
        # forward() pointe devant, donc soustraire forward() place l'objet derrière
        drop_pos = user_car.position - user_car.forward() * (TILE_SIZE * 0.7)
        model.hazards.append(BananaHazard(drop_pos.x, drop_pos.y))


class BombItem(Item):
    """Objet rare : pose une bombe à retardement sur la piste."""

    def __init__(self):
        """Crée une bombe de rareté rare."""
        super().__init__("Bombe", Rarity.RARE)

    def use(self, user_car, model) -> None:
        """Pose une bombe derrière la voiture qui explosera après 2 secondes."""
        drop_pos = user_car.position - user_car.forward() * (TILE_SIZE * 0.8)
        model.hazards.append(BombHazard(drop_pos.x, drop_pos.y, fuse_time=2.0))


class StarItem(Item):
    """Objet épique : rend la voiture insensible aux effets négatifs."""

    def __init__(self):
        """Crée une étoile de rareté épique."""
        super().__init__("Étoile", Rarity.EPIQUE)

    def use(self, user_car, model) -> None:
        """Protège le joueur contre les pièges pendant 10 secondes."""
        user_car.add_effect(InvincibilityEffect(seconds=10.0))


class BlueShellItem(Item):
    """Objet légendaire : fait tomber une bombe directement sur l'adversaire."""

    def __init__(self):
        """Crée une carapace bleue de rareté légendaire."""
        super().__init__("Carapace bleue", Rarity.LEGENDAIRE)

    def use(self, user_car, model) -> None:
        """Cible l'autre voiture et pose une bombe rapide sur sa position."""
        for car in model.cars:
            if car is not user_car:
                model.hazards.append(BombHazard(car.position.x, car.position.y, fuse_time=0.5))


class TrackHazard(ABC):
    """Classe mère abstraite pour les pièges actifs posés sur le circuit."""

    def __init__(self, x: float, y: float, radius: float):
        """Place le piège aux coordonnées (x, y) avec son rayon de détection."""
        self.position = pygame.Vector2(x, y)
        self.radius = radius
        self.active = True  # passe à False quand le piège a servi et doit disparaître

    @abstractmethod
    def update(self, dt: float, cars: list) -> None:
        """Met à jour le piège et vérifie les collisions avec les voitures."""

    @abstractmethod
    def draw(self, screen: pygame.Surface) -> None:
        """Dessine le piège sur l'écran."""


class BananaHazard(TrackHazard):
    """Banane sur la piste qui ralentit la prochaine voiture qui passe dessus."""

    def __init__(self, x: float, y: float):
        """Crée une peau de banane au sol."""
        super().__init__(x, y, radius=16.0)

    def update(self, dt: float, cars: list) -> None:
        """Vérifie si une voiture touche la banane et lui applique un ralentissement."""
        if not self.active:
            return
        for car in cars:
            # distance_to calcule la distance en pixels entre la voiture et la banane
            if car.position.distance_to(self.position) <= self.radius + 15:
                car.add_effect(SlowEffect(seconds=1.5, speed_kept=0.4))
                self.active = False
                break

    def draw(self, screen: pygame.Surface) -> None:
        """Dessine un cercle jaune avec contour brun pour représenter la banane."""
        pos = (int(self.position.x), int(self.position.y))
        pygame.draw.circle(screen, (255, 225, 40), pos, 10)
        pygame.draw.circle(screen, (130, 95, 0), pos, 10, 2)


class BombHazard(TrackHazard):
    """Bombe à retardement qui immobilise les voitures proches à l'explosion."""

    def __init__(self, x: float, y: float, fuse_time: float = 2.0):
        """Crée une bombe avec son compte à rebours avant explosion."""
        super().__init__(x, y, radius=TILE_SIZE * 1.4)
        self.timer = fuse_time          # temps restant avant l'explosion (en secondes)
        self.exploded_timer = 0.0       # durée d'affichage du cercle d'explosion

    def update(self, dt: float, cars: list) -> None:
        """Décompte la mèche, immobilise les voitures dans la zone puis supprime la bombe."""
        if not self.active:
            return

        # Phase 2 : l'explosion a eu lieu, on affiche l'onde de choc pendant 0,25s
        if self.exploded_timer > 0:
            self.exploded_timer -= dt  # dt = temps écoulé depuis la dernière image (1/60 s)
            if self.exploded_timer <= 0:
                self.active = False
            return

        # Phase 1 : compte à rebours avant explosion
        self.timer -= dt
        if self.timer <= 0:
            for car in cars:
                if car.position.distance_to(self.position) <= self.radius:
                    car.add_effect(StunEffect(seconds=1.0))
            self.exploded_timer = 0.25

    def draw(self, screen: pygame.Surface) -> None:
        """Dessine soit l'explosion, soit la bombe avec sa mèche qui clignote."""
        pos = (int(self.position.x), int(self.position.y))
        if self.exploded_timer > 0:
            pygame.draw.circle(screen, (255, 110, 30), pos, int(self.radius), 4)
            pygame.draw.circle(screen, (255, 220, 80), pos, int(self.radius * 0.6))
            return

        pygame.draw.circle(screen, (30, 30, 35), pos, 13)
        # Fait alterner la couleur de l'étincelle entre rouge et jaune
        spark_color = (255, 60, 60) if int(self.timer * 8) % 2 == 0 else (255, 190, 0)
        pygame.draw.circle(screen, spark_color, (pos[0] + 6, pos[1] - 8), 5)


class ItemBox:
    """Bloc à objet spécial (?) posé sur le circuit avec temps de réapparition."""

    def __init__(self, x: float, y: float, respawn_delay: float = 4.0):
        """Place une boîte mystère active aux coordonnées (x, y)."""
        self.position = pygame.Vector2(x, y)
        self.size = 30
        self.respawn_delay = respawn_delay
        self.cooldown = 0.0  # temps d'attente restant avant réapparition (0 = disponible)

    @property  # permet d'écrire box.is_available comme un attribut sans parenthèses
    def is_available(self) -> bool:
        """Indique si la boîte est prête à être ramassée."""
        return self.cooldown <= 0

    def update(self, dt: float, cars: list) -> None:
        """Gère la réapparition du bloc et la récupération d'objet par une voiture."""
        if self.cooldown > 0:
            self.cooldown = max(0.0, self.cooldown - dt)
            return

        for car in cars:
            if car.position.distance_to(self.position) <= self.size:
                if car.held_item is None:  # ne remplace pas un objet déjà tenu
                    car.held_item = create_random_item()
                    self.cooldown = self.respawn_delay
                    break

    def draw(self, screen: pygame.Surface) -> None:
        """Dessine le bloc mystère actif ou son emplacement en recharge."""
        rect = pygame.Rect(0, 0, self.size, self.size)
        rect.center = (int(self.position.x), int(self.position.y))

        if not self.is_available:
            # Contour gris vide pendant le rechargement
            pygame.draw.rect(screen, (120, 120, 140), rect, 2, border_radius=6)
            return

        pygame.draw.rect(screen, (255, 195, 0), rect, border_radius=6)
        pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=6)
        font = pygame.font.SysFont("Arial", 20, bold=True)
        label = font.render("?", True, (30, 30, 50))
        screen.blit(label, label.get_rect(center=rect.center))


def create_random_item() -> Item:
    """Tire un objet aléatoire selon les pourcentages de rareté (50% / 25% / 15% / 10%)."""
    roll = random.randint(1, 100)
    if roll <= 25:
        return MushroomItem()      # 25% (Commun)
    elif roll <= 50:
        return BananaItem()        # 25% (Commun)
    elif roll <= 75:
        return BombItem()          # 25% (Rare)
    elif roll <= 90:
        return StarItem()          # 15% (Épique)
    else:
        return BlueShellItem()     # 10% (Légendaire)


def create_item_boxes(grid_coords: list[tuple[int, int]]) -> list[ItemBox]:
    """Crée une liste de blocs à objets centrés sur les cases (col, row) données."""
    return [
        ItemBox(col * TILE_SIZE + TILE_SIZE / 2, row * TILE_SIZE + TILE_SIZE / 2)
        for col, row in grid_coords
    ]