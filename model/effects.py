from abc import ABC, abstractmethod
from constants import FPS


class CarEffect(ABC):
    """Effet appliqué à une voiture pendant une durée donnée.

    À chaque image, la voiture appelle apply() sur chacun de ses effets,
    puis tick() pour faire avancer le temps. Un effet sans durée (None)
    reste actif jusqu'à ce que la voiture le retire.
    """
    harmful = False  # True si l'effet est négatif (bloqué par l'étoile d'invincibilité)

    def __init__(self, seconds: float | None):
        """Convertit la durée en secondes en nombre d'images (à 60 images/seconde)."""
        self.remaining = None if seconds is None else int(seconds * FPS)

    def on_start(self, car) -> None:
        """Action ponctuelle au moment où l'effet commence (rien par défaut)."""

    @abstractmethod
    def apply(self, car) -> None:
        """Modifie les capacités de la voiture pour l'image en cours."""

    def tick(self) -> None:
        """Décompte une image de la durée restante."""
        if self.remaining is not None:
            self.remaining -= 1

    def is_finished(self) -> bool:
        """Indique si l'effet est terminé et doit être retiré."""
        return self.remaining is not None and self.remaining <= 0


class BoostEffect(CarEffect):
    """Multiplie l'accélération de la voiture, ce qui augmente aussi sa vitesse max."""

    def __init__(self, seconds: float = 1.5, factor: float = 2.0):
        """Crée un boost avec sa durée et son multiplicateur d'accélération."""
        super().__init__(seconds)
        self.factor = factor

    def apply(self, car) -> None:
        """Augmente le facteur d'accélération de la voiture."""
        car.acceleration_factor *= self.factor


class SlowEffect(CarEffect):
    """Fait perdre de la vitesse d'un coup, puis réduit l'accélération (banane)."""

    harmful = True

    def __init__(self, seconds: float = 1.5, speed_kept: float = 0.4):
        """Crée un ralentissement en gardant seulement une fraction de la vitesse."""
        super().__init__(seconds)
        self.speed_kept = speed_kept

    def on_start(self, car) -> None:
        """Freine brusquement la voiture au moment de l'impact."""
        car.velocity *= self.speed_kept

    def apply(self, car) -> None:
        """Divise par deux l'accélération tant que l'effet dure."""
        car.acceleration_factor *= 0.5


class StunEffect(CarEffect):
    """Arrête la voiture et l'empêche d'avancer (bombe, carapace bleue)."""
    harmful = True

    def __init__(self, seconds: float = 1.0):
        """Crée une immobilisation temporaire."""
        super().__init__(seconds)

    def apply(self, car) -> None:
        """Met la vitesse et l'accélération de la voiture à zéro."""
        car.velocity *= 0
        car.acceleration_factor = 0


class InvincibilityEffect(CarEffect):
    """Rend la voiture insensible aux effets négatifs (étoile)."""

    def __init__(self, seconds: float = 10.0):
        """Crée une protection contre les effets néfastes."""
        super().__init__(seconds)

    def apply(self, car) -> None:
        """Active le drapeau d'invincibilité sur la voiture."""
        car.invincible = True