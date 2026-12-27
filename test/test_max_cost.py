from math import sqrt

import pytest

from pathfinding.core.diagonal_movement import DiagonalMovement
from pathfinding.core.graph import Graph
from pathfinding.core.grid import Grid
from pathfinding.finder.a_star import AStarFinder
from pathfinding.finder.dijkstra import DijkstraFinder


@pytest.mark.parametrize('finder_class', [AStarFinder, DijkstraFinder])
def test_max_cost_prunes_before_queueing(finder_class):
    grid = Grid(matrix=[[1, 2, 3, 1]])
    start, end = grid.node(0, 0), grid.node(3, 0)

    path, runs = finder_class(max_cost=4).find_path(start, end, grid)

    assert path == []
    assert runs == 2
    assert not grid.node(2, 0).opened

    path, _ = finder_class().find_path(start, end, grid)
    assert path[-1] == end
    assert end.g == 6


@pytest.mark.parametrize('finder_class', [AStarFinder, DijkstraFinder])
def test_max_cost_allows_cheaper_detour_at_limit(finder_class):
    grid = Grid(matrix=[[1, 9, 1], [1, 1, 1]])
    finder = finder_class(max_cost=4)

    path, _ = finder.find_path(grid.node(0, 0), grid.node(2, 0), grid)

    assert [tuple(node) for node in path] == [
        (0, 0), (0, 1), (1, 1), (2, 1), (2, 0)]
    assert not grid.node(1, 0).opened


@pytest.mark.parametrize('limit, reachable', [(1, False), (sqrt(2), True)])
def test_max_cost_counts_diagonal_distance(limit, reachable):
    grid = Grid(matrix=[[1, 1], [1, 1]])
    finder = AStarFinder(diagonal_movement=DiagonalMovement.always,
                         max_cost=limit)

    path, _ = finder.find_path(grid.node(0, 0), grid.node(1, 1), grid)

    assert bool(path) == reachable


def test_zero_budget_allows_zero_cost_edges():
    graph = Graph(edges=[[0, 1, 0], [1, 2, 1]])
    finder = DijkstraFinder(max_cost=0)

    path, _ = finder.find_path(graph.node(0), graph.node(1), graph)
    assert [node.node_id for node in path] == [0, 1]
    path, _ = finder.find_path(graph.node(0), graph.node(2), graph)
    assert path == []


@pytest.mark.parametrize('limit', [-1, float('nan')])
def test_invalid_max_cost(limit):
    with pytest.raises(ValueError, match='max_cost'):
        AStarFinder(max_cost=limit)
