from math import isclose, sqrt

from pathfinding.core.diagonal_movement import DiagonalMovement
from pathfinding.core.grid import Grid
from pathfinding.finder.bi_a_star import BiAStarFinder


def test_first_contact_is_not_always_shortest():
    grid = Grid(matrix=[
        [1, 1, 1, 1, 1],
        [1, 1, 1, 0, 1],
        [1, 1, 1, 1, 1],
        [1, 1, 1, 0, 0],
        [0, 1, 1, 1, 1],
    ])
    start, end = grid.node(4, 4), grid.node(3, 0)
    finder = BiAStarFinder()
    for source, target in [(start, end), (end, start)]:
        path, _ = finder.find_path(source, target, grid)
        # Both routes go through (2, 2). The right detour costs 9, not 7.
        assert len(path) == 8
        assert path[0] is source and path[-1] is target
        assert all(b in grid.neighbors(a) for a, b in zip(path, path[1:]))


def test_minimize_distance_not_number_of_nodes():
    grid = Grid(matrix=[
        [1, 1, 1, 0],
        [0, 0, 0, 1],
        [0, 1, 1, 1],
        [1, 1, 1, 1],
    ])
    finder = BiAStarFinder(diagonal_movement=DiagonalMovement.always)
    start, end = grid.node(0, 0), grid.node(3, 3)
    path, _ = finder.find_path(start, end, grid)
    # First contact gives three diagonals. Only one is necessary.
    assert path[0] is start and path[-1] is end
    cost = sum(grid.calc_cost(a, b) for a, b in zip(path, path[1:]))
    assert isclose(cost, 4 + sqrt(2))


def test_exhausted_frontier_without_connection():
    grid = Grid(matrix=[[1, 1, 0, 1, 1]])
    path, _ = BiAStarFinder().find_path(grid.node(0, 0), grid.node(4, 0), grid)
    assert path == []
