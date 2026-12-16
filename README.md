# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun competition](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/m1651/makefun-road-networks-shortest-paths/rank.svg)](https://make.fun/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/m1651/makefun-road-networks-shortest-paths/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

A fast Python entry for the make.fun bounty "32 Road Networks: Fastest
Python Shortest Paths". For each of up to 32 weighted directed maps it
finds the shortest distance from the nearest dispatch hub to every
reachable node, and reports how many nodes are reachable and the sum of
their distances. Least CPU time among entries passing every hidden
test wins, so the implementation is built for speed within the Python
standard library.

## How to run

The grader runs `python3 -P -s main.py` (Python 3.13, standard library
only). The program reads the single case file `/input/<id>.in` and
writes one answer line per map to `/output/<id>.out`, each line holding
two integers: the reachable-node count and the distance sum.

For a local sample run, when `/input` holds no file the program reads
standard input and prints instead:

```sh
printf '1\n5 6 2\n0 3\n0 1 4\n1 2 2\n3 2 1\n2 4 5\n0 4 10\n3 1 10\n' | python3 main.py
# 5 11
```

Input format: line 1 is `T` (1–32 maps). Each map starts with
`N M S` (1–5000 nodes, 0–25000 one-way roads, 1–10 hubs), then a line
of `S` hub indices, then `M` lines `u v w` with `0 <= w <= 1000000`.
Roads may be parallel, zero-length, or self-loops.

## Approach

- **One-pass parsing.** The whole file is split and converted with
  `map(int, ...)` in C, then each map's road columns are sliced out of
  the flat integer list (also in C) and zipped together.
- **Packed integers everywhere.** Adjacency entries pack target node
  and weight into one int (`v << 20 | w`, since weights fit in 20
  bits); heap entries pack distance and node into one int
  (`dist << 13 | node`, since node ids fit in 13 bits). Heap
  comparisons and adjacency scans therefore touch plain ints, never
  tuples.
- **One multi-source Dijkstra per map**, seeded with all hubs at
  distance 0 at once, skipping outdated heap entries. Reachable count
  and distance sum are accumulated as nodes settle, so there is no
  final scan. Self-loops are dropped while building adjacency, and
  maps with no roads or with every node a hub answer immediately.
- **Dense-map path.** When roads far outnumber node pairs
  (`2M > 3N²`), most roads are parallel duplicates, so only the
  cheapest road per ordered pair is kept in a flat matrix and the
  heap-free O(N²) form of Dijkstra settles nodes by scanning. Local
  timing showed this faster for small dense maps and slower
  elsewhere, hence the threshold.

Correctness was checked against a naive Bellman–Ford reference on
hundreds of random maps (including zero weights, parallel roads,
self-loops, unreachable parts, and weights up to 10⁶) and against the
kit's three public examples. Generated stress cases shaped like the
hidden tests (largest map 5000 nodes / 25000 roads, dense 300-node
maps, chains, grids, zero-length roads, 32 maps) each ran in roughly
50–140 ms locally including interpreter startup, well inside the
0.75 s per-test cap.
