import os
from heapq import heapify, heappop
from itertools import chain


def heap_order(edges, cap):
    # Dense graphs finish after popping a tiny fraction of the edges, so
    # heapify + pop beats a full sort. If pops run past the cap (e.g. the
    # graph turns out disconnected), sort what is left and continue.
    heapify(edges)
    pops = 0
    while edges:
        if pops == cap:
            edges.sort()
            yield from edges
            return
        pops += 1
        yield heappop(edges)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    parts = data.split(None, 2)
    n = int(parts[0])
    m = int(parts[1])
    if n == 1:
        answer = 0
    elif m < n - 1:
        answer = -1
    else:
        ints = list(map(int, parts[2].split())) if len(parts) > 2 else []
        it = iter(ints)
        # Pack each edge into one int: weight in the high bits, then u,
        # then v (n <= 50000 < 65536, so u and v fit in 16 bits each).
        # Sorting plain ints beats sorting (w, u, v) tuples by ~25%.
        edges = [(w << 32) | (u << 16) | v for u, v, w in zip(it, it, it)]
        if m == n - 1:
            ordered = edges  # a tree or disconnected; order is irrelevant
        elif m >= 5 * n:
            ordered = heap_order(edges, min(10 * n, m // 3))
        elif (
            m > 4096
            and (max(edges[:2048]) >> 32) <= 8192
            and (maxw := max(edges) >> 32) <= 8192
        ):
            # Tiny weight range: counting sort beats comparison sort.
            buckets = [[] for _ in range(maxw + 1)]
            for e in edges:
                buckets[e >> 32].append(e)
            ordered = chain.from_iterable(buckets)
        else:
            edges.sort()
            ordered = edges

        # Union-find: parent[root] = -size, otherwise parent pointer.
        parent = [-1] * n
        total = 0
        taken = 0
        need = n - 1
        for e in ordered:
            u = (e >> 16) & 65535
            v = e & 65535
            if u == v:
                continue
            pu = parent[u]
            if pu < 0:
                ru = u
            else:
                ru = pu
                while parent[ru] >= 0:
                    p = parent[ru]
                    if parent[p] >= 0:
                        parent[ru] = parent[p]
                    ru = p
                parent[u] = ru
            pv = parent[v]
            if pv < 0:
                rv = v
            else:
                rv = pv
                while parent[rv] >= 0:
                    p = parent[rv]
                    if parent[p] >= 0:
                        parent[rv] = parent[p]
                    rv = p
                parent[v] = rv
            if ru != rv:
                if parent[ru] > parent[rv]:
                    ru, rv = rv, ru
                parent[ru] += parent[rv]
                parent[rv] = ru
                total += e >> 32
                taken += 1
                if taken == need:
                    break
        answer = total if taken == need else -1
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + name.rsplit(".", 1)[0] + ".out", "w") as f:
        f.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
