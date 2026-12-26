"""All example data used in the notes: numbers, graphs and where each one comes from.

Graph positions are in centimetres of an abstract drawing; figs.py scales them.
Edges are listed in the order that decides ties (as on the board or slide).
"""

# ------------------------------------------------------------ master method: T(n) = a T(n/b) + n^p lg^k n
# (right side as printed, a, b, f as printed, p, k, source); b is a fraction (top, bottom)
MASTER = [
    ("4\\,T(n/2)+n", 4, (2, 1), "n", 1, 0, "Lecture 4"),
    ("4\\,T(n/2)+n^2", 4, (2, 1), "n^2", 2, 0, "Lecture 4"),
    ("4\\,T(n/2)+n^3", 4, (2, 1), "n^3", 3, 0, "Lecture 4, Tutorial 5"),
    ("9\\,T(n/3)+n", 9, (3, 1), "n", 1, 0, "Ex 1"),
    ("2\\,T(n/3)+1", 2, (3, 1), "1", 0, 0, "Ex 2"),
    ("T(n/3)+1", 1, (3, 1), "1", 0, 0, "Ex 3"),
    ("3\\,T(n/4)+n\\lg n", 3, (4, 1), "n\\lg n", 1, 1, "Ex 4"),
    ("2\\,T(n/2)+n\\lg n", 2, (2, 1), "n\\lg n", 1, 1, "Ex 5"),
    ("2\\,T(n/2)+n^3", 2, (2, 1), "n^3", 3, 0, "Ex 6, Tutorial 5"),
    ("T(9n/10)+n", 1, (10, 9), "n", 1, 0, "Ex 7"),
    ("2\\,T(n/4)+\\sqrt n", 2, (4, 1), "\\sqrt n", 0.5, 0, "Ex 8"),
    ("5\\,T(n/3)+n^2", 5, (3, 1), "n^2", 2, 0, "Tutorial 5"),
    ("4\\,T(n/4)+n", 4, (4, 1), "n", 1, 0, "Tutorial 5"),
    ("\\tfrac43\\,T(n/2)+\\lg n", (4, 3), (2, 1), "\\lg n", 0, 1, "Tutorial 5"),
    ("8\\,T(n/2)+n^4", 8, (2, 1), "n^4", 4, 0, "Tutorial 5"),
    ("T(2n/3)+1", 1, (3, 2), "1", 0, 0, "Tutorial 5"),
    ("7\\,T(n/8)+n\\lg n", 7, (8, 1), "n\\lg n", 1, 1, "Tutorial notes 3.6"),
    ("6\\,T(n/4)+n^2", 6, (4, 1), "n^2", 2, 0, "Tutorial notes 3.7"),
    ("4\\,T(n/2)+n^{1.5}", 4, (2, 1), "n^{1.5}", 1.5, 0, "Trial Exam 1, Q4"),
    ("4\\,T(n/3)+n\\lg n", 4, (3, 1), "n\\lg n", 1, 1, "Trial Exam 2, Q1 C"),
    ("3\\,T(n/2)+n^2", 3, (2, 1), "n^2", 2, 0, "Trial Exam 2, Q1 D"),
    ("4\\,T(n/2)+n^2\\lg n", 4, (2, 1), "n^2\\lg n", 2, 1, "Trial Exam 2, Q2"),
]
# T(n) = a T(sqrt n) + q lg n  becomes  S(m) = a S(m/2) + q m  with m = lg n
MASTER_ROOT = [
    ("2\\,T(\\sqrt n)+\\lg n", 2, "m", "Tutorial notes 3.6"),
    ("4\\,T(\\sqrt n)+\\lg n^2", 4, "2m", "Tutorial notes 3.7"),
    ("T(\\sqrt n)+\\lg\\sqrt n", 1, "\\tfrac m2", "Trial Exam 2, Q1 A"),
]

# ------------------------------------------------------------ brute force
SORT_1 = [7, 3, 2, 5]                                      # Lecture 5 Part I
STR_1 = ("10010101101001100101111010", "001011")           # Lecture 5 Part I
STR_2 = ("It is never too late to have a happy childhood.", "happy")   # Lecture 5 Part I
STR_W = ("0000000001", "0001")                             # own example: the worst case
POLY = ([5, 1, 3, 2], 2)                                   # own example: 2x^3+3x^2+x+5 at x=2 (a_0 first)
TSP_4 = {(1, 2): 2, (1, 3): 9, (1, 4): 10, (2, 3): 6, (2, 4): 4, (3, 4): 3}   # own example, 4 cities

