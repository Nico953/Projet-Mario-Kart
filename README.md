# Marioo Kart

Jeu de course de voitures en 2D pour deux joueurs sur un même clavier, inspiré de Mario Kart et de Trackmania.
Projet de Programmation Orientée Objet (Python / pygame-ce), Sorbonne Université, 2026.

## Équipe

| Membre | Partie principale |
|---|---|
| Nicolas Adam | Voitures : physique, dérapage, commandes, effets, collisions |
| Youssef Farrag | Circuits : terrains, points de passage, tours, vide, boosts, sons |
| Anis Brahimi | Interface et objets : menus, affichage, objets, personnalisation|

## Installation

Il faut Python 3.10 ou plus récent (testé avec Python 3.14).

```bash
git clone https://github.com/Nico953/Projet-Mario-Kart.git
cd Projet-Mario-Kart
pip install -r requirements.txt
```

Le projet utilise pygame-ce, une version maintenue de pygame qui s'importe aussi avec `import pygame`.
Si l'ancien `pygame` est déjà installé, désinstallez-le d'abord pour éviter les conflits :

```bash
pip uninstall pygame
pip install -r requirements.txt
```

## Lancer le jeu

Depuis le dossier du projet :

```bash
python main.py
```

Le jeu doit être lancé depuis ce dossier, sinon les images et les sons du dossier `assets/` ne sont pas trouvés.

## Commandes

### Menu

| Action | Touche |
|---|---|
| Choisir la voiture du joueur 1 | Q / D |
| Choisir la voiture du joueur 2 | ← / → |
| Choisir le circuit | Z / S ou ↑ / ↓ |
| Lancer la course | Entrée |
| Quitter | Échap |

### Course

| Action | Joueur 1 | Joueur 2 |
|---|---|---|
| Accélérer | Z | ↑ |
| Freiner / reculer | S | ↓ |
| Tourner à gauche | Q | ← |
| Tourner à droite | D | → |
| Utiliser l'objet | E | Shift droit |

Échap revient au menu. En fin de course, Entrée relance le même circuit.

## Règles du jeu

- La course commence après un compte à rebours de 3 secondes.
- Chaque joueur doit passer les points de passage dans l'ordre. Le prochain à atteindre est signalé par un cercle à sa couleur.
- Un tour est compté en franchissant la ligne d'arrivée après tous les points de passage. Le premier qui termine tous ses tours gagne.

### Terrains

| Terrain | Comportement |
|---|---|
| Route | Bonne accélération, dérape difficilement |
| Herbe | Plus lente, dérape plus facilement |
| Terre | Lente, dérape facilement |
| Glace | Accélère mal, dérape presque tout le temps |
| Vide | Renvoie la voiture à son dernier point de passage, à l'arrêt |
| Mur | Infranchissable, la voiture rebondit dessus |

### Blocs

- Départ : position de départ de chaque joueur.
- Points de passage et ligne d'arrivée : comptage des tours.
- Boost (rose) : augmente fortement l'accélération pendant un court moment.
- Bloc d'objet (`?`) : donne un objet au hasard.

### Objets

| Objet | Rareté | Effet |
|---|---|---|
| Champignon | Commun | Boost de vitesse |
| Banane | Commun | Posée derrière soi, ralentit la voiture qui roule dessus |
| Bombe | Rare | Posée sur la piste, explose et immobilise les voitures proches |
| Étoile | Épique | Rend insensible aux effets négatifs pendant 10 secondes |
| Carapace bleue | Légendaire | Fait exploser une bombe sur l'adversaire |

### Voitures

Chaque joueur choisit un modèle dans le menu : Équilibrée, Dragster (forte accélération), Agile (meilleure maniabilité) ou Aéro F1 (meilleur aérodynamisme, vitesse max plus élevée).

## Structure du code

Le code suit le patron MVC (modèle, vue, contrôleur).

```
main.py                     point d'entrée
constants.py                constantes globales (fenêtre, voitures, couleurs, modèles)
model/
    car.py                  voiture : physique, dérapage, collisions, effets
    effects.py              effets temporaires sur les voitures (classe abstraite CarEffect)
    circuit.py              grille du circuit
    tile.py                 case du circuit et son image
    circuit_maps.py         plans des circuits et construction
    terrain_tempo.py        propriétés des terrains (traction, dérapage)
    item.py                 objets, pièges et blocs d'objet
    game_model.py           état de la course : tours, points de passage, vainqueur
view/
    game_view.py            affichage du menu, de la course et du vainqueur
controller/
    game_controller.py      boucle de jeu, menus, sons
    input_handler.py        touches des deux joueurs
assets/                     images et sons (voir assets/LICENSE.txt)
```

## Utilisation de l'IA

Un outil d'intelligence artificielle générative a été utilisé ponctuellement comme support pédagogique :

- Compréhension des messages d'erreur Python et Pygame.
- Aide au débogage et à la résolution de problèmes.
- Explication du fonctionnement global du projet et de la logique du code (comme un tuteur).
- Aide à la rédaction et à la reformulation.


## Crédits

Images et sons : [Kenney](https://www.kenney.nl), sous licence CC0. Détails dans `assets/LICENSE.txt`.
