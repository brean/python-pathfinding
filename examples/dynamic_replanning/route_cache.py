"""Reuse exact A* paths after local edits in a four-neighbor integer grid.

The application owns the matrix and all edits must go through set_weight().
The grid has no diagonals, wraparound or custom neighbors. Zero blocks a cell.
A new optimum is needed after invalidation; the old generation remains in
the review ledger until a new result has been obtained.
"""
from dataclasses import dataclass
from typing import Optional

from pathfinding.core.grid import Grid
from pathfinding.finder.a_star import AStarFinder


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


@dataclass(frozen=True)
class Route:
    path: tuple
    cost: Optional[int]
    generation: int
    versions: tuple


class RouteCache:
    """An application-level controller, without changes to Grid or Finder."""

    def __init__(self, weights):
        self._weights = [list(row) for row in weights]
        if not self._weights or not self._weights[0]:
            raise ValueError("grid cannot be empty")
        self._width = len(self._weights[0])
        self._height = len(self._weights)
        if any(len(row) != self._width for row in self._weights):
            raise ValueError("grid must be rectangular")
        # Keep sums and the upstream floating-point heuristic exact.
        self._max_weight = (2**51 - 1) // (self._width * self._height)
        for row in self._weights:
            for weight in row:
                self._check_weight(weight)
        self._versions = {}
        self._routes = {}
        self._review = {}
        self._grid = None
        self.searches = 0

    def _check_weight(self, weight):
        if type(weight) is not int or not 0 <= weight <= self._max_weight:
            raise ValueError("weight must be a bounded nonnegative integer")

    def _check_cell(self, cell):
        x, y = cell
        if not (0 <= x < self._width and 0 <= y < self._height):
            raise ValueError("cell outside grid")

    @property
    def reviews(self):
        """Map ((start, end), old generation) to new generation or None."""
        return dict(self._review)

    def set_weight(self, cell, weight):
        self._check_cell(cell)
        self._check_weight(weight)
        x, y = cell
        old = self._weights[y][x]
        if old == weight:
            return
        self._weights[y][x] = weight
        self._versions[cell] = self._versions.get(cell, 0) + 1
        self._grid = None
        improving = weight > 0 and (old == 0 or weight < old)
        for (start, end), route in self._routes.items():
            # Off-route increases cannot improve a competing path. The
            # Manhattan lower bound detects potentially cheaper shortcuts.
            affected = (cell in route.path or cell in (start, end)
                        or (improving and
                            (route.cost is None or
                             manhattan(start, cell) + manhattan(cell, end)
                             < route.cost)))
            if affected:
                self._review.setdefault(((start, end), route.generation), None)

    def find_path(self, start, end):
        self._check_cell(start)
        self._check_cell(end)
        key = start, end
        previous = self._routes.get(key)
        if previous is not None:
            review_key = key, previous.generation
            if review_key not in self._review:
                return previous
        if self._grid is None:
            self._grid = Grid(matrix=self._weights)
        if not self._grid.walkable(*start) or not self._grid.walkable(*end):
            path = ()
        else:
            nodes, _ = AStarFinder().find_path(
                self._grid.node(*start), self._grid.node(*end), self._grid)
            self.searches += 1
            path = tuple((node.x, node.y) for node in nodes)
        cost = sum(self._weights[y][x] for x, y in path[1:]) if path else None
        generation = 0 if previous is None else previous.generation + 1
        versions = tuple((cell, self._versions.get(cell, 0)) for cell in path)
        route = Route(path, cost, generation, versions)
        self._routes[key] = route
        if previous is not None:
            self._review[review_key] = generation
        return route
