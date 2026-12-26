"""The algorithms of the final topics, written the way the class writes them.

Every function returns the finished tables AND the list of steps, so the figures
in the notes are drawn from a real run and not typed by hand.
check_answers.py compares all of them with a second, brute-force method.
"""
import math
from functools import reduce

INF = math.inf


# ---------------------------------------------------------------- dynamic programming
def coin_row(coins):
    """F[k] = max(F[k-1], F[k-2] + C_k).  B[k] = 1 if coin k is taken in that maximum."""
    n = len(coins)
    c = [None] + list(coins)
    F = [0] * (n + 1)
    B = [None] * (n + 1)
    steps = []
    for k in range(1, n + 1):
        leave = F[k - 1]
        take = c[k] + (F[k - 2] if k >= 2 else 0)
        B[k] = 1 if take > leave else 0
        F[k] = max(take, leave)
        steps.append(dict(k=k, coin=c[k], take=take, leave=leave, before=F[k - 2] if k >= 2 else 0))
    chosen, k, trace = [], n, []
    while k >= 1:
        if B[k]:
            chosen.append(k)
            trace.append((k, "take", F[k], c[k]))
            k -= 2
        else:
            trace.append((k, "leave", F[k], c[k]))
            k -= 1
    return dict(F=F, B=B, steps=steps, chosen=sorted(chosen), trace=trace, best=F[n])


def matrix_chain(p):
    """A_i has size p[i-1] x p[i].  M[i,j] = min over k of M[i,k] + M[k+1,j] + p[i-1] p[k] p[j]."""
    n = len(p) - 1
    M = {(i, i): 0 for i in range(1, n + 1)}
    S = {}
    cand = {}
    for length in range(2, n + 1):
        for i in range(1, n - length + 2):
            j = i + length - 1
            best = INF
            cand[i, j] = []
            for k in range(i, j):
                join = p[i - 1] * p[k] * p[j]
                q = M[i, k] + M[k + 1, j] + join
                cand[i, j].append(dict(k=k, left=M[i, k], right=M[k + 1, j], join=join, total=q))
                if q < best:
                    best, S[i, j] = q, k
            M[i, j] = best
    ties = {ij: [c["k"] for c in cs if c["total"] == M[ij]] for ij, cs in cand.items()}
    return dict(n=n, p=list(p), M=M, S=S, cand=cand, ties=ties, best=M[1, n], paren=paren(S, 1, n))


def paren(S, i, j, tex=False):
    if i == j:
        return f"A_{{{i}}}" if tex else f"A{i}"
    k = S[i, j]
    return "(" + paren(S, i, k, tex) + ("\\," if tex else " ") + paren(S, k + 1, j, tex) + ")"


def lcs(X, Y):
    """Rows = X, columns = Y.  Class rule for a tie: the cell above wins."""
    n, m = len(X), len(Y)
    c = [[0] * (m + 1) for _ in range(n + 1)]
    a = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if X[i - 1] == Y[j - 1]:
                c[i][j], a[i][j] = c[i - 1][j - 1] + 1, "d"
            elif c[i - 1][j] >= c[i][j - 1]:
                c[i][j], a[i][j] = c[i - 1][j], "u"
            else:
                c[i][j], a[i][j] = c[i][j - 1], "l"
    i, j, path, picks = n, m, [], []
    while i > 0 and j > 0:
        path.append((i, j))
        if a[i][j] == "d":
            picks.append((i, j))
            i, j = i - 1, j - 1
        elif a[i][j] == "u":
            i -= 1
        else:
            j -= 1
    path.append((i, j))
    picks.reverse()
    return dict(c=c, a=a, path=path, picks=picks, seq="".join(X[i - 1] for i, _ in picks), best=c[n][m])


def knapsack(sizes, values, C, step=None):
    """Rows = capacities, columns = items (the class's table)."""
    n = len(sizes)
    step = step or reduce(math.gcd, list(sizes) + [C])
    caps = list(range(0, C + 1, step))
    KS = {(c, 0): 0 for c in caps}
    why = {}
    for j in range(1, n + 1):
        s, v = sizes[j - 1], values[j - 1]
        for c in caps:
            skip = KS[c, j - 1]
            if s > c:
                KS[c, j], why[c, j] = skip, ("big", skip, None)
            else:
                take = KS[c - s, j - 1] + v
                KS[c, j] = max(skip, take)
                why[c, j] = ("take" if take > skip else "skip", skip, take)
    c, j, path, items = C, n, [(C, n)], []
    while j > 0:
        if KS[c, j] == KS[c, j - 1]:
            j -= 1
        else:
            items.append(j)
            c, j = c - sizes[j - 1], j - 1
        path.append((c, j))
    return dict(KS=KS, why=why, caps=caps, step=step, path=path, items=sorted(items), best=KS[C, n])


