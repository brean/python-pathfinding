"""Run from the repository root: python -m examples.dynamic_replanning.demo"""
from .route_cache import RouteCache


def main():
    cache = RouteCache([[1, 1, 1], [1, 0, 1], [1, 1, 1]])
    start, end = (0, 1), (2, 1)
    first = cache.find_path(start, end)
    print("Initial path:", first.path, "cost:", first.cost)
    cache.set_weight((1, 1), 1)
    new = cache.find_path(start, end)
    print("After opening shortcut:", new.path, "cost:", new.cost)
    assert new.cost == 2 and first.cost == 4
    assert cache.reviews[((start, end), first.generation)] == new.generation
    assert cache.find_path(start, end) is new
    print("Repeated query reused:", cache.searches, "total searches")


if __name__ == "__main__":
    main()
