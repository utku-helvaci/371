# CMPE371 – Analysis of Algorithms (EMU, 2026-27 Fall)

**Website:** https://utku-helvaci.github.io/371/: read the notes in the browser, on a phone too. No GitHub account is needed, so this is the link to share with classmates.

**All topics in one PDF (182 pages):** [CMPE371_All_Topics_Lecture_Notes.pdf](00_Course_Info/CMPE371_All_Topics_Lecture_Notes.pdf)

The notes cover the final exam topics: the master method and everything after it. Few words, many pictures, 94 solved problems.

- Tables (coin row, matrix chain, LCS, knapsack, rod cutting): filled step by step in every problem. Then the finished table and how to read the answer from it.
- Greedy, BFS, DFS, Kruskal, Prim, Huffman, topological sort, shortest paths: the picture is drawn again at every step. In the longer Bellman–Ford examples the important steps are pictures, and a table shows all of them.

> **Extra = not in the lecture notes.** Topics 16, 17 and 18 and Problems 6.6 and 7.5 are not in the slides, not in the class photos and not in the trial exams. They have a violet label in the PDFs and on the website, and so do three short remarks (topics 5, 11 and 15). All other problems come from the course files or the class photos. Check the exam announcement before you learn the extra topics.

## Folders

| Folder | Topic | Pages | Solved problems | Class photos |
|---|---|---|---|---|
| `00_Course_Info` | Trial exams 1–5, midterm tutorial notes, study book, all topics in one PDF | | | |
| `01_Introduction` | Midterm topic: slides only | | | |
| `02_Running_Time_of_Loops` | Midterm topic: slides only | | | |
| `03_Asymptotic_Notation` | Midterm topic: slides and exercises | | | |
| `04_Recurrences` | Midterm topic: slides, exercises, Tutorial 4 | | | |
| `05_Master_Method` | The three cases, extra lg n, square root inside | 10 | 9 | 1 (9 Nov) |
| `06_Brute_Force` | Selection sort, word search, polynomial, travelling salesman | 6 | 6 | 4 (9 Nov, notebook) |
| `07_Coin_Row` | What dynamic programming is; the coin-row problem | 8 | 5 | 10 (9 Nov, 8 Dec, notebook) |
| `08_Matrix_Chain` | Tables M and S, where to put the brackets | 16 | 7 | 21 (10 Nov, notebook) |
| `09_LCS` | Longest common subsequence | 27 | 6 | 6 (notebook) |
| `10_Knapsack_01` | 0/1 knapsack | 13 | 8 | 9 (8 Dec, notebook) |
| `11_Rod_Cutting` | Where to cut a rod; when dynamic programming works | 7 | 4 | 12 (7 Dec, notebook) |
| `12_Greedy` | Activity selection, fractional knapsack | 14 | 7 | 18 (7 and 8 Dec, notebook) |
| `13_Graphs_and_BFS` | Graph words, how to store a graph, breadth-first search | 11 | 6 | 6 (15 Dec, notebook) |
| `14_DFS` | Depth-first search, start and finish times, the DFS forest | 15 | 6 | 8 (15 Dec, notebook) |
| `15_Minimum_Spanning_Trees` | Kruskal and Prim | 11 | 6 | 12 (21 Dec, notebook) |

**Extra topics: not in the lecture notes**

| Folder | Topic | Pages | Solved problems |
|---|---|---|---|
| `16_Huffman_Codes` | Short codes for frequent letters; reading a coded text | 10 | 6 |
| `17_Topological_Sort` | Tasks in the right order: with DFS, or by counting arrows | 11 | 6 |
| `18_Shortest_Paths` | Dijkstra, Bellman–Ford, graphs without cycles, Floyd–Warshall | 21 | 12 |

The notes of the extra topics come from the study book and the examples of the textbook (CLRS), so these folders have only the PDF.

Inside a topic folder:

- `NN_<Topic>_Lecture_Notes.pdf`: the notes written for this topic
- `Slides/`, `Exercises/`, `Tutorials/`, `Assignment/`: the course files
- `Class_Photos/Board/` and `Class_Photos/Notebook/`: photos from class

## The colours

| Colour | Meaning |
|---|---|
| Orange | we do this now |
| Blue | an older value we read |
| Green | taken, tree edge, answer |
| Red | not possible, rejected |
| Violet | extra: not in the lecture notes |

In a graph, a white vertex is not found yet, a gray one is found but still open, a black one is finished. Topic 5 has its own colours: the first box of Problem 5.1 explains them. Topic 18 explains its pictures in section 3.

## Trial exam questions: where are they solved?

| Exam | Question | Problem |
|---|---|---|
| Trial Exam 1 | Q4 | 5.2 |
| Trial Exam 2 | Q1 A | 5.7 |
| | Q1 C | 5.2 |
| | Q1 D | 5.4 |
| | Q2 | 5.6 |
| | Q3 | 6.2 |
| Trial Exam 4 | Q1, Q2, Q3, Q4 | 8.6, 9.5, 10.8, 11.4 |
| Trial Exam 5 | Q1, Q2, Q3, Q4 | 12.4, 12.7, 13.4, 14.4 |