# ------------------------------------------------------------ coin row
COIN_1 = [5, 10, 5, 50, 25, 100, 50, 25, 5, 5]             # board, 9 Nov
COIN_2 = [5, 20, 50, 20, 10, 5, 5, 20, 50, 20, 20]         # board, 8 Dec
COIN_S1 = [5, 1, 6, 10, 5, 2]                              # Lecture 5 Part II
COIN_S2 = [5, 1, 2, 10, 6, 2]                              # Lecture 5 Part II
COIN_B = [7, 9, 10, 9, 3, 5, 2]                            # study book, C.13

# ------------------------------------------------------------ matrix chain
MC_1 = [4, 3, 5, 2, 6, 4]                                  # board, 10 Nov
MC_2 = [2, 3, 4, 2, 5, 3, 2]                               # board, 10 Nov
MC_A = [6, 7, 3, 1, 2, 4, 5]                               # Assignment 2
MC_S1 = [10, 20, 5, 15, 50, 10, 15]                        # Lecture 5 Part II, slides 36-43
MC_S2 = [30, 35, 15, 5, 10, 20, 25]                        # Exercises L5, slides 5-16
MC_X = [2, 3, 2, 4, 5, 2, 4, 5, 4]                         # Exercises L5, question 7
MC_T = [2, 4, 3, 4, 5]                                     # Trial Exam 4, Q1

# ------------------------------------------------------------ LCS
LCS_S = ("ABCB", "BDCAB")                                  # Lecture 5 Part III
LCS_C = ("ABCACDAAB", "BACCBBABAAB")                       # notebook
LCS_X1 = ("adcadef", "cadaefb")                            # Exercises L5, slide 4
LCS_X2 = ("ATGCCCGGTG", "GCGATCG")                         # Exercises L5, slide 2
LCS_T = ("ATGCTTA", "TTGCATAAT")                           # Trial Exam 4, Q2
LCS_W = ("ABCBDAB", "BDCABA")                              # Lecture 5 Part III, slide 2

# ------------------------------------------------------------ 0/1 knapsack: sizes, values, capacity
KS_A = ([1, 5, 3, 4], [15, 10, 1, 5], 8)                   # notebook
KS_B = ([8, 4, 4, 8, 4, 4], [10, 40, 30, 50, 20, 30], 12)  # notebook
KS_C = ([10, 30, 20, 50, 20], [40, 20, 80, 70, 50], 70)    # board, 8 Dec
KS_S1 = ([2, 3, 4, 5], [3, 4, 5, 6], 5)                    # Lecture 5 Part III
KS_S2 = ([5, 15, 10, 5, 5], [100, 150, 30, 100, 200], 25)  # Lecture 5 Part III
KS_X = ([5, 20, 10, 5, 15, 20], [20, 10, 10, 20, 5, 5], 40)                       # Exercises L5, question 4
KS_X2 = ([5, 10, 5, 15, 20, 10, 5, 5], [60, 100, 120, 50, 80, 100, 150, 75], 50)  # Exercises L5, Ex 2
KS_T = ([20, 10, 40, 40, 30, 20], [100, 200, 50, 150, 300, 250], 80)              # Trial Exam 4, Q3

# ------------------------------------------------------------ rod cutting: prices of length 1, 2, ...
ROD_1 = [2, 3, 7, 8, 10]                                   # notebook, L = 5
ROD_2 = [2, 6, 5, 7, 12, 13, 16, 15, 20, 21]               # notebook, L = 10
ROD_X = [1, 2, 3, 5, 6, 6]                                 # Exercises L5, Q13-14
ROD_T = [5, 7, 8, 11, 13, 16]                              # Trial Exam 4, Q4

