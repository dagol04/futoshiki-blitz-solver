"""Futoshiki solver: bitmask domains, queue propagation, MRV search.

Each cell keeps a bitmask of candidate values (bit v set means value v is
still possible).  A work queue holds cells whose domain just shrank; when a
cell is processed we push its consequences out:

* a singleton cell removes its value from every row/column peer;
* for an inequality a < b, b keeps only values above min(a) and a keeps
  only values below max(b) -- so bounds travel through empty cells along
  inequality chains, which is what makes sparse 8x8 puzzles tractable.

Search branches on the undecided cell with the fewest candidates (MRV),
breaking ties toward the cell involved in the most inequalities.
"""

import os
import sys


def propagate(dom, queue, peers, smaller, larger):
    """Drain the queue, shrinking domains in place.  False on contradiction.

    smaller[i] = cells that must be < i;  larger[i] = cells that must be > i.
    """
    # A cell already waiting in the queue will be read with its newest
    # domain when its turn comes, so never enqueue it twice.
    queued = bytearray(len(dom))
    for i in queue:
        queued[i] = 1
    head = 0
    while head < len(queue):
        i = queue[head]
        head += 1
        queued[i] = 0
        di = dom[i]
        if di == 0:
            return False
        if di & (di - 1) == 0:
            # Singleton: its value leaves the whole row and column.
            keep = ~di
            for p in peers[i]:
                dp = dom[p]
                if dp & di:
                    nd = dp & keep
                    if nd == 0:
                        return False
                    dom[p] = nd
                    if not queued[p]:
                        queued[p] = 1
                        queue.append(p)
        # i < b  =>  b > min(i): drop every value <= min(i) from b.
        lo = (di & -di).bit_length() - 1
        drop = (1 << (lo + 1)) - 1
        for b in larger[i]:
            db = dom[b]
            nd = db & ~drop
            if nd != db:
                if nd == 0:
                    return False
                dom[b] = nd
                if not queued[b]:
                    queued[b] = 1
                    queue.append(b)
        # a < i  =>  a < max(i): drop every value >= max(i) from a.
        hi = di.bit_length() - 1
        keep = (1 << hi) - 1
        for a in smaller[i]:
            da = dom[a]
            nd = da & keep
            if nd != da:
                if nd == 0:
                    return False
                dom[a] = nd
                if not queued[a]:
                    queued[a] = 1
                    queue.append(a)
    return True


def search(dom, peers, smaller, larger, degree):
    """Return a solved domain list, or None.  dom is already propagated."""
    # Pick the undecided cell with fewest candidates; tie-break by degree.
    best = -1
    best_key = 1 << 30
    for i, d in enumerate(dom):
        c = d.bit_count()
        if c > 1:
            key = c * 64 - degree[i]
            if key < best_key:
                best_key = key
                best = i
                if c == 2 and degree[i] >= 4:
                    break
    if best < 0:
        return dom
    d = dom[best]
    while d:
        bit = d & -d
        d ^= bit
        child = dom[:]
        child[best] = bit
        if propagate(child, [best], peers, smaller, larger):
            solved = search(child, peers, smaller, larger, degree)
            if solved is not None:
                return solved
    return None


_PEERS = {}


def peers_for(n):
    """Row/column peer lists for size n, built once per run."""
    peers = _PEERS.get(n)
    if peers is None:
        peers = []
        for r in range(n):
            for c in range(n):
                ps = [r * n + cc for cc in range(n) if cc != c]
                ps += [rr * n + c for rr in range(n) if rr != r]
                peers.append(ps)
        _PEERS[n] = peers
    return peers


def solve_one(n, givens, ineqs):
    m = n * n
    full = (1 << (n + 1)) - 2  # bits 1..n
    dom = [full] * m
    peers = peers_for(n)
    smaller = [[] for _ in range(m)]
    larger = [[] for _ in range(m)]
    for a, b in ineqs:
        larger[a].append(b)
        smaller[b].append(a)
    degree = [len(smaller[i]) + len(larger[i]) for i in range(m)]

    queue = []
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << v
            queue.append(i)
    # Seed the queue with every inequality endpoint so bounds start moving
    # even where no given touches the chain.
    seen = [False] * m
    for i in queue:
        seen[i] = True
    for a, b in ineqs:
        if not seen[a]:
            seen[a] = True
            queue.append(a)
        if not seen[b]:
            seen[b] = True
            queue.append(b)

    if not propagate(dom, queue, peers, smaller, larger):
        return None
    solved = search(dom, peers, smaller, larger, degree)
    if solved is None:
        return None
    return [d.bit_length() - 1 for d in solved]


def solve_text(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    pos = 1
    out_lines = []
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        m = n * n
        givens = nums[pos:pos + m]
        pos += m
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        grid = solve_one(n, givens, ineqs)
        for r in range(n):
            out_lines.append(" ".join(map(str, grid[r * n:(r + 1) * n])))
    return ("\n".join(out_lines) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    try:
        for entry in os.listdir(in_dir):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        name = None
    if name is not None:
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        result = solve_text(data)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
            fh.write(result)
    else:
        # Run by hand: stdin -> stdout (the public sample check).
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.buffer.write(solve_text(data))


if __name__ == "__main__":
    main()
