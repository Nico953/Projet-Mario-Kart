"""État du jeu : circuit, voitures et déroulement de la course."""
from constants import GameState, TILE_SIZE, CAR_MODELS, COLOR_P1, COLOR_P2, FPS
from model.car import Car
from model.circuit import Circuit
from model.circuit_maps import build_circuit, CIRCUITS
from model.effects import BoostEffect
from model.item import create_item_boxes


class GameModel:
    """Contient les données du jeu et les règles de la course."""

    def __init__(self):
        """Démarre dans le menu, sans circuit ni voiture."""
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.cars: list[Car] = []
        # Index des modèles de voitures sélectionnés dans le menu pour J1 et J2
        self.selected_models = [0, 1]
        # Index du circuit sélectionné dans le menu
        self.selected_circuit = 0
        # Liste des pièges actifs posés sur la piste (bananes, bombes)
        self.hazards = []
        self.laps_to_win = 3

    def load_circuit(self, number: int | None = None) -> None:
        """Charge le circuit numéro number (celui du menu par défaut).

        Récupère aussi l'ordre des checkpoints et le nombre de tours,
        puis place les voitures et les boîtes à objets.
        """
        if number is None:
            number = self.selected_circuit
        data = CIRCUITS[number]
        self.circuit = build_circuit(data["layout"])
        self.circuit.order = data["order"]
        self.laps_to_win = data["laps"]
        self.spawn_car()
        self.item_boxes = create_item_boxes(list(self.circuit.item_boxes))

    def spawn_car(self) -> None:
        """Place les deux voitures au départ et remet la course à zéro.

        Remet à zéro les tours, les checkpoints, le gagnant, les pièges
        et relance le compte à rebours.
        """
        col1, row1 = self.circuit.starts["1"]
        col2, row2 = self.circuit.starts["2"]
        # Création des deux voitures avec le modèle personnalisé choisi par chaque joueur
        spec1 = CAR_MODELS[self.selected_models[0]]
        spec2 = CAR_MODELS[self.selected_models[1]]
        self.cars = [Car(col1, row1, COLOR_P1, spec1), Car(col2, row2, COLOR_P2, spec2)]
        # Circuit 1 : la course part vers la droite
        if self.selected_circuit == 0:
            for car in self.cars:
                car.angle = 0
        self.laps = [0 for car in self.cars]
        self.next_cp = [0 for car in self.cars]
        self.winner = None
        self.last_checkpoint = [self.circuit.starts["1"], self.circuit.starts["2"]]
        self.on_boost = [False for car in self.cars]
        # Réinitialise les pièges posés au début de chaque course
        self.hazards = []
        # Compte à rebours : de 3 à 0 voitures bloquées, de 0 à -1 on affiche "GO !"
        self.countdown = 3.0
        # Sons à jouer pendant cette image (le contrôleur les joue puis vide la liste)
        self.sound_events = []

    def update(self) -> None:
        """Fait avancer la course d'une image (appelé 60 fois par seconde).

        Gère le compte à rebours, les objets, les checkpoints dans l'ordre,
        les tours, le gagnant, les boosts, puis déplace chaque voiture.
        Une voiture qui tombe dans le vide revient à son dernier checkpoint.
        """
        if self.state != GameState.RACING or self.circuit is None:
            return
        if self.countdown > -1:
            self.countdown -= 1 / FPS  # retire 1/60e de seconde à chaque image
        if self.countdown > 0:
            return  # bloque les voitures tant que le 3, 2, 1 n'est pas fini

        for box in self.item_boxes:
            box.update(1 / FPS, self.cars)

        # Mise à jour des pièges actifs et suppression de ceux qui ont explosé/été touchés
        for hazard in self.hazards:
            hazard.update(1 / FPS, self.cars)
        self.hazards = [h for h in self.hazards if h.active]

        for i, car in enumerate(self.cars):
            tile = self.circuit.get_tile_at_pixel(car.position.x, car.position.y)
            if tile is not None:
                car.terrain = tile.terrain
                pos = (tile.col, tile.row)
                order = self.circuit.order[i]
                # Vérifie si la voiture passe sur le prochain checkpoint attendu
                if self.next_cp[i] < len(order):
                    if pos in self.circuit.checkpoints[order[self.next_cp[i]]]:
                        self.next_cp[i] += 1
                        self.last_checkpoint[i] = pos
                # Valide un tour uniquement si tous les checkpoints ont été passés
                if pos in self.circuit.finish and self.next_cp[i] == len(order):
                    self.laps[i] += 1
                    self.next_cp[i] = 0
                    print("Voiture", i + 1, "tour", self.laps[i])
                if self.laps[i] >= self.laps_to_win and self.winner is None:
                    self.winner = i + 1
                    print("Gagnant : voiture", self.winner)
                    self.sound_events.append("win")
                if pos in self.circuit.boosts:
                    if not self.on_boost[i]:
                        car.add_effect(BoostEffect())
                        self.sound_events.append("boost")
                        self.on_boost[i] = True
                else:
                    self.on_boost[i] = False

            car.update_position(self.circuit.walls)

            # Vérifie après déplacement si la voiture est tombée dans le vide
            tile = self.circuit.get_tile_at_pixel(car.position.x, car.position.y)
            if tile is None or (tile.col, tile.row) in self.circuit.voids:
                col, row = self.last_checkpoint[i]
                car.position.x = col * TILE_SIZE + TILE_SIZE / 2
                car.position.y = row * TILE_SIZE + TILE_SIZE / 2
                car.velocity *= 0