# ------------------------------------------------------------ activities: name -> (start, finish)
ACT_1 = {i + 1: t for i, t in enumerate(zip([3, 2, 12, 6, 5, 0, 1, 3, 5, 8], [5, 13, 14, 10, 7, 6, 4, 8, 9, 11]))}
ACT_2 = {1: (3, 5), 2: (6, 8), 3: (1, 4), 4: (4, 7), 5: (7, 10), 6: (6, 8), 7: (9, 10)}
ACT_S = {i + 1: t for i, t in enumerate(
    [(1, 4), (3, 5), (0, 6), (5, 7), (3, 8), (5, 9), (6, 10), (8, 11), (8, 12), (2, 13), (12, 14)])}
ACT_T = {i + 1: t for i, t in enumerate(
    zip([1, 2, 3, 4, 7, 8, 9, 9, 11, 12], [3, 5, 4, 7, 10, 9, 11, 13, 12, 14]))}

# ------------------------------------------------------------ fractional knapsack: sizes, values, capacity
FR_1 = ([10, 20, 30], [60, 100, 120], 50)
FR_2 = ([10, 30, 20, 50, 20], [40, 20, 80, 70, 50], 70)
FR_T = ([4, 3, 5, 4, 1, 3, 2], [10, 15, 15, 8, 7, 9, 4], 15)


# ------------------------------------------------------------ graphs
def graph(pos, edges, directed=False, bends=None, root=None):
    es = []
    for e in edges.split():
        a = e.split(":")
        u, v = a[0].split("-")
        es.append((u, v, float(a[1]) if len(a) > 1 and "." in a[1] else int(a[1]) if len(a) > 1 else None))
    return dict(pos=pos, edges=es, directed=directed, bends=bends or {}, root=root)


# BFS on the board of 15 Dec
BFS_1 = graph({"A": (0, 2), "B": (2, 2), "C": (4, 2), "D": (0, 0), "E": (2, 0), "F": (4, 0), "G": (6, 1), "H": (1, -1.5)},
              "A-B A-D D-B B-E E-D D-H H-E C-E C-F C-G F-G", True, root="A")
# BFS in the notebook and Lecture 7 Part I, slide 16
BFS_2 = graph({"r": (0, 1.6), "s": (2, 1.6), "t": (4, 1.6), "u": (6, 1.6), "v": (0, 0), "w": (2, 0), "x": (4, 0), "y": (6, 0)},
              "r-s r-v s-w w-t w-x t-x t-u u-y x-y", root="s")
# Lecture 7 Part I, slide 13
BFS_3 = graph({"1": (0, 1.8), "2": (2.2, 1.8), "3": (3.8, 0.9), "4": (2.2, 0), "5": (0, 0)},
              "1-2 1-5 2-3 2-4 2-5 3-4 4-5", root="1")
# Lecture 7 Part III: used for BFS (root B) and for DFS
G_L7 = graph({"A": (0, 1.9), "B": (1.8, 1.9), "D": (3.6, 1.9), "G": (6, 1.9), "C": (1.4, 0), "E": (3.8, 0), "F": (5.6, 0), "H": (7.4, 0.9)},
             "A-B A-C B-D C-A C-D C-E D-C D-E D-F E-F G-D G-F G-H H-F H-G", True,
             bends={("A", "C"): 16, ("C", "A"): 16, ("C", "D"): 14, ("D", "C"): 14, ("G", "H"): 16, ("H", "G"): 16}, root="B")
# Trial Exam 5, Q3 (BFS from G) and Q4 (DFS)
G_T5 = graph({"A": (1.2, 1.7), "B": (3.4, 1.7), "C": (5.6, 1.7), "D": (0, 0), "F": (2.3, 0), "E": (4.5, 0), "G": (7, 0.6)},
             "A-B A-D B-C B-F C-E C-G D-F E-B E-F F-A G-E", True, root="G")
# Lecture 7 Part I, slide 21 (BFS exercise)
BFS_X = graph({"a": (0, 3), "b": (0, 1.5), "g": (0, 0), "c": (1.7, 2.3), "f": (1.7, 0.75), "d": (3.4, 3), "e": (3.4, 1.5), "h": (3.4, 0), "i": (5, 0.75)},
              "a-b a-c b-f c-e c-f d-c e-d e-h e-i f-g f-h g-b h-e i-h", True,
              bends={("e", "h"): 14, ("h", "e"): 14}, root="a")
