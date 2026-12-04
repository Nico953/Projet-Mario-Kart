"""Grille du circuit et accès aux cases par position."""
from model.tile import Tile
from constants import TILE_SIZE


class Circuit:
    """Grille de cases qui forme un circuit."""

    def __init__(self, grid: list[list[Tile]]):
        """Garde la grille et calcule son nombre de lignes et de colonnes."""
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

    def get_tile(self, col: int, row: int) -> Tile | None:
        """Renvoie la case à (col, row), ou None hors de la grille."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> Tile | None:
        """Renvoie la case qui contient le point (px, py) en pixels."""
        col = int(px // TILE_SIZE)  # // = division entière pour convertir les pixels en numéro de case
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def pixel_width(self) -> int:
        """Renvoie la largeur du circuit en pixels."""
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        """Renvoie la hauteur du circuit en pixels."""
        return self.rows * TILE_SIZE