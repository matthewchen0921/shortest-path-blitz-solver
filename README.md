# shortest-path-blitz-solver

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/matthewchen0921/shortest-path-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/matthewchen0921/shortest-path-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

A fast exact shortest-path solver in Python 3.13 (standard library only):
`main.py` reads one case from `/input/<id>.in` — `N M Q`, then M directed
edges `u v w` with weights up to 10^12, then Q queries `s t` — and writes
one answer per query to `/output/<id>.out`, the least total path weight
from s to t as an exact integer, or -1 when t is unreachable.

Queries are grouped by whichever endpoint (sources or targets) has fewer
distinct values — reversing every edge when targets win — so Dijkstra
runs once per distinct start instead of once per query, and each search
stops as soon as every target asked from that start is settled. When the
largest edge weight is at most 1024 a Dial bucket queue with distance
jumps replaces the binary heap; otherwise `heapq` Dijkstra is used.
Distances stay exact integers throughout, so answers past 2^53 are
printed exactly. With many distinct sources on a large graph, one
distance list is reused and only reached nodes are reset between
searches instead of allocating a fresh list per source. Self-loops are
dropped while building the adjacency (non-negative weights mean they can
never shorten a path); parallel edges and zero-weight edges are kept,
and a query with s = t answers 0.

## Run it

```sh
python3 main.py
```

(with the case mounted at `/input/<id>.in`; answers land in
`/output/<id>.out`)

---

<sub>Entered on [make.fun](https://make.fun/?ref=yg6b1b3z&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