BFS_X["lab"] = {"b": "left", "e": "right", "c": "above", "f": "below", "i": "above"}

# DFS on the board of 15 Dec
DFS_1 = graph({"A": (0, 1.7), "B": (1.9, 1.7), "C": (3.8, 1.7), "D": (5.7, 1.7), "E": (0, 0), "F": (1.9, 0), "G": (3.8, 0), "H": (5.7, 0)},
              "A-B B-C A-E B-E E-F C-F F-G G-D D-H G-H")
DFS_2 = graph({"A": (0, 1.8), "B": (1.7, 1.8), "C": (3.4, 1.8), "D": (5.1, 1.8), "E": (6.8, 1.8),
               "F": (0, 0), "G": (1.7, 0), "H": (3.4, 0), "I": (5.1, 0), "J": (6.8, 0)},
              "A-B A-F B-C B-F C-G C-H D-E D-H D-I E-I F-G G-B H-G I-J J-E", True)
# Lecture 7 Part I, slides 25-29
DFS_S1 = graph({"u": (0, 1.6), "v": (2, 1.6), "w": (4, 1.6), "x": (0, 0), "y": (2, 0), "z": (4, 0)},
               "u-v u-x v-y y-x x-v w-y w-z z-z", True)
# Lecture 7 Part I, slide 35
DFS_S2 = graph({"x": (1.6, 2.2), "y": (4, 2.2), "z": (6.4, 2.2), "s": (0, 1.1), "t": (5.2, 1.1), "w": (1.6, 0), "v": (4, 0), "u": (6.4, 0)},
               "x-s x-y x-v s-w s-v w-x y-v y-t t-v v-w z-y z-t z-u u-v", True)

# Kruskal in the notebook
MST_K = graph({"A": (0, 2.6), "B": (1.8, 2.6), "C": (3.6, 2.6), "D": (5.4, 2.6), "E": (0, 1.2), "F": (1.8, 1.2), "G": (3.6, 1.2), "H": (5.4, 1.2),
               "I": (1.8, -0.2), "J": (3.6, -0.2)},
              "G-I:2 F-I:3 E-I:3 E-F:4 F-G:4 A-B:5 B-C:5 G-J:7 D-H:8 H-J:8 B-E:9 I-J:9 A-E:10 B-F:11 C-F:11 C-G:12 G-H:13 C-D:15")
# Lecture 7 Part II, slides 5-6 (Kruskal) and 13 (Prim from a)
MST_S1 = graph({"a": (0, 1.2), "b": (1.4, 2.4), "c": (3.6, 2.4), "d": (5.8, 2.4), "e": (7.2, 1.2), "f": (5.8, 0), "g": (3.6, 0), "h": (1.4, 0), "i": (2.7, 1.2)},
               "h-g:1 g-f:2 c-i:2 a-b:4 c-f:4 i-g:6 c-d:7 i-h:7 b-c:8 a-h:8 d-e:9 e-f:10 b-h:11 d-f:14")
MST_S1["wside"] = {("a", "b"): "north west", ("a", "h"): "south west", ("d", "e"): "north east", ("e", "f"): "north west",       # short edges: number beside the edge
                   ("c", "i"): "south east", ("i", "h"): "south east", ("i", "g"): "north east"}
# Lecture 7 Part II, slide 8
MST_S2 = graph({"v1": (1.2, 2.4), "v2": (3.6, 2.4), "v3": (4.8, 1.2), "v4": (3.6, 0), "v5": (1.2, 0), "v6": (0, 1.2), "v7": (2.4, 1.2)},
               "v1-v7:1 v3-v7:3 v3-v4:3 v2-v7:4 v2-v3:15 v4-v7:16 v4-v5:17 v1-v2:20 v1-v6:23 v5-v6:25 v5-v7:25 v6-v7:36")
# Prim on the board of 21 Dec
MST_P1 = graph({"A": (0, 3.9), "C": (0, 2.6), "D": (1.6, 2.5), "B": (3.1, 4.2), "F": (5, 3.4), "E": (3.3, 2.1), "H": (4.8, 1.6),
                "G": (0.7, 0.7), "L": (1.9, 0.7), "J": (3.6, 0.7), "K": (2.9, -0.7)},
               "A-C:10 A-D:9 C-D:8 C-G:7 D-G:6 D-L:4 G-L:3 L-K:11 D-E:2 D-B:4 D-J:11 B-F:5 E-F:3 F-H:2 H-J:1 E-J:9 J-K:7", root="H")