def rod(P, L):
    """RC(j) = max over i of P_i + RC(j-i).  S(j) = the first i that gives the maximum."""
    RC, S, opts = [0], [None], [None]
    for j in range(1, L + 1):
        q, s, row = -INF, None, []
        for i in range(1, j + 1):
            t = P[i - 1] + RC[j - i]
            row.append(dict(i=i, price=P[i - 1], rest=RC[j - i], total=t))
            if q < t:
                q, s = t, i
        RC.append(q)
        S.append(s)
        opts.append(row)
    pieces, j = [], L
    while j > 0:
        pieces.append(S[j])
        j -= S[j]
    return dict(RC=RC, S=S, opts=opts, pieces=pieces, best=RC[L])


# ---------------------------------------------------------------- greedy
def activities(acts):
    """acts = {name: (start, finish)}.  Returns the sorted order and all schedules."""
    order = sorted(acts, key=lambda a: acts[a][1])          # stable: ties keep the given order
    rest, schedules, steps = list(order), [], []
    while rest:
        last, chosen, log = -INF, [], []
        for a in rest:
            s, f = acts[a]
            ok = s >= last
            log.append(dict(act=a, s=s, f=f, last=last, ok=ok))
            if ok:
                chosen.append(a)
                last = f
        schedules.append(chosen)
        steps.append(log)
        rest = [a for a in rest if a not in chosen]
    gaps = [sum(acts[b][0] - acts[a][1] for a, b in zip(sch, sch[1:])) for sch in schedules]
    return dict(order=order, schedules=schedules, steps=steps, gaps=gaps, idle=sum(gaps))


def fractional(sizes, values, C):
    order = sorted(range(1, len(sizes) + 1), key=lambda i: -values[i - 1] / sizes[i - 1])
    room, total, take = C, 0.0, []
    for i in order:
        if room == 0:
            break
        w = min(room, sizes[i - 1])
        gain = values[i - 1] * w / sizes[i - 1]
        take.append(dict(item=i, used=w, size=sizes[i - 1], value=values[i - 1], gain=gain, room=room))
        room -= w
        total += gain
    return dict(order=order, take=take, best=total)


# ---------------------------------------------------------------- graphs
def adjacency(vertices, edges, directed):
    adj = {v: [] for v in vertices}
    for e in edges:
        u, v = e[0], e[1]
        adj[u].append(v)
        if not directed:
            adj[v].append(u)
    rank = {v: i for i, v in enumerate(vertices)}
    return {v: sorted(ns, key=rank.get) for v, ns in adj.items()}


def bfs(adj, root):
    """One step per vertex taken out of the queue."""
    color = {v: "W" for v in adj}
    d = {v: INF for v in adj}
    pi = {v: None for v in adj}
    color[root], d[root] = "G", 0
    Q = [root]
    steps = [dict(out=None, new=[], seen=[], Q=list(Q), color=dict(color), d=dict(d), pi=dict(pi))]
    while Q:
        u = Q.pop(0)
        new, seen = [], []
        for v in adj[u]:
            if color[v] == "W":
                color[v], d[v], pi[v] = "G", d[u] + 1, u
                Q.append(v)
                new.append(v)
            else:
                seen.append(v)
        color[u] = "B"
        steps.append(dict(out=u, new=new, seen=seen, Q=list(Q), color=dict(color), d=dict(d), pi=dict(pi)))
    return dict(steps=steps, d=d, pi=pi, color=color)


def dfs(adj, order, t0=0):
    """One step per time stamp: a vertex is found (gray) or finished (black)."""
    color = {v: "W" for v in adj}
    pi = {v: None for v in adj}
    start, end = {}, {}
    stack, steps = [], []
    clock = [t0]

    def snap(kind, v):
        steps.append(dict(t=clock[0], kind=kind, v=v, color=dict(color), pi=dict(pi), start=dict(start),
                          end=dict(end), stack=list(stack)))

    def visit(v):
        color[v] = "G"
        start[v] = clock[0]
        stack.append(v)
        snap("start", v)
        clock[0] += 1
        for u in adj[v]:
            if color[u] == "W":
                pi[u] = v
                visit(u)
        color[v] = "B"
        end[v] = clock[0]
        stack.pop()
        snap("end", v)
        clock[0] += 1

    roots = []
    for v in order:
        if color[v] == "W":
            roots.append(v)
            visit(v)
    return dict(steps=steps, start=start, end=end, pi=pi, roots=roots)


