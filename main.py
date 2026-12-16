"""Fastest multi-source shortest paths over up to 32 directed road maps.

Reads the single case file in /input (``<id>.in``) and writes one
``reachable_count distance_sum`` line per map to ``/output/<id>.out``.
When /input holds no file (local sample runs), reads stdin and prints.

Method: parse every integer in one C-level pass, build packed adjacency
lists (target node and weight in a single int), then run one Dijkstra
search seeded with all hubs at once.  Heap entries are also packed into
a single int (distance shifted above the node id), so heap comparisons
and adjacency scans touch plain ints instead of tuples.  Very dense
maps (far more roads than node pairs, so most roads are parallel
duplicates) instead keep only the cheapest road per ordered pair in a
flat matrix and run the heap-free O(N^2) form of Dijkstra, which local
timing showed faster there and slower elsewhere.
"""

import os
import sys
from heapq import heappop, heappush

# Weights are at most 1_000_000 < 2**20, node ids are below 5000 < 2**13.
_WMASK = (1 << 20) - 1
_NMASK = (1 << 13) - 1
# Longest possible shortest path: 4999 roads of 1_000_000, under 2**33.
_INF = 1 << 35


def solve(data):
    """Return the answer text for one whole input file (bytes)."""
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out_lines = []
    append_line = out_lines.append
    push = heappush
    pop = heappop
    wmask = _WMASK
    nmask = _NMASK
    inf = _INF

    for _ in range(nums[0]):
        n = nums[pos]
        m = nums[pos + 1]
        s = nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s
        edge_end = pos + 3 * m

        if m == 0 or s == n:
            # No roads, or every node is a hub: only hubs are reachable,
            # each at distance 0.
            append_line(f"{s} 0")
            pos = edge_end
            continue

        if 2 * m > 3 * n * n:
            # Dense map: collapse parallel roads to the cheapest per
            # ordered pair, then settle nodes by scanning (no heap).
            mat = [inf] * (n * n)
            for u, v, w in zip(nums[pos:edge_end:3],
                               nums[pos + 1:edge_end:3],
                               nums[pos + 2:edge_end:3]):
                i = u * n + v
                if w < mat[i]:
                    mat[i] = w
            pos = edge_end
            dist = [inf] * n
            for h in hubs:
                dist[h] = 0
            used = bytearray(n)
            reachable = 0
            total = 0
            for _ in range(n):
                u = -1
                best = inf
                for i in range(n):
                    if not used[i] and dist[i] < best:
                        best = dist[i]
                        u = i
                if u < 0:
                    break
                used[u] = 1
                reachable += 1
                total += best
                base = u * n
                for v, w in enumerate(mat[base:base + n]):
                    nd = best + w
                    if nd < dist[v]:
                        dist[v] = nd
            append_line(f"{reachable} {total}")
            continue

        adj = [[] for _ in range(n)]
        # Slice the three interleaved columns out in C, then zip them.
        us = nums[pos:edge_end:3]
        vs = nums[pos + 1:edge_end:3]
        ws = nums[pos + 2:edge_end:3]
        pos = edge_end
        for u, v, w in zip(us, vs, ws):
            if u != v:
                adj[u].append((v << 20) | w)

        dist = [inf] * n
        heap = []
        for h in hubs:
            dist[h] = 0
            heap.append(h)  # packed entry: distance 0 above node h
        # All seeds have distance 0, so the list is already a valid heap
        # only after heapify when s > 1; pushes below keep it valid, but
        # the initial order must be a heap too.
        if s > 1:
            heap.sort()

        reachable = 0
        total = 0
        while heap:
            entry = pop(heap)
            d = entry >> 13
            u = entry & nmask
            if d != dist[u]:
                continue  # outdated entry, a shorter one settled u
            reachable += 1
            total += d
            for code in adj[u]:
                v = code >> 20
                nd = d + (code & wmask)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        append_line(f"{reachable} {total}")

    return "\n".join(out_lines) + "\n"


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        stem = name[:-3] if name.endswith(".in") else name
        with open("/output/" + stem + ".out", "w", encoding="utf-8") as fh:
            fh.write(solve(data))
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