MST_P2 = graph({"A": (1.7, 3.2), "B": (4.6, 3.2), "C": (0, 1.9), "D": (2.6, 1.9), "E": (0.4, 0), "F": (2.6, 0), "G": (4.6, 0)},
               "A-B:14 A-C:5 A-D:4 A-E:4 A-G:9 B-D:15 B-G:11 C-D:6 C-F:6 D-F:7 D-G:8 E-F:2 E-G:1 F-G:9",
               bends={("A", "E"): "out=175,in=170,looseness=1.8", ("A", "G"): "out=55,in=20,looseness=2.6", ("E", "G"): -48}, root="D")
MST_P2["box"] = (-1.3, -1.15, 6.6, 4.65)
# The small network next to the MST definition (board, 21 Dec); the board gives no names
MST_0 = graph({"P": (0, 1.4), "Q": (1.5, 2.2), "R": (2.6, 1.2), "S": (1.3, 0), "T": (-0.4, 0)},
              "P-Q:1 P-T:2 T-S:4 P-R:5 Q-R:7 Q-S:9 R-S:11 P-S:20", bends={("Q", "S"): "out=10,in=-5,looseness=2.9"})
MST_0["box"] = (-0.7, -0.3, 3.3, 2.5)
# Spanning trees (board, 21 Dec)
SPAN = graph({"A": (0, 1), "B": (1.5, 2), "C": (1.7, 0.9), "D": (3.4, 1.6), "E": (1.2, -0.3), "F": (3.4, 0)},
             "A-B A-C A-E B-C B-D C-D C-E C-F D-F E-F")

# ------------------------------------------------------------ Huffman codes: letters and how often they come
HUF_0 = "BANANA"                                           # own example
HUF_1 = [("a", 40), ("b", 7), ("c", 12), ("d", 15), ("e", 26)]                 # study book, Example 24.1
HUF_1_BITS = "111101110"                                   # study book, Example 24.1
HUF_2 = [("a", 45), ("b", 13), ("c", 12), ("d", 16), ("e", 9), ("f", 5)]       # textbook example (CLRS)
HUF_3 = [("a", 4), ("b", 6), ("c", 9), ("d", 11), ("e", 15), ("f", 30)]        # study book, Exercise 24.1
HUF_4 = "MISSISSIPPI"                                      # own example, with ties

# ------------------------------------------------------------ topological sort
TOPO_1 = graph({"A": (0, 1.7), "B": (0, 0), "C": (1.9, 1.7), "D": (1.9, 0), "E": (3.8, 1.7), "F": (3.8, 0), "G": (5.5, 0.85)},
               "A-C B-C B-D C-E D-E D-F E-G F-G", True)                        # study book, Example 29.5
TOPO_C = graph({"underwear": (0, 3), "socks": (1.95, 3), "watch": (3.8, 3), "pants": (0, 2), "shoes": (1.95, 2), "shirt": (3.8, 2),
                "belt": (1.1, 1), "tie": (3.8, 1), "jacket": (2.45, 0)},
               "underwear-pants underwear-shoes socks-shoes pants-shoes pants-belt shirt-belt shirt-tie belt-jacket tie-jacket", True)
#                                                            getting dressed: textbook example (CLRS); order of the search as in the book:
TOPO_C_ORDER = ["shirt", "tie", "jacket", "belt", "watch", "underwear", "pants", "shoes", "socks"]
TOPO_N = graph({"A": (0, 1.3), "B": (0, 0), "C": (1.7, 1.3), "D": (1.7, 0)}, "A-C B-C B-D", True)     # own example: all orders

# ------------------------------------------------------------ shortest paths
SP_POS = {"s": (0, 1.1), "t": (1.9, 2.2), "x": (4.3, 2.2), "y": (1.9, 0), "z": (4.3, 0)}
SP_1 = graph(SP_POS, "s-t:10 s-y:5 t-x:1 t-y:2 y-t:3 y-x:9 y-z:2 x-z:4 z-x:6 z-s:7", True,      # textbook example (CLRS)
             bends={("t", "y"): 14, ("y", "t"): 14, ("x", "z"): 14, ("z", "x"): 14}, root="s")
