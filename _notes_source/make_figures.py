#!/usr/bin/env python3
"""Writes gen/*.tex: all step pictures and tables of the notes, drawn from real runs of the algorithms."""
import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODULES = ["gen_front", "gen_master", "gen_brute", "gen_dp", "gen_greedy", "gen_graphs", "gen_huffman", "gen_topo", "gen_paths"]


def main():
    out = HERE / "gen"
    out.mkdir(exist_ok=True)
    new = {}
    for m in MODULES:
        new.update(importlib.import_module(m).OUT)
    for f in out.glob("*.tex"):
        if f.stem not in new:
            f.unlink()
    for k, s in new.items():
        p = out / f"{k}.tex"
        s = s.rstrip("\n") + "%\n"
        if not p.exists() or p.read_text() != s:
            p.write_text(s)
    print(f"figures: {len(new)} files in gen/")


if __name__ == "__main__":
    sys.exit(main())
