# Example implementations using python-pathfinding

## Image Simple

Create a map from an image and run a path finding algorithm on it. Requires: `pip install pillow`.

You can run it with an input and output file like this:
```
cd examples/image-simple/
python3 image_pathfinding.py -i map.png -o out.png
```

----

## Image Weighted

Create a map from and image and run a path finding algorithm on it. Requires: `pip install pillow`.

It maps specific colors to their weights. Make sure to update the value-mapping for your custom input-maps!

You can run it with an input and output file like this:

```
cd examples/image-weighted/
python3 image_pathfinding.py -i map.png -o foo.png
```

To add some randomization to the weights - you can use the `-r` flag: `python3 image_pathfinding.py -i map.png -o out.png -r 0.5`

Note: The terrain-map was generated with OpenSimplex-noise via [this Python script](https://github.com/O-X-L/opensimplex).

----

## Dynamic replanning

For a rectangular four-neighbor grid of positive integer entry costs
(zero means blocked), an application can keep a path across local edits
without running its finder again. The example owns the grid and routes every
edit through its controller. It records invalidated route generations and
replaces them only after calculating a new route. An increase away from the
current path cannot make a competing route cheaper; a decrease or newly
opened cell requires a conservative Manhattan-bound test.

No changes to A*, Grid, or public library API are required. This example does
not cover diagonal movement, changing dimensions, custom edges, fractional
weights, or direct modifications of Grid nodes. The included test compares
costs with fresh Dijkstra runs and checks an equal-cost replacement.

Run from the repository root:

```
python -m examples.dynamic_replanning.demo
python -m unittest discover -s test -p test_dynamic_replanning_example.py
```
