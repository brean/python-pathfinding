import random
import unittest

from examples.dynamic_replanning.route_cache import RouteCache
from pathfinding.core.grid import Grid
from pathfinding.finder.dijkstra import DijkstraFinder


def reference_cost(matrix, start, end):
    grid = Grid(matrix=matrix)
    if not grid.walkable(*start) or not grid.walkable(*end):
        return None
    nodes, _ = DijkstraFinder().find_path(
        grid.node(*start), grid.node(*end), grid)
    return sum(int(node.weight) for node in nodes[1:]) if nodes else None


class TestDynamicReplanning(unittest.TestCase):
    def test_equal_cost_alternative_requires_review(self):
        cache = RouteCache([[1, 1, 1], [1, 0, 1], [1, 1, 1]])
        start, end = (0, 1), (2, 1)
        first = cache.find_path(start, end)
        cache.set_weight(first.path[2], 0)
        review_key = (start, end), first.generation
        self.assertIsNone(cache.reviews[review_key])
        second = cache.find_path(start, end)
        self.assertEqual(first.cost, second.cost)
        self.assertNotEqual(first.path, second.path)
        self.assertEqual(second.generation, cache.reviews[review_key])
        self.assertIs(cache.find_path(start, end), second)

    def test_off_path_increase_and_shortcut(self):
        cache = RouteCache([[1, 1, 1], [1, 0, 1], [1, 1, 1]])
        start, end = (0, 1), (2, 1)
        first = cache.find_path(start, end)
        off_path = next(c for c in [(1, 0), (1, 2)] if c not in first.path)
        cache.set_weight(off_path, 2)
        self.assertIs(cache.find_path(start, end), first)
        cache.set_weight((1, 1), 1)
        self.assertEqual(cache.find_path(start, end).cost, 2)

    def test_unreachable_and_blocked_endpoints(self):
        cache = RouteCache([[1, 0, 1]])
        start, end = (0, 0), (2, 0)
        self.assertIsNone(cache.find_path(start, end).cost)
        cache.set_weight((1, 0), 1)
        self.assertEqual(cache.find_path(start, end).cost, 2)
        cache.set_weight(start, 0)
        self.assertIsNone(cache.find_path(start, end).cost)
        cache.set_weight(start, 1)
        self.assertEqual(cache.find_path(start, end).cost, 2)
        self.assertEqual(cache.find_path(start, start).cost, 0)

    def test_random_edits_against_fresh_dijkstra(self):
        for seed in range(8):
            rng = random.Random(seed)
            matrix = [[rng.randrange(5) for _ in range(8)] for _ in range(6)]
            cache = RouteCache(matrix)
            pairs = [((0, 0), (7, 5)), ((7, 0), (0, 5)), ((1, 2), (6, 3))]
            for _ in range(50):
                x, y = rng.randrange(8), rng.randrange(6)
                matrix[y][x] = value = rng.randrange(5)
                cache.set_weight((x, y), value)
                for start, end in pairs:
                    current = cache.find_path(start, end)
                    self.assertEqual(current.cost, reference_cost(matrix, start, end))
                    if current.path:
                        self.assertEqual(current.path[0], start)
                        self.assertEqual(current.path[-1], end)
                        self.assertTrue(all(matrix[y][x] for x, y in current.path))
