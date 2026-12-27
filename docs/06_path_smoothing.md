# Tracing lines and smoothing paths

## Which cells does a shortcut cross?

Consider a shortcut from `S` at (0, 0) to `E` at (2, 1). The cell marked
`#` is blocked. Coordinates are in (x, y) order, so the blocked cell is
`matrix[1][1]`.

```text
S . .
. # E
```

`bresenham` draws a thin line. It can advance along both axes in one step.
`raytrace` advances across one grid boundary at a time. Both include the
start and end cells and take integer grid coordinates.

```pycon
>>> from pathfinding.core.grid import Grid
>>> from pathfinding.core.util import bresenham, raytrace, smoothen_path
>>> grid = Grid(matrix=[[1, 1, 1], [1, 0, 1]])
>>> start, end = (0, 0), (2, 1)
>>> bresenham(start, end)
[[0, 0], [1, 0], [2, 1]]
>>> raytrace(start, end)
[[0, 0], [1, 0], [1, 1], [2, 1]]

```

Neither function looks at the grid. Check the returned cells with
`grid.walkable`. Here only the ray trace visits the obstacle.

```pycon
>>> all(grid.walkable(x, y) for x, y in bresenham(start, end))
True
>>> all(grid.walkable(x, y) for x, y in raytrace(start, end))
False

```

## Removing intermediate waypoints

On an open grid, a shortcut can replace a right-angle turn. Convert the
nodes returned by the [finder](01_basic_usage.md) to coordinate pairs first.
Keep paths with fewer than two points as they are.

```pycon
>>> from pathfinding.finder.a_star import AStarFinder
>>> grid = Grid(matrix=[[1, 1], [1, 1]])
>>> nodes, runs = AStarFinder().find_path(grid.node(0, 0), grid.node(1, 1), grid)
>>> path = [[node.x, node.y] for node in nodes]
>>> len(path)
3
>>> smoothen_path(grid, path)
[[0, 0], [1, 1]]
>>> waypoints = smoothen_path(grid, path, use_raytrace=True)
>>> waypoints
[[0, 0], [1, 1]]

```

`smoothen_path` uses Bresenham by default. Pass `use_raytrace=True` to
use ray tracing instead. The result contains waypoints, so check each
segment, including the last one, before following the route.

```pycon
>>> all(grid.walkable(x, y)
...     for a, b in zip(waypoints, waypoints[1:])
...     for x, y in raytrace(a, b))
True

```

Smoothing can introduce diagonal movement even when the finder used only
horizontal and vertical steps. If you need to respect corner rules or
terrain costs, check those separately or keep the original path.
