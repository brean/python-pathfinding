from math import sqrt

import pytest

from pathfinding.core import heuristic


@pytest.mark.parametrize('dx,dy,manhattan,euclidean,chebyshev,octile', [
    (0, 0, 0, 0, 0, 0),
    (5, 0, 5, 5, 5, 5),
    (0, 5, 5, 5, 5, 5),
    (1, 1, 2, sqrt(2), 1, sqrt(2)),
    # Three diagonal steps and one straight step for the octile distance.
    (3, 4, 7, 5, 4, 3 * sqrt(2) + 1),
    (4, 3, 7, 5, 4, 3 * sqrt(2) + 1),
], ids=['origin', 'horizontal', 'vertical', 'diagonal', 'tall', 'wide'])
def test_heuristics(dx, dy, manhattan, euclidean, chebyshev, octile):
    assert heuristic.null(dx, dy) == 0
    assert heuristic.manhattan(dx, dy) == manhattan
    assert heuristic.euclidean(dx, dy) == pytest.approx(euclidean)
    assert heuristic.chebyshev(dx, dy) == chebyshev
    assert heuristic.octile(dx, dy) == pytest.approx(octile)
