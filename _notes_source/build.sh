#!/usr/bin/env bash
# Builds the lecture notes and copies each PDF into its topic folder, joins all topics into
# one PDF, then redraws the website.
# Usage:  ./build.sh                    (all topics)
#         ./build.sh 14_dfs             (one topic)
# Needs pdflatex (TeX Live), python3 with networkx, PyMuPDF and Pillow.
# Temporary files go to a temp dir, not into the topic folders. The PDFs are built side by side, one per processor core.
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
export SOURCE_DATE_EPOCH=1798243200 FORCE_SOURCE_DATE=1     # fixed date: the same text gives the same PDF file
BUILD="${BUILD_DIR:-$(mktemp -d)}"
mkdir -p "$BUILD"
declare -A DEST=(
  [05_master_method]="05_Master_Method"
  [06_brute_force]="06_Brute_Force"
  [07_coin_row]="07_Coin_Row"
  [08_matrix_chain]="08_Matrix_Chain"
  [09_lcs]="09_LCS"
  [10_knapsack_01]="10_Knapsack_01"
  [11_rod_cutting]="11_Rod_Cutting"
  [12_greedy]="12_Greedy"
  [13_graphs_and_bfs]="13_Graphs_and_BFS"
  [14_dfs]="14_DFS"
  [15_minimum_spanning_trees]="15_Minimum_Spanning_Trees"
  [16_huffman]="16_Huffman_Codes"
  [17_topological_sort]="17_Topological_Sort"
  [18_shortest_paths]="18_Shortest_Paths"
)

python3 check_answers.py        # every example is solved twice; stops here if two answers differ
python3 make_figures.py         # writes gen/*.tex (all step pictures and tables)

latex() {                       # latex NAME: three passes, the PDF lands in $BUILD
  for pass in 1 2 3; do
    if ! pdflatex -interaction=nonstopmode -halt-on-error -output-directory "$BUILD" "$1.tex" > "$BUILD/$1.stdout" 2>&1; then
      echo "FAILED: $1 (pass $pass) -- see $BUILD/$1.log"; grep -m5 -A3 '^!' "$BUILD/$1.log" || true; exit 1
    fi
  done
  grep -E '^(Overfull|LaTeX Warning: .*undefined)' "$BUILD/$1.log" | sed "s/^/    note: $1: /" || true
}
pages() { pdfinfo "$1" | awk '/^Pages:/{print $2}'; }

names=("$@")
[ ${#names[@]} -eq 0 ] && names=("${!DEST[@]}")
for i in "${!names[@]}"; do names[i]="$(basename "${names[i]%.tex}")"; done
readarray -t names < <(printf '%s\n' "${names[@]}" | sort)
for name in "${names[@]}"; do : "${DEST[$name]:?unknown topic $name}"; done

# all_topics = all topics in one PDF, with a contents list and the trial-exam table.
# cards = the small pictures on the home page.
rm -f "$BUILD/failed"
for name in all_topics cards "${names[@]}"; do
  while (( $(jobs -rp | wc -l) >= $(nproc) )); do sleep 1; done
  ( latex "$name" ) || touch "$BUILD/failed" &
done
wait
if [ -e "$BUILD/failed" ]; then echo "Stopped: no PDF was changed."; exit 1; fi

for name in "${names[@]}"; do
  dest="${DEST[$name]}"
  cp "$BUILD/$name.pdf" "../$dest/${dest}_Lecture_Notes.pdf"
  echo "OK  $name -> $dest/${dest}_Lecture_Notes.pdf ($(pages "$BUILD/$name.pdf") pages)"
done
cp "$BUILD/all_topics.pdf" ../00_Course_Info/CMPE371_All_Topics_Lecture_Notes.pdf
echo "OK  all_topics -> 00_Course_Info/CMPE371_All_Topics_Lecture_Notes.pdf ($(pages "$BUILD/all_topics.pdf") pages)"
cp "$BUILD/cards.pdf" gen/cards.pdf

# The website (index.html and notes/) shows the PDFs as pictures: redraw the ones just built.
python3 make_site.py "${names[@]}"