SP_1["wpos"] = {("z", "s"): .66, ("s", "y"): .42, ("y", "x"): .62}
SP_2 = dict(MST_S1, root="a", lab={"a": "above", "e": "above", "i": "right"})                   # study book, Example 31.3 (the graph of Lecture 7 Part II)
SP_NEG = graph({"s": (0, 0.8), "a": (1.8, 1.6), "b": (1.8, 0), "c": (3.6, 1.6)}, "s-a:2 s-b:3 b-a:-2 a-c:1", True, root="s")     # study book, 31.5
BF_1 = graph({"s": (0, 1.1), "u": (1.9, 2.2), "v": (1.9, 0), "w": (4.3, 2.2), "x": (4.3, 0)},                                     # study book, Example 31.1
             "s-u:4 s-v:5 u-w:-2 v-u:-3 w-x:3 v-x:6 x-w:1", True, bends={("w", "x"): 14, ("x", "w"): 14}, root="s")
BF_1N = graph(BF_1["pos"], "s-u:4 s-v:5 u-w:-2 v-u:-3 w-x:3 v-x:6 x-w:1 x-v:-8", True,
              bends={("w", "x"): 14, ("x", "w"): 14, ("v", "x"): 12, ("x", "v"): 12}, root="s")
BF_2 = graph(SP_POS, "t-x:5 t-y:8 t-z:-4 x-t:-2 y-x:-3 y-z:9 z-x:7 z-s:2 s-t:6 s-y:7", True,     # textbook example (CLRS)
             bends={("t", "x"): 12, ("x", "t"): 12}, root="s")
BF_2["wpos"] = {("z", "s"): .66, ("s", "y"): .42, ("y", "x"): .7, ("t", "z"): .3, ("t", "y"): .35}
DAG_1 = graph({v: (1.5 * i, 0) for i, v in enumerate("rstxyz")}, "r-s:5 r-t:3 s-t:2 s-x:6 t-x:7 t-y:4 t-z:2 x-y:-1 x-z:1 y-z:-2", True,      # textbook example (CLRS)
              bends={("r", "t"): 48, ("s", "x"): 48, ("t", "y"): "bend right=55,looseness=1.35", ("t", "z"): "bend right=65,looseness=1.2", ("x", "z"): 48}, root="s")
DAG_1["box"] = (-.25, -1.62, 7.75, .8)
DAG_1["lab"] = {v: "below" for v in "rstxyz"}
DAG_2 = graph(MST_S1["pos"], " ".join(f"{min(u, v)}-{max(u, v)}:{w}" for u, v, w in MST_S1["edges"]), True, root="a")       # study book, Example 31.2
DAG_2["lab"], DAG_2["wside"] = SP_2["lab"], MST_S1["wside"]
FW_1 = graph({"1": (0, 1.9), "2": (2.6, 1.9), "3": (2.6, 0), "4": (0, 0)}, "1-2:3 1-3:8 2-4:1 3-2:4 4-1:2 4-3:-5", True)     # study book, Example 31.4
FW_1["wpos"] = {("1", "3"): .3, ("2", "4"): .3}
FW_2 = graph({"1": (0, 1.5), "2": (2.2, 2.6), "3": (4.4, 1.5), "4": (3.5, 0), "5": (0.9, 0)},                                # textbook example (CLRS)
             "1-2:3 1-3:8 1-5:-4 2-4:1 2-5:7 3-2:4 4-1:2 4-3:-5 5-4:6", True)
FW_2["wpos"] = {("1", "3"): .72, ("2", "5"): .3, ("2", "4"): .68, ("4", "1"): .7}
WAR_1 = graph({"1": (0, 1.5), "2": (2.1, 1.5), "3": (0, 0), "4": (2.1, 0)}, "1-2 2-4 4-2 3-1", True, bends={("2", "4"): 16, ("4", "2"): 16})      # study book, Example 31.5