All other questions (Trial Exam 1 Q1–Q3, Trial Exam 2 Q1 B and Q4, Trial Exam 3) are midterm topics.

## Corrections found while checking the material

The notes use the right values.

**Slides, exercises and tutorials**

- **Tutorials 4 and 5**: log₂(4/3) is 0.415, not 0.451.
- **Master method exercises, Ex 5** (2T(n/2) + n lg n): the slide says "cannot be applied". That is true for the basic case 2. Lecture 4 Part IV, slide 16 has the version with lg n, and it gives n lg² n.
- **Exercises L5, slide 3 (Ex 3)**: it says n = 5, but P has 9 numbers, so n = 8.
- **Lecture 5 Part I, slide 15**: 100 cities do not take "33 years". Even 20 cities take 77 000 years at 1 µs per tour.
- **Lecture 6, slide 22**: the line must be size(S) ≥ size(OPT∖{aᵢ}) = size(OPT) − 1. **Slide 26**: end(aᵢ) ≤ end(aₖ), not ≥. **Slide 9**: two vertices have the name G.
- **Lecture 7 Part III, slide 7**: the parent of E is C, not D.

**Board**

- **9 Nov, `2.jpg`**: 100! is about 9.3 × 10¹⁵⁷, not 10⁴⁴.
- **9 Nov, `6.jpg`** (coin row, reading the answer): start at the **right** end of B and go left.
- **9 Nov, `7.jpg`**: the Fibonacci numbers are 1, 1, 2, 3, 5, 8, 13, 21.
- **15 Dec, `IMG_20261215_112611.jpg`**: the last line of DFS_VISIT sets the finish time of **v**, not of u.
- **21 Dec, `IMG_20261221_104410.jpg`**: ST₂ has D twice. The one next to E is C.

**Notebook and shared sheet**

- **Matrix chain, 5 matrices**: M[1,3] with k = 2 is 100, not 120. M[1,4] is 138, 240, 102 for k = 1, 2, 3 (not 148, 180, 102). The answer 134 is right.
- **Matrix chain, 6 matrices**: M[2,6] is 114 for k = 4 and 90 for k = 5 (not 104 and 84). The final answer M[1,6] is **86**, not 88.
- **Rod cutting, length 5**: P(4) is 8, not 4. **Length 10**: P(8) is 15, not 24. Both answers stay the same.
- **Activity selection**: activity 10 finishes at 11, not 12.
- **Fractional knapsack, 8 Dec**: the value per unit of item 4 is 1.4, not 1.5.
- **BFS graph with r, s, t, …**: the edge u–x of the slide is missing. The distances stay the same.

## Files that belong to more than one topic

The whole file is in the first topic. The other topics have a small PDF with their own slides.

| Whole file | Small PDFs in |
|---|---|
| Lecture 4 Part IV (`05_Master_Method`) | `04_Recurrences` |
| Lecture 5 Part II (`07_Coin_Row`) | `08_Matrix_Chain` |
| Lecture 5 Part III (`09_LCS`) | `10_Knapsack_01` |
| Exercises L5 (`08_Matrix_Chain`) | `04_Recurrences`, `09_LCS`, `10_Knapsack_01`, `11_Rod_Cutting` |
| Lecture 7 Part I (`13_Graphs_and_BFS`) | `14_DFS` |
| Lecture 7 Part III (`13_Graphs_and_BFS`) | `04_Recurrences`, `12_Greedy`, `14_DFS` |

Four photos show more than one topic, so they are in each of those folders: board `1.jpg` (5 and 6), board `IMG_20261208_114204.jpg` (7, 10 and 12), notebook `IMG_20261208_114246.jpg` (10 and 12), notebook `WhatsApp Image 2026-12-14 at 11.21.49-2.jpeg` (10 and 12).

## What these notes leave out

- The other extra topics of the study book (backtracking, branch and bound, maximum flow and more): they are not in this year's slides or photos.
- The directed graph A–L on notebook page `15_Minimum_Spanning_Trees/Class_Photos/Notebook/IMG_20261226_034826.jpg`: there is no question with it.
- `00_Course_Info/Another_Course/`: one notebook page about the Feistel cipher. It is from another course.

## Editing or rebuilding the notes

Everything is in `_notes_source/`:

- `NN_topic.tex`: the text of one topic. `cmpe371.sty`: the look.
- `data.py`: the numbers and graphs of every problem. Its list `EXTRA` says which topics and problems get the violet label. `algos.py` runs the algorithms, and the `gen_*.py` files draw each step from the result.
- `check_answers.py`: checks the answers with a second method (try everything, or the networkx library) and against the answer on the board, on the slide or in the study book, where there is one (356 checks). It also stops if a problem that is not from class has no violet label.
- `make_site.py`: makes `index.html` and `notes/` from the PDFs.

`./build.sh` does all of it (6 to 8 minutes); `./build.sh 14_dfs` rebuilds one topic, the all-topics PDF and the website. It needs TeX Live, poppler (`pdfinfo`) and Python with networkx, PyMuPDF and Pillow. After a rebuild, commit `index.html` and `notes/` together with the PDFs.
