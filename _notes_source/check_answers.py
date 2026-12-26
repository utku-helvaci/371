#!/usr/bin/env python3
"""Checks every example of the notes twice:
  1. against a different, slower method (trying every possibility, or networkx);
  2. against the answer on the board, slide or exam key, where there is one.
It also checks that every problem that is not from class has the label "not in the lecture notes".
Run:  python3 check_answers.py      (needs networkx; stops at the first difference)
"""
import itertools
import math
import re
from pathlib import Path

import networkx as nx

import algos as al
import data as da

INF = math.inf
done = 0


def ok(cond, msg):
    global done
    if not cond:
        raise SystemExit("WRONG: " + msg)
    done += 1


# ------------------------------------------------------------------ coin row
def coin_brute(c):
    best = 0
    for pick in itertools.product([0, 1], repeat=len(c)):
        if all(not (a and b) for a, b in zip(pick, pick[1:])):
            best = max(best, sum(x for x, p in zip(c, pick) if p))
    return best


for coins, best, chosen in [(da.COIN_1, 190, [2, 4, 6, 8, 10]), (da.COIN_2, 140, [1, 3, 5, 7, 9, 11]),
                            (da.COIN_S1, 17, [1, 4, 6]), (da.COIN_S2, 17, [1, 4, 6]), (da.COIN_B, 23, [2, 4, 6])]:
    r = al.coin_row(coins)
    ok(r["best"] == best == coin_brute(coins), f"coin row {coins}: {r['best']}")
    ok(sum(coins[k - 1] for k in r["chosen"]) == best, f"coin row pick {coins}")
    ok(r["chosen"] == chosen, f"coin row chosen {coins}: {r['chosen']}")
ok(al.coin_row(da.COIN_1)["F"] == [0, 5, 10, 10, 60, 60, 160, 160, 185, 185, 190], "coin row 1, F row")
ok(al.coin_row(da.COIN_2)["F"] == [0, 5, 20, 55, 55, 65, 65, 70, 85, 120, 120, 140], "coin row 2, F row")
ok(al.coin_row(da.COIN_2)["B"][1:] == [1, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1], "coin row 2, B row")


# ------------------------------------------------------------------ matrix chain
def all_parens(i, j):
    if i == j:
        yield 0, i
        return
    for k in range(i, j):
        for a in all_parens(i, k):
            for b in all_parens(k + 1, j):
                yield None, (k, a, b)


def cost(p, i, j, t):
    if i == j:
        return 0
    k, a, b = t[1]
    return cost(p, i, k, a) + cost(p, k + 1, j, b) + p[i - 1] * p[k] * p[j]