# ------------------------------------------------------------ the topics: file, folder, name, one line, picture on the home page
TOPICS = [
    ("05_master_method", "05_Master_Method", "Master method",
     "Solve T(n) = a·T(n/b) + f(n) by comparing two powers. Also with √n inside, and when it does not work.", "05_aug_line"),
    ("06_brute_force", "06_Brute_Force", "Brute force",
     "Try everything: selection sort, a word in a text, a polynomial, the travelling salesman.", "06_card"),
    ("07_coin_row", "07_Coin_Row", "Dynamic programming and the coin row",
     "What dynamic programming is, and the most valuable coins without neighbours.", "07_idea"),
    ("08_matrix_chain", "08_Matrix_Chain", "Matrix-chain multiplication",
     "The tables M and S box by box with every split, and how to read the brackets.", "08_card"),
    ("09_lcs", "09_LCS", "Longest common subsequence",
     "The table of two words, one box at a time, and how to read the answer.", "09_s_table"),
    ("10_knapsack_01", "10_Knapsack_01", "0/1 knapsack",
     "Fill the table column by column, then read which items are in the bag.", "10_s1_table"),
    ("11_rod_cutting", "11_Rod_Cutting", "Rod cutting",
     "Where to cut a rod so that the pieces bring the most money.", "11_idea"),
    ("12_greedy", "12_Greedy", "Greedy algorithms",
     "Activity selection and fractional knapsack, step by step, and why greedy can be wrong.", "12_act2_lanes"),
    ("13_graphs_and_bfs", "13_Graphs_and_BFS", "Graphs and breadth-first search (BFS)",
     "How a graph is stored. Then BFS with the graph and the queue drawn at every step.", "13_waves"),
    ("14_dfs", "14_DFS", "Depth-first search (DFS)",
     "The graph, the stack and the start/finish times drawn at every step.", "14_1_result"),
    ("15_minimum_spanning_trees", "15_Minimum_Spanning_Trees", "Minimum spanning trees",
     "Kruskal and Prim, one edge at a time.", "15_k1_result"),
    ("16_huffman", "16_Huffman_Codes", "Huffman codes",
     "Short codes for frequent letters: join the two smallest, step by step. Then read a coded text.", "16_card"),
    ("17_topological_sort", "17_Topological_Sort", "Topological sort",
     "Put tasks in a line so that every arrow points forward. With DFS, and by counting arrows.", "17_card"),
    ("18_shortest_paths", "18_Shortest_Paths", "Shortest paths",
     "Dijkstra, Bellman–Ford, the method for graphs without cycles, and Floyd–Warshall, every step drawn.", "18_card"),
]

# ------------------------------------------------------------ extra = not in the lecture notes: topics ("16") and single problems ("6.6")
# They get the violet label in the PDFs and on the website. Is one of them shown in class later? Take it out here, name the
# class source in the .tex file and build again. (Short remarks that are not from class: \extranote in the .tex file.)
EXTRA = ["16", "17", "18", "6.6", "7.5"]

# ------------------------------------------------------------ where is a trial-exam question solved?  (exam, question, what, formula, problem)
EXAMS = [
    (1, "Q4", "Master method", "T(n)=4\\,T(n/2)+n^{1.5}", "5.2"),
    (2, "Q1 A", "Square root inside", "T(n)=T(\\sqrt n)+\\lg\\sqrt n", "5.7"),
    (2, "Q1 C", "Master method", "T(n)=4\\,T(n/3)+n\\lg n", "5.2"),
    (2, "Q1 D", "Master method", "T(n)=3\\,T(n/2)+n^2", "5.4"),
    (2, "Q2", "Recurrence of the algorithm August(n)", "", "5.6"),
    (2, "Q3", "Running time of selection sort", "", "6.2"),
    (4, "Q1", "Matrix chain, four matrices", "", "8.6"),
    (4, "Q2", "LCS of ATGCTTA and TTGCATAAT", "", "9.5"),
    (4, "Q3", "0/1 knapsack, six items, room 80", "", "10.8"),
    (4, "Q4", "Rod cutting, length 6", "", "11.4"),
    (5, "Q1", "Activity selection, ten activities", "", "12.4"),
    (5, "Q2", "Fractional knapsack, seven items", "", "12.7"),
    (5, "Q3", "BFS from G and its tree", "", "13.4"),
    (5, "Q4", "DFS and its tree on the time line", "", "14.4"),
]