def kruskal(vertices, edges):
    """edges = [(u, v, w)].  Ties keep the order of the list, like the sorted list on the board."""
    comp = {v: i for i, v in enumerate(vertices)}
    tree, steps, total = [], [], 0
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        ok = comp[u] != comp[v]
        done = len(tree) == len(vertices) - 1
        cycle = None if ok else tree_path(tree, u, v)
        if ok:
            old, new = comp[v], comp[u]
            comp = {x: (new if c == old else c) for x, c in comp.items()}
            tree.append((u, v, w))
            total += w
        steps.append(dict(e=(u, v, w), ok=ok, tree=list(tree), total=total, comp=dict(comp), cycle=cycle, done=done))
    return dict(tree=tree, steps=steps, total=total)


def tree_path(tree, a, b):
    adj = {}
    for u, v, w in tree:
        adj.setdefault(u, []).append(v)
        adj.setdefault(v, []).append(u)
    stack = [(a, [a])]
    while stack:
        x, path = stack.pop()
        if x == b:
            return path
        for y in adj.get(x, []):
            if y not in path:
                stack.append((y, path + [y]))
    return None


def prim(vertices, edges, start):
    """Each step: the cut (edges with one end in the tree) and its lightest edge."""
    inside, tree, total = [start], [], 0
    steps = [dict(inside=list(inside), tree=[], cut=[], pick=None, total=0)]
    while len(inside) < len(vertices):
        cut = [e for e in edges if (e[0] in inside) != (e[1] in inside)]
        w = min(e[2] for e in cut)
        pick = [e for e in cut if e[2] == w]
        e = pick[0]
        new = e[1] if e[0] in inside else e[0]
        tree.append(e)
        total += e[2]
        steps.append(dict(inside=list(inside), cut=cut, pick=e, ties=pick, new=new, tree=list(tree), total=total))
        inside.append(new)
    return dict(tree=tree, steps=steps, total=total, order=inside)


# ---------------------------------------------------------------- master method
def master(a, b, p, k=0):
    """T(n) = a T(n/b) + n^p lg^k n.  Compares p with e = log_b a.  a, b are fractions."""
    from fractions import Fraction as Fr
    a, b = Fr(*a) if isinstance(a, tuple) else Fr(a), Fr(*b) if isinstance(b, tuple) else Fr(b)
    assert a >= 1 and b > 1
    e = math.log(a) / math.log(b)
    if abs(e - round(2 * e) / 2) < 1e-12:
        e = round(2 * e) / 2
    r = dict(a=a, b=b, p=p, k=k, e=e, gap=abs(p - e))
    if p < e:
        r.update(case=1, power=e, logs=0)
    elif p == e:
        r.update(case=2, power=e, logs=k + 1)
    else:
        r.update(case=3, power=p, logs=k, c=a / b ** int(p))
        assert r["c"] < 1
    return r


# ---------------------------------------------------------------- brute force
def selection_sort(A):
    A, steps, n = list(A), [], len(A)
    for i in range(n - 1):
        before, m = list(A), i
        for j in range(i + 1, n):
            if A[j] < A[m]:
                m = j
        A[i], A[m] = A[m], A[i]
        steps.append(dict(i=i, min=m, before=before, after=list(A), comparisons=n - 1 - i))
    return dict(sorted=A, steps=steps, comparisons=sum(s["comparisons"] for s in steps))


def string_match(T, P):
    rows = []
    for i in range(len(T) - len(P) + 1):
        j = 0
        while j < len(P) and P[j] == T[i + j]:
            j += 1
        rows.append(dict(shift=i, match=j, comparisons=min(j + 1, len(P))))
        if j == len(P):
            return dict(at=i, rows=rows, comparisons=sum(r["comparisons"] for r in rows))
    return dict(at=-1, rows=rows, comparisons=sum(r["comparisons"] for r in rows))


def tours(d, n):
    """All round trips from city 1."""
    from itertools import permutations
    D = lambda i, j: d[min(i, j), max(i, j)]
    out = []
    for q in permutations(range(2, n + 1)):
        t = (1,) + q + (1,)
        out.append(dict(tour=t, parts=[D(i, j) for i, j in zip(t, t[1:])], length=sum(D(i, j) for i, j in zip(t, t[1:]))))
    return out