for p, best, par in [(da.MC_1, 134, "((A1 (A2 A3)) (A4 A5))"), (da.MC_2, 86, "((A1 (A2 A3)) ((A4 A5) A6))"),
                     (da.MC_A, 121, "((A1 (A2 A3)) ((A4 A5) A6))"), (da.MC_S1, 8750, "((A1 A2) (((A3 A4) A5) A6))"),
                     (da.MC_S2, 15125, "((A1 (A2 A3)) ((A4 A5) A6))"),
                     (da.MC_X, 172, "(((A1 A2) (A3 (A4 A5))) ((A6 A7) A8))"), (da.MC_T, None, None)]:
    r = al.matrix_chain(p)
    n = r["n"]
    costs = [cost(p, 1, n, t) for t in all_parens(1, n)]
    ok(len(costs) == math.comb(2 * n - 2, n - 1) // n, f"number of parenthesisations for n={n}")
    ok(r["best"] == min(costs), f"matrix chain {p}: {r['best']} vs {min(costs)}")
    if best is not None:
        ok(r["best"] == best, f"matrix chain {p}: {r['best']}")
        ok(r["paren"] == par, f"matrix chain {p}: {r['paren']}")
m = al.matrix_chain(da.MC_X)
ok(m["M"][4, 7] == 120 and m["S"][4, 7] == 5 and m["ties"][1, 8] == [5, 7], "exam table A, B, C, D")
m1 = al.matrix_chain(da.MC_1)["M"]
ok([m1[k] for k in [(1, 2), (2, 3), (3, 4), (4, 5), (1, 3), (2, 4), (3, 5), (1, 4), (2, 5), (1, 5)]]
   == [60, 30, 60, 48, 54, 66, 88, 102, 102, 134], "matrix chain example 1, table M")
m2 = al.matrix_chain(da.MC_2)["M"]
ok([m2[k] for k in [(1, 3), (2, 4), (3, 5), (4, 6), (1, 4), (2, 5), (3, 6), (1, 5), (2, 6), (1, 6)]]
   == [36, 54, 54, 42, 56, 72, 58, 78, 78, 86], "matrix chain example 2, table M")


# ------------------------------------------------------------------ LCS
def lcs_brute(X, Y):
    if len(X) > len(Y):
        X, Y = Y, X
    for size in range(len(X), 0, -1):
        found = set()
        for idx in itertools.combinations(range(len(X)), size):
            w = "".join(X[i] for i in idx)
            it = iter(Y)
            if all(ch in it for ch in w):
                found.add(w)
        if found:
            return size, found
    return 0, {""}


for (X, Y), best, seq in [(da.LCS_S, 3, "BCB"), (da.LCS_C, 6, "ABAAAB"), (da.LCS_X1, 5, "cadef"), (da.LCS_X2, None, None),
                          (da.LCS_T, None, None), (da.LCS_W, 4, "BCBA")]:
    r = al.lcs(X, Y)
    size, words = lcs_brute(X, Y)
    ok(r["best"] == size and r["seq"] in words, f"LCS {X} {Y}: {r['seq']} vs {size} {words}")
    if best is not None:
        ok(size == best and seq in words, f"LCS key {X} {Y}")


# ------------------------------------------------------------------ 0/1 knapsack
def ks_brute(s, v, C):
    best = 0
    for pick in itertools.product([0, 1], repeat=len(s)):
        if sum(a * p for a, p in zip(s, pick)) <= C:
            best = max(best, sum(a * p for a, p in zip(v, pick)))
    return best


for (s, v, C), best, items in [(da.KS_A, 25, [1, 2]), (da.KS_B, 100, [2, 3, 6]), (da.KS_C, 170, [1, 3, 5]), (da.KS_S1, 7, [1, 2]),
                               (da.KS_S2, 450, [1, 2, 5]), (da.KS_X, 60, [1, 2, 3, 4]), (da.KS_X2, 605, [1, 2, 3, 6, 7, 8]),
                               (da.KS_T, None, None)]:
    r = al.knapsack(s, v, C)
    ok(r["best"] == ks_brute(s, v, C), f"knapsack {s} {v} {C}")
    ok(sum(v[i - 1] for i in r["items"]) == r["best"] and sum(s[i - 1] for i in r["items"]) <= C, f"knapsack items {s}")
    if best is not None:
        ok(r["best"] == best and r["items"] == items, f"knapsack key {s}: {r['best']} {r['items']}")
NOTEBOOK = ["0 0 0 0 0 0", "0 40 40 40 40 40", "0 40 40 80 80 80", "0 40 40 120 120 120", "0 40 60 120 120 130", "0 40 60 120 120 170",
            "0 40 60 140 140 170", "0 40 60 140 150 170"]                       # exam question in the notebook, 14 Dec
x = al.knapsack(*da.KS_C)["KS"]
ok([[x[c, j] for j in range(6)] for c in range(0, 71, 10)] == [[int(q) for q in line.split()] for line in NOTEBOOK], "exam table of the notebook, room 70")
x = al.knapsack(*da.KS_X)["KS"]
ok([x[35, 4], x[35, 5], x[35, 6], x[40, 4], x[40, 5], x[40, 6]] == [50, 55, 55, 60, 60, 60], "exam table a..f")


# ------------------------------------------------------------------ rod cutting
def rod_brute(P, L):
    if L == 0:
        return 0
    return max(P[i - 1] + rod_brute(P, L - i) for i in range(1, L + 1))


for P, RC, pieces in [(da.ROD_1, [0, 2, 4, 7, 9, 11], [1, 1, 3]), (da.ROD_2, [0, 2, 6, 8, 12, 14, 18, 20, 24, 26, 30], [2] * 5),
                      (da.ROD_X, [0, 1, 2, 3, 5, 6, 7], [1, 1, 4]), (da.ROD_T, None, None)]:
    r = al.rod(P, len(P))
    ok(r["best"] == rod_brute(P, len(P)), f"rod {P}")
    ok(sum(P[i - 1] for i in r["pieces"]) == r["best"] and sum(r["pieces"]) == len(P), f"rod pieces {P}")
    if RC:
        ok(r["RC"] == RC and r["pieces"] == pieces, f"rod key {P}: {r['RC']} {r['pieces']}")


# ------------------------------------------------------------------ activity selection
def act_brute(a):
    names = list(a)
    for size in range(len(names), 0, -1):
        for sub in itertools.combinations(names, size):
            iv = sorted(a[x] for x in sub)
            if all(p[1] <= q[0] for p, q in zip(iv, iv[1:])):
                return size
    return 0


for a, sch in [(da.ACT_1, [[7, 5, 10, 3], [1, 9], [6, 4], [8], [2]]), (da.ACT_2, [[3, 4, 5], [1, 2, 7], [6]]),
               (da.ACT_S, [[1, 4, 8, 11], [2, 6], [3, 7], [5, 9], [10]]), (da.ACT_T, None)]:
    r = al.activities(a)
    ok(len(r["schedules"][0]) == act_brute(a), f"activities {a}")
    if sch:
        ok(r["schedules"] == sch, f"activities key: {r['schedules']}")
ok(al.activities(da.ACT_1)["idle"] == 3 and al.activities(da.ACT_2)["idle"] == 2, "idle time on the board: 3 and 2")


# ------------------------------------------------------------------ fractional knapsack (check: move value in small pieces)
def frac_brute(s, v, C):
    units = sorted((v[i] / s[i] for i in range(len(s)) for _ in range(s[i])), reverse=True)
    return sum(units[:C])


for (s, v, C), best in [(da.FR_1, 240), (da.FR_2, 198), (da.FR_T, None)]:
    r = al.fractional(s, v, C)
    ok(abs(r["best"] - frac_brute(s, v, C)) < 1e-9, f"fractional {s}")
    if best:
        ok(abs(r["best"] - best) < 1e-9, f"fractional key {s}: {r['best']}")


# ------------------------------------------------------------------ graphs
def nxg(g):
    G = nx.DiGraph() if g["directed"] else nx.Graph()
    G.add_nodes_from(g["pos"])
    for u, v, w in g["edges"]:
        G.add_edge(u, v, weight=w)
    return G


def adj(g, special=None):
    a = al.adjacency(sorted(g["pos"]), g["edges"], g["directed"])
    a.update(special or {})
    return a


for g, dist in [(da.BFS_1, dict(A=0, B=1, D=1, E=2, H=2)), (da.BFS_2, dict(r=1, s=0, t=2, u=3, v=2, w=1, x=2, y=3)),
                (da.BFS_3, {"1": 0, "2": 1, "3": 2, "4": 2, "5": 1}), (da.G_L7, dict(A=3, B=0, C=2, D=1, E=2, F=2)),
                (da.G_T5, None), (da.BFS_X, None)]:
    r = al.bfs(adj(g), g["root"])
    truth = nx.single_source_shortest_path_length(nxg(g), g["root"])
    ok({v: d for v, d in r["d"].items() if d < INF} == dict(truth), f"BFS from {g['root']}")
    if dist:
        ok({v: d for v, d in r["d"].items() if d < INF} == dist, f"BFS key {r['d']}")


def times(r):
    return {v: (r["start"][v], r["end"][v]) for v in r["start"]}


BOARD_A = {"A": ["E", "B"]}                       # on the board, A goes to E first
r = al.dfs(adj(da.DFS_1, BOARD_A), sorted(da.DFS_1["pos"]))
ok(times(r) == dict(A=(0, 15), E=(1, 14), B=(2, 13), C=(3, 12), F=(4, 11), G=(5, 10), D=(6, 9), H=(7, 8)), "DFS board ex. 1")
r = al.dfs(adj(da.DFS_1), sorted(da.DFS_1["pos"]))
ok(times(r) == dict(A=(0, 15), B=(1, 14), C=(2, 13), F=(3, 12), E=(4, 5), G=(6, 11), D=(7, 10), H=(8, 9)), "DFS ex. 1, alphabetical")
r = al.dfs(adj(da.DFS_2), sorted(da.DFS_2["pos"]))
ok(times(r) == dict(A=(0, 11), B=(1, 10), C=(2, 7), G=(3, 4), H=(5, 6), F=(8, 9), D=(12, 19), E=(13, 18), I=(14, 17), J=(15, 16)), "DFS board ex. 2")
r = al.dfs(adj(da.DFS_S1), sorted(da.DFS_S1["pos"]), 1)
ok(times(r) == dict(u=(1, 8), v=(2, 7), y=(3, 6), x=(4, 5), w=(9, 12), z=(10, 11)), "DFS slide ex. 1")
r = al.dfs(adj(da.DFS_S2, {"s": ["w", "v"]}), ["x", "y", "z", "s", "t", "w", "v", "u"], 1)
ok(times(r) == dict(x=(1, 12), s=(2, 7), w=(3, 4), v=(5, 6), y=(8, 11), t=(9, 10), z=(13, 16), u=(14, 15)), f"DFS slide ex. 2 {times(r)}")
r = al.dfs(adj(da.G_L7), sorted(da.G_L7["pos"]))
ok(times(r) == dict(A=(0, 11), B=(1, 10), D=(2, 9), C=(3, 8), E=(4, 7), F=(5, 6), G=(12, 15), H=(13, 14)), "DFS Lecture 7 Part III")
ok(r["pi"]["E"] == "C", "DFS Lecture 7 Part III: parent of E")
for g in (da.DFS_1, da.DFS_2, da.DFS_S1, da.DFS_S2, da.G_L7, da.G_T5):       # networkx visits the same way
    r = al.dfs(adj(g), sorted(g["pos"]))
    G = nx.DiGraph() if g["directed"] else nx.Graph()
    G.add_nodes_from(sorted(g["pos"]))
    G.add_edges_from(sorted((u, v) for u, v, _ in g["edges"]) if g["directed"] else [])
    if g["directed"]:
        order = sorted(r["start"], key=r["start"].get)
        ok(order == list(nx.dfs_preorder_nodes(G)), "DFS order vs networkx")
        ok(sorted(r["end"], key=r["end"].get) == list(nx.dfs_postorder_nodes(G)), "DFS finish order vs networkx")

for g, best in [(da.MST_K, 50), (da.MST_S1, 37), (da.MST_S2, 51), (da.MST_P1, 42), (da.MST_P2, 27), (da.MST_0, 12)]:
    V = sorted(g["pos"])
    truth = nx.minimum_spanning_tree(nxg(g)).size("weight")
    k = al.kruskal(V, g["edges"])
    ok(k["total"] == truth == best and len(k["tree"]) == len(V) - 1, f"Kruskal {k['total']} vs {truth}")
    for s in V:
        ok(al.prim(V, g["edges"], s)["total"] == best, f"Prim from {s}")


# ------------------------------------------------------------------ Huffman codes
def huf_brute(w):
    """Cheapest binary tree over the weights w: try every way to split them into two groups."""
    n, best = len(w), {}
    for m in sorted(range(1, 2 ** n), key=lambda q: bin(q).count("1")):
        idx = [i for i in range(n) if m >> i & 1]
        if len(idx) == 1:
            best[m] = 0
            continue
        sub, low = (m - 1) & m, INF
        while sub:
            low = min(low, best[sub] + best[m ^ sub])
            sub = (sub - 1) & m
        best[m] = low + sum(w[i] for i in idx)
    return best[2 ** n - 1]


def prefix_free(words):
    return not any(a != b and b.startswith(a) for a in words for b in words)


def counted(text):
    return [(a, text.count(a)) for a in dict.fromkeys(text)]


for freq, bits, fixed, code, joins in [
        (da.HUF_1, 213, 300, dict(a="0", e="10", d="110", b="1110", c="1111"), [19, 34, 60, 100]),
        (da.HUF_2, 224, 300, dict(a="0", c="100", b="101", f="1100", e="1101", d="111"), [14, 25, 30, 55, 100]),
        (da.HUF_3, 175, 225, None, [10, 19, 26, 45, 75]),
        (counted(da.HUF_0), 9, 12, dict(A="0", B="10", N="11"), [3, 6]),
        (counted(da.HUF_4), 21, 22, dict(S="0", M="100", P="101", I="11"), [3, 7, 11])]:
    r = al.huffman(freq)
    ok(r["bits"] == bits == huf_brute([c for _, c in freq]) and r["fixed"] == fixed, f"Huffman {freq}: {r['bits']} of {r['fixed']}")
    ok([q["z"]["w"] for q in r["steps"]] == joins and sum(joins) == bits, "Huffman: the joined numbers add up to the bits")
    ok(prefix_free(r["code"].values()) and sum(2 ** -len(c) for c in r["code"].values()) == 1, "Huffman code is a full prefix code")
    ok(code is None or r["code"] == code, f"Huffman code {r['code']}")
ok({a: len(c) for a, c in al.huffman(da.HUF_3)["code"].items()} == dict(f=1, c=3, d=3, e=3, a=4, b=4), "Huffman, Exercise 24.1: code lengths")
r = al.huffman(da.HUF_1)
ok(al.decode(r["root"], da.HUF_1_BITS)["out"] == "cab" and "".join(r["code"][q] for q in "cab") == da.HUF_1_BITS, "Huffman decoding")
ok(prefix_free(["0", "10", "110", "111"]) and not prefix_free(["0", "01", "11"]) and not prefix_free(["0", "01", "10"]), "prefix codes")


def readings(bits, code):
    """All ways to cut the bits into code words."""
    if not bits:
        return [""]
    return [a + rest for a, c in code.items() if bits.startswith(c) for rest in readings(bits[len(c):], code)]


ok(sorted(readings("010", dict(A="0", B="01", C="10"))) == ["AC", "BA"], "010 can be read in two ways")

# ------------------------------------------------------------------ topological sort
r = al.topo_dfs(adj(da.TOPO_1), sorted(da.TOPO_1["pos"]))
ok(times(r) == dict(A=(1, 8), B=(9, 14), C=(2, 7), D=(10, 13), E=(3, 6), F=(11, 12), G=(4, 5)) and "".join(r["order"]) == "BDFACEG", "topological sort, Example 29.5")
k = al.kahn(adj(da.TOPO_1))
ok("".join(k["order"]) == "ABCDEFG" and k["order"] == list(nx.lexicographical_topological_sort(nxg(da.TOPO_1))), "topological sort by in-degree")
c_adj = al.adjacency(da.TOPO_C_ORDER, da.TOPO_C["edges"], True)
rc = al.topo_dfs(c_adj, da.TOPO_C_ORDER)
ok(rc["order"] == ["socks", "underwear", "pants", "shoes", "watch", "shirt", "belt", "tie", "jacket"], f"getting dressed {rc['order']}")
ok(times(rc) == dict(shirt=(1, 8), tie=(2, 5), jacket=(3, 4), belt=(6, 7), watch=(9, 10), underwear=(11, 16), pants=(12, 15), shoes=(13, 14), socks=(17, 18)), "getting dressed, times")
for g, order in [(da.TOPO_1, r["order"]), (da.TOPO_1, k["order"]), (da.TOPO_C, rc["order"]), (da.TOPO_C, al.kahn(adj(da.TOPO_C))["order"])]:
    ok(all(order.index(u) < order.index(v) for u, v, _ in g["edges"]) and sorted(order) == sorted(g["pos"]), f"topological order {order}")
ok(sorted("".join(q) for q in nx.all_topological_sorts(nxg(da.TOPO_N))) == ["".join(q) for q in al.all_orders(adj(da.TOPO_N))] == ["ABCD", "ABDC", "BACD", "BADC", "BDAC"], "all orders")
k = al.kahn(adj(da.DFS_S1))
ok(not k["ok"] and k["order"] == ["u", "w"] and not nx.is_directed_acyclic_graph(nxg(da.DFS_S1)), "a cycle: no topological order")


# ------------------------------------------------------------------ shortest paths
def sp_brute(g, s):
    """Shortest distance by trying every path without a repeated vertex."""
    out, best = {}, {v: INF for v in g["pos"]}
    for u, v, w in al.arcs(g):
        out.setdefault(u, []).append((v, w))

    def go(v, d, seen):
        best[v] = min(best[v], d)
        for x, w in out.get(v, []):
            if x not in seen:
                go(x, d + w, seen | {x})

    go(s, 0, {s})
    return best


def tree_ok(g, r, s):
    """Following the parents back gives a path with exactly the distance d."""
    w = {(u, v): q for u, v, q in al.arcs(g)}
    for v in r["d"]:
        if r["d"][v] < INF:
            x, tot = v, 0
            while x != s:
                tot, x = tot + w[r["pi"][x], x], r["pi"][x]
            if tot != r["d"][v]:
                return False
    return True


D = lambda text: {q.split(":")[0]: float(q.split(":")[1]) for q in text.split()}
for g, s, key, order in [(da.SP_1, "s", D("s:0 y:5 z:7 t:8 x:9"), "syztx"),
                         (da.SP_2, "a", D("a:0 b:4 c:12 d:19 e:21 f:11 g:9 h:8 i:14"), "abhgfcide"),
                         (da.SP_2, "i", D("i:0 c:2 f:6 g:6 h:7 d:9 b:10 a:14 e:16"), "icfghdbae")]:
    r = al.dijkstra(g, s)
    ok(r["d"] == key == sp_brute(g, s) == dict(nx.single_source_dijkstra_path_length(nxg(g), s)), f"Dijkstra from {s}: {r['d']}")
    ok("".join(r["order"]) == order and tree_ok(g, r, s), f"Dijkstra order from {s}: {r['order']}")
r = al.dijkstra(da.SP_NEG, "s")
ok(r["d"]["c"] == 3 and sp_brute(da.SP_NEG, "s")["c"] == 2, "Dijkstra is wrong with a negative edge: 3 instead of 2")
for g, key, rows in [(da.BF_1, D("s:0 u:2 v:5 w:0 x:3"), {1: D("s:0 u:2 v:5 w:2 x:5"), 2: D("s:0 u:2 v:5 w:0 x:3")}),
                     (da.BF_2, D("s:0 t:2 x:4 y:7 z:-2"), {1: D(f"s:0 t:6 x:inf y:7 z:inf"), 2: D("s:0 t:6 x:4 y:7 z:2"), 3: D("s:0 t:2 x:4 y:7 z:2"), 4: D("s:0 t:2 x:4 y:7 z:-2")})]:
    r = al.bellman_ford(g, "s")
    ok(r["d"] == key == sp_brute(g, "s") == dict(nx.single_source_bellman_ford_path_length(nxg(g), "s")) and not r["cycle"], f"Bellman-Ford {r['d']}")
    ok(all(r["passes"][i - 1]["d"] == v for i, v in rows.items()) and tree_ok(g, r, "s"), "Bellman-Ford, values after each pass")
ok(al.bellman_ford(da.BF_1N, "s")["cycle"] and nx.negative_edge_cycle(nxg(da.BF_1N)) and -3 - 2 + 3 - 8 == -10, "Bellman-Ford finds the negative cycle")
for g, s, order, key in [(da.DAG_1, "s", "rstxyz", D("r:inf s:0 t:2 x:6 y:5 z:3")), (da.DAG_2, "a", "abcdefghi", D("a:0 b:4 c:12 d:19 e:28 f:16 g:18 h:8 i:14"))]:
    r = al.dag_paths(g, s, list(order))
    ok(r["d"] == key == sp_brute(g, s) and tree_ok(g, r, s), f"DAG shortest paths {r['d']}")
    ok(all(order.index(u) < order.index(v) for u, v, _ in g["edges"]), "DAG order")
M = lambda text: [[float(q) for q in line.split()] for line in text.split("/")]
for g, key in [(da.FW_1, M("0 3 -1 4/3 0 -4 1/7 4 0 5/2 -1 -5 0")),
               (da.FW_2, M("0 1 -3 2 -4/3 0 -4 1 -1/7 4 0 5 3/2 -1 -5 0 -2/8 5 1 6 0"))]:
    r = al.floyd_warshall(g)
    ok([[r["D"][i, j] for j in r["V"]] for i in r["V"]] == key, f"Floyd-Warshall {r['D']}")
    truth = nx.floyd_warshall(nxg(g))
    w = {(u, v): q for u, v, q in g["edges"]}
    for i in r["V"]:
        ok({j: r["D"][i, j] for j in r["V"]} == sp_brute(g, i) == dict(truth[i]), f"Floyd-Warshall row {i}")
        for j in r["V"]:
            q = al.fw_path(r, i, j)
            ok(sum(w[a, b] for a, b in zip(q, q[1:])) == r["D"][i, j], f"Floyd-Warshall path {q}")
ok(al.fw_path(al.floyd_warshall(da.FW_1), "1", "3") == ["1", "2", "4", "3"], "Floyd-Warshall path 1 to 3")
r = al.warshall(da.WAR_1)
ok(["".join(str(r["R"][i, j]) for j in r["V"]) for i in r["V"]] == ["0101", "0101", "1101", "0101"], "Warshall")
ok({k for k, v in r["R"].items() if v} == set(nx.transitive_closure(nxg(da.WAR_1), reflexive=False).edges()), "Warshall vs networkx")

# greedy trap (Lecture 6, slide 9)
trap = {"S": dict(A=1, B=10, C=100), "A": dict(D=2, E=1), "B": dict(F=100, G=100), "C": dict(H=200, I=20), "D": dict(T=2000),
        "E": dict(T=1000), "F": dict(T=500), "G": dict(T=200), "H": dict(T=1), "I": dict(T=5), "T": dict(Goal=1), "Goal": {}}
x, tot = "S", 0
while trap[x]:
    y = min(trap[x], key=trap[x].get)
    tot += trap[x][y]
    x = y
G = nx.DiGraph([(u, v, dict(weight=w)) for u in trap for v, w in trap[u].items()])
ok(tot == 1003 and nx.shortest_path_length(G, "S", "Goal", weight="weight") == 126, "greedy trap 1003 / 126")

# ------------------------------------------------------------------ master method
KEY = [(2, 0), (2, 1), (3, 0), (2, 0), (math.log(2, 3), 0), (0, 1), (1, 1), (1, 2), (3, 0), (1, 0), (.5, 1), (2, 0), (1, 1), (math.log2(4 / 3), 0),
       (4, 0), (0, 1), (1, 1), (2, 0), (2, 0), (math.log(4, 3), 0), (2, 0), (2, 2)]


def limit(a, b, p, k, power, logs, J=4000):
    """T(b^j) divided by the claimed answer, computed step by step; it must settle at a constant."""
    a, b = float(a), float(b)
    lb, R, out = math.log2(b), None, []
    for j in range(1, J + 1):
        g = lambda i: power * i * math.log(b) + logs * math.log(i * lb)          # ln of the claimed answer at n = b^i
        f = p * j * math.log(b) + (k * math.log(j * lb) if k else 0)
        if R is None:
            R = (a + math.exp(f)) / math.exp(g(1))
        else:
            R = math.exp(math.log(a) + g(j - 1) - g(j)) * R + math.exp(f - g(j))
        out.append(R)
    return out


ok(len(KEY) == len(da.MASTER), "one key per recurrence")
for (tex, a, b, f, p, k, src), (power, logs) in zip(da.MASTER, KEY):
    r = al.master(a, b, p, k)
    ok(abs(r["power"] - power) < 1e-12 and r["logs"] == logs, f"master {tex}: {r}")
    R = limit(r["a"], r["b"], p, k, power, logs)
    ok(0 < R[-1] < 1e3 and abs(R[-1] / R[len(R) // 2] - 1) < 2e-3, f"master {tex}: T/answer = {R[len(R) // 2]} -> {R[-1]}")
for (tex, a, f, src), (power, logs) in zip(da.MASTER_ROOT, [(1, 1), (2, 0), (1, 0)]):
    r = al.master(a, 2, 1)
    ok((r["power"], r["logs"]) == (power, logs), f"master {tex}: {r}")
# 2T(n/2) + n/lg n: the levels cost n/j, the sum is n(1 + H_j), so n lg lg n
H = [sum(1 / i for i in range(1, 2 ** q + 1)) for q in (8, 16)]
ok(abs((H[1] - H[0]) / (8 * math.log(2)) - 1) < .001, "2T(n/2)+n/lg n = n lg lg n")


def lv(f, n=8):
    return [4 ** i * f(n // 2 ** i) for i in range(3)] + [64]


ok(lv(lambda x: x) == [8, 16, 32, 64] and lv(lambda x: x ** 2) == [64] * 4 and lv(lambda x: x ** 3) == [512, 256, 128, 64], "three trees for n=8")
T = lambda n: 1 if n == 1 else 2 * T(n // 2) + n ** 3
ok(all(3 * T(n) == 4 * n ** 3 - n for n in (1, 2, 4, 8, 16, 32)), "2T(n/2)+n^3 = 4/3 n^3 - 1/3 n")

# ------------------------------------------------------------------ brute force
r = al.selection_sort(da.SORT_1)
ok(r["sorted"] == [2, 3, 5, 7] and r["comparisons"] == 6 and [s["after"] for s in r["steps"]] == [[2, 3, 7, 5], [2, 3, 7, 5], [2, 3, 5, 7]], "selection sort")
for (T_, P_), at, cmpr in [(da.STR_1, 15, 34), (da.STR_2, 31, 38), (da.STR_W, 6, 28)]:
    r = al.string_match(T_, P_)
    ok(r["at"] == T_.find(P_) == at and r["comparisons"] == cmpr, f"string matching {P_}: {r['at']} {r['comparisons']}")
c, x = da.POLY
ok(sum(q * x ** i for i, q in enumerate(c)) == 35, "polynomial")
t = al.tours(da.TSP_4, 4)
ok(len(t) == 6 and sorted({q["length"] for q in t}) == [18, 21, 29], "TSP with 4 cities")

q = da.TSP_4                                              # 3 cities: the tours of 2 cities are 4, 12, 18, the tour of 3 is 17
ok([2 * q[1, 2], 2 * q[2, 3], 2 * q[1, 3]] == [4, 12, 18] and q[1, 2] + q[2, 3] + q[1, 3] == 17, "TSP with 3 cities")

# facts quoted in the notes
ok(f"{math.factorial(100):.2e}".startswith("9.33e+157"), "100!")
ok([math.comb(2 * n - 2, n - 1) // n for n in range(1, 11)] == [1, 1, 2, 5, 14, 42, 132, 429, 1430, 4862], "Catalan")
ok(round(math.factorial(20) / 1e9 / 86400 / 365.25) == 77, "20! at 1e9 per second = 77 years")
ok(round(math.log2(4 / 3), 3) == 0.415, "log2(4/3)")

print(f"all {done} checks passed")


# ------------------------------------------------------------------ the label "not in the lecture notes" (list EXTRA in data.py)
def problems(tex):
    """(title, source) of every \\problem[room]{title}{source} in a topic file"""
    for m in re.finditer(r"\\problem(?:\[[^\]]*\])?(?=\{)", tex):
        parts, i = [], m.end()
        for _ in range(2):
            j, depth = i, 0
            while True:
                depth += {"{": 1, "}": -1}.get(tex[j], 0)
                j += 1
                if depth == 0:
                    break
            parts.append(tex[i + 1:j - 1])
            i = j
        yield tuple(parts)


FROM_CLASS = re.compile(r"Lecture \d|slides? |board|notebook|[Ee]xercise deck|Exercises L5|[Tt]utorial|Trial Exam|Assignment")
count = {"class": 0, "extra": 0}
for name, *_ in da.TOPICS:
    num = int(name[:2])
    for i, (title, source) in enumerate(problems((Path(__file__).parent / f"{name}.tex").read_text(encoding="utf-8")), 1):
        labelled = str(num) in da.EXTRA or f"{num}.{i}" in da.EXTRA
        if not labelled and not FROM_CLASS.search(f"{title} {source}"):
            raise SystemExit(f"Problem {num}.{i} ({source}) is not from class: put it into EXTRA in data.py")
        count["extra" if labelled else "class"] += 1
print(f"{count['class']} problems from class, {count['extra']} with the label \"not in the lecture notes\"")
