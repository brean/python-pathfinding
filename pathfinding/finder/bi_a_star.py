import time
from heapq import heappop, heappush
from itertools import count
from math import inf

from .a_star import AStarFinder
from .finder import BY_END, BY_START, MAX_RUNS, TIME_LIMIT
from ..core.diagonal_movement import DiagonalMovement


class _Frontier:
    """Independent labels for one direction, even after the searches meet."""

    def __init__(self, root, direction):
        self.direction = direction
        self.queue = []
        self.order = count()
        # Nodes are mutable and unhashable. Grid and World return the same
        # node objects throughout a search, even across grid connections.
        self.cost = {}
        self.parent = {}
        self.push(root, None, 0, 0)

    def push(self, node, parent, g, h):
        self.cost[id(node)] = g
        self.parent[id(node)] = parent
        heappush(self.queue, (g + h, next(self.order), g, node))
        # Keep the first direction's labels visible to callers. The other
        # direction has its own cost and parent for the very same node.
        if not node.opened or node.opened == self.direction:
            node.opened = self.direction
            node.parent = parent
            node.g, node.h, node.f = g, h, g + h

    def trace(self, node):
        path = []
        while node is not None:
            path.append(node)
            node = self.parent[id(node)]
        return path


class BiAStarFinder(AStarFinder):
    """
    Run A* from start to end and end to start during path finding loop.
    """

    def __init__(self, heuristic=None, weight=1,
                 diagonal_movement=DiagonalMovement.never,
                 time_limit=TIME_LIMIT,
                 max_runs=MAX_RUNS):
        """
        find shortest path using Bi-A* algorithm
        :param heuristic: heuristic used to calculate distance of 2 points
            (defaults to manhattan)
        :param weight: weight for the edges
        :param diagonal_movement: if diagonal movement is allowed
            (see enum in diagonal_movement)
        :param time_limit: max. runtime in seconds
        :param max_runs: max. amount of tries until we abort the search
            (optional, only if we enter huge grids and have time constrains)
            <=0 means there are no constrains and the code might run on any
            large map.
        """
        super(BiAStarFinder, self).__init__(
            heuristic=heuristic,
            weight=weight,
            diagonal_movement=diagonal_movement,
            time_limit=time_limit,
            max_runs=max_runs)

        self.weighted = False

    def find_path(self, start, end, grid):
        """
        find a path from start to end node on grid using the A* algorithm
        :param start: start node
        :param end: end node
        :param grid: grid that stores all possible steps/tiles as 2D-list
        :return:
        """
        self.clean_grid(grid)

        self.start_time = time.time()  # execution time limitation
        self.runs = 0  # count number of iterations

        if start == end:
            return [start], self.runs

        forward = _Frontier(start, BY_START)
        backward = _Frontier(end, BY_END)
        active, other = forward, backward
        target, opposite = end, start
        best = inf
        meeting = None

        while active.queue and other.queue:
            # A connection is an upper bound, not a stopping condition.
            # With admissible heuristics, either minimum f bounds the
            # optimum from below. Stale entries can only delay this test.
            if meeting is not None and max(active.queue[0][0],
                                           other.queue[0][0]) >= best:
                break

            _, _, cost, node = heappop(active.queue)
            if cost > active.cost[id(node)]:
                continue
            self.runs += 1
            self.keep_running()
            node.closed = True

            for neighbor in self.find_neighbors(grid, node):
                new_cost = cost + grid.calc_cost(node, neighbor, self.weighted)
                key = id(neighbor)
                if new_cost >= active.cost.get(key, inf):
                    continue
                h = self.apply_heuristic(neighbor, target, graph=grid)
                active.push(neighbor, node, new_cost, h)
                candidate = new_cost + other.cost.get(key, inf)
                if candidate < best:
                    best = candidate
                    meeting = neighbor

            active, other = other, active
            target, opposite = opposite, target

        if meeting is None:
            return [], self.runs
        path = forward.trace(meeting)[::-1] + backward.trace(meeting)[1:]
        return path, self.runs
