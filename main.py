"""Shortest Path Blitz solver.

Reads one case from /input/<id>.in and writes answers to /output/<id>.out.
Input: "N M Q", then M directed edges "u v w" (0 <= w <= 10**12), then
Q queries "s t".  Output: Q lines, the exact least path weight from s to
t, or -1 when t is unreachable from s.

Strategy (least CPU among correct entries wins, so this is built for
speed as well as exactness):

* Queries are grouped by one endpoint, so Dijkstra runs once per distinct
  source instead of once per query; repeated pairs cost nothing extra.
* The grouping endpoint is whichever of sources / targets has fewer
  distinct values; when targets win, every edge is stored reversed and
  the search runs from each target over the reversed graph.
* Each search stops as soon as every distinct target asked from that
  source has been settled, instead of exploring the whole reach.
* When the largest edge weight is small (<= 1024) a Dial bucket queue
  replaces the binary heap: pending distances span a window of at most
  max_w + 1, so a circular array of lists holds them, and a small heap
  of the distances whose bucket is non-empty lets the current distance
  jump straight to the next one instead of scanning empty buckets.
  Otherwise heapq Dijkstra is used.  Both keep exact integer distances,
  so answers past 2**53 stay exact.
* Self-loops are dropped while building the adjacency (weights are
  non-negative, so a self-loop can never shorten a path); parallel
  edges and zero-weight edges are kept.
* With many distinct sources on a large graph, one distance list is
  reused and only the nodes a search actually reached are reset
  afterwards, instead of allocating a fresh list of N entries per
  source; with few sources the fresh list is cheaper and is used.
"""

import os
from heapq import heappop, heappush

INF = 1 << 62


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        nums = list(map(int, f.read().split()))
    n, m, q = nums[0], nums[1], nums[2]
    qstart = 3 + 3 * m

    srcs = nums[qstart::2]
    tgts = nums[qstart + 1::2]
    # Group by the endpoint with fewer distinct values; reversing every
    # edge turns "from each target" into the same shortest-path problem.
    # With only a handful of distinct sources there is nothing to gain
    # from counting distinct targets, so that set is skipped.
    distinct_srcs = len(set(srcs))
    reverse = distinct_srcs > 8 and len(set(tgts)) < distinct_srcs
    if reverse:
        starts, ends = tgts, srcs
    else:
        starts, ends = srcs, tgts

    adj = [[] for _ in range(n)]
    max_w = 0
    it = iter(nums[3:qstart])
    if reverse:
        for u, v, w in zip(it, it, it):
            if u != v:
                adj[v].append((u, w))
                if w > max_w:
                    max_w = w
    else:
        for u, v, w in zip(it, it, it):
            if u != v:
                adj[u].append((v, w))
                if w > max_w:
                    max_w = w
    del nums, srcs, tgts, it

    # Group queries by their start endpoint, each entry encoding
    # (end, query index) as one int: end < 25000, index < 50000.
    groups = {}
    get = groups.get
    for idx in range(q):
        a = starts[idx]
        lst = get(a)
        code = (ends[idx] << 16) | idx
        if lst is None:
            groups[a] = [code]
        else:
            lst.append(code)
    del starts, ends

    ans = [0] * q
    mark = bytearray(n)  # mark[t] = 1 while target t is still unsettled
    use_dial = max_w <= 1024
    if use_dial:
        width = max_w + 1
        buckets = [[] for _ in range(width)]
        used = []  # bucket indices touched, for clearing after early stop
    # Many sources on a large graph: reuse one distance list and reset
    # only the nodes each search reached (total reach is bounded, while
    # a fresh list per source costs sources * N).  Few sources: a fresh
    # list per source is cheaper than tracking reached nodes.
    if len(groups) * n > 500000:
        dist = [INF] * n
        touched = []
    else:
        dist = None
        touched = None

    for source, codes in groups.items():
        remaining = 0
        for code in codes:
            t = code >> 16
            if not mark[t]:
                mark[t] = 1
                remaining += 1
        if remaining == 1 and mark[source]:
            # Only s == t queries: every answer is 0, no search needed.
            for code in codes:
                ans[code & 65535] = 0
                mark[code >> 16] = 0
            continue

        if touched is None:
            dist = [INF] * n
        else:
            touched.append(source)
        dist[source] = 0
        if use_dial:
            # Dial bucket queue with distance jumps.  A bucket that goes
            # from empty to non-empty records its distance in `jumps`;
            # pending distances always lie within [cur, cur + max_w], so
            # one circular array of max_w + 1 buckets suffices and no
            # two pending distances ever share a bucket.
            del used[:]
            jumps = [0]
            first = buckets[0]
            first.append(source)
            used.append(0)
            while jumps:
                cur = heappop(jumps)
                bi = cur % width
                bucket = buckets[bi]
                while bucket:
                    u = bucket.pop()
                    if dist[u] != cur:
                        continue
                    if mark[u]:
                        mark[u] = 0
                        remaining -= 1
                        if not remaining:
                            break
                    for v, w in adj[u]:
                        nd = cur + w
                        if nd < dist[v]:
                            if touched is not None and dist[v] == INF:
                                touched.append(v)
                            dist[v] = nd
                            j = bi + w
                            if j >= width:
                                j -= width
                            b = buckets[j]
                            if not b:
                                heappush(jumps, nd)
                                used.append(j)
                            b.append(v)
                if not remaining:
                    break
            for j in used:
                del buckets[j][:]
        else:
            heap = [(0, source)]
            push = heappush
            pop = heappop
            while heap:
                d, u = pop(heap)
                if d != dist[u]:
                    continue
                if mark[u]:
                    mark[u] = 0
                    remaining -= 1
                    if not remaining:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        if touched is not None and dist[v] == INF:
                            touched.append(v)
                        dist[v] = nd
                        push(heap, (nd, v))

        for code in codes:
            t = code >> 16
            mark[t] = 0
            d = dist[t]
            ans[code & 65535] = d if d != INF else -1
        if touched is not None:
            for v in touched:
                dist[v] = INF
            del touched[:]

    stem = name[:-3] if name.endswith(".in") else name
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + stem + ".out", "w") as f:
        f.write("\n".join(map(str, ans)))
        f.write("\n")


if __name__ == "__main__":
    main()
