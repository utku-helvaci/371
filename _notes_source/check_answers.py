#!/usr/bin/env python3
"""Checks every example of the notes twice:
  1. against a different, slower method (trying every possibility, or networkx);
  2. against the answer on the board, slide or exam key, where there is one.
Run:  python3 check_answers.py      (needs networkx; stops at the first difference)
"""
import itertools
import math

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
