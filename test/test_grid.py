import numpy as np
import pytest

from pathfinding.core.diagonal_movement import DiagonalMovement
from pathfinding.core.grid import Grid
from pathfinding.finder.a_star import AStarFinder

BORDERLESS_GRID = """
xxx
xxx
"""

BORDER_GRID = """
+---+
|   |
|   |
+---+
"""

WALKED_GRID = """
+---+
|s# |
|xe |
+---+
"""

SIMPLE_MATRIX = [
    [1, 1, 1],
    [1, 0, 1],
    [1, 1, 1]
]

SIMPLE_WALKED = """
+---+
|sx |
| #x|
|  e|
+---+
"""


def test_str():
    """
    test printing the grid
    """
    grid = Grid(height=2, width=3)
    assert grid.grid_str(border=False, empty_chr='x') == BORDERLESS_GRID[1:-1]
    assert grid.grid_str(border=True) == BORDER_GRID[1:-1]
    grid.nodes[0][1].walkable = False
    start = grid.nodes[0][0]
    end = grid.nodes[1][1]
    path = [(0, 1)]
    assert grid.grid_str(path, start, end) == WALKED_GRID[1:-1]


def test_empty():
    """
    special test for empty values
    """
    matrix = ()
    grid = Grid(matrix=matrix)
    assert grid.grid_str() == '++\n||\n++'

    matrix = np.array(matrix)
    grid = Grid(matrix=matrix)
    assert grid.grid_str() == '++\n||\n++'


def test_numpy():
    """
    test grid from numpy array
    """
    matrix = np.array(SIMPLE_MATRIX)
    grid = Grid(matrix=matrix)

    start = grid.node(0, 0)
    end = grid.node(2, 2)

    finder = AStarFinder(diagonal_movement=DiagonalMovement.always)
    path, runs = finder.find_path(start, end, grid)

    assert grid.grid_str(path, start, end) == SIMPLE_WALKED[1:-1]


@pytest.mark.parametrize('x,y', [(0, 0), (2, 0), (2, 2), (0, 2)])
@pytest.mark.parametrize('horizontal_open', [True, False])
@pytest.mark.parametrize('vertical_open', [True, False])
def test_diagonal_obstacles(x, y, horizontal_open, vertical_open):
    grid = Grid(3, 3)
    start = grid.node(1, 1)
    corner = grid.node(x, y)
    grid.node(x, 1).walkable = horizontal_open
    grid.node(1, y).walkable = vertical_open
    blocked = (horizontal_open, vertical_open).count(False)

    def can_step(mode):
        return corner in grid.neighbors(start, mode)

    assert not can_step(DiagonalMovement.never)
    assert can_step(DiagonalMovement.only_when_no_obstacle) == (blocked == 0)
    assert can_step(DiagonalMovement.if_at_most_one_obstacle) == (blocked <= 1)
    assert can_step(DiagonalMovement.always)

    # Even unrestricted diagonal movement needs a walkable destination.
    corner.walkable = False
    assert not can_step(DiagonalMovement.always)


def test_include_non_walkables():
    matrix = np.array([
        [0, 0, 1],
        [1, 1, 1],
        [1, 1, 1]
    ])
    grid = Grid(matrix=matrix)
    start = grid.node(0, 0)
    neighbors = grid.neighbors(start, include_non_walkables=True)
    assert len(neighbors) == 2  # 1 walkable + 1 non-walkable


if __name__ == '__main__':
    test_str()
