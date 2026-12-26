"""Small lists for all_topics.tex and cards.tex, made from data.py (topics, trial-exam questions)."""
import data as da

OUT = {}

# which topics and problems get the violet label "not in the lecture notes" (cmpe371.sty reads this file)
OUT["00_extra"] = "".join(f"\\markextra{{{x}}}%\n" for x in da.EXTRA)

# all topics, one after the other
OUT["00_inputs"] = "".join(f"\\clearpage\\input{{{name}}}\n" for name, *_ in da.TOPICS)

# one picture per topic for the home page of the website (cards.tex makes one PDF page of each)
OUT["00_cards"] = "".join(f"\\begin{{preview}}\\fig{{{card}}}\\end{{preview}}\n" for *_, card in da.TOPICS)


def exams():
    rows, last = [], None
    for ex, q, what, formula, prob in da.EXAMS:
        if last not in (None, ex):
            rows.append("\\midrule\n")
        rows.append((f"\\textbf{{Trial Exam {ex}}}" if ex != last else "") + f" & {q} & {what}" + (f":\\enspace ${formula}$" if formula else "")
                    + f" & \\hyperref[p:{prob}]{{Problem {prob}}} & \\pageref{{p:{prob}}}\\\\\n")
        last = ex
    return ("\\begin{tabular}{@{}lllll@{}}\\toprule\n\\textbf{Exam} & \\textbf{Question} & \\textbf{What} & \\textbf{Solved in} & \\textbf{Page}\\\\\\midrule\n"
            + "".join(rows) + "\\bottomrule\\end{tabular}")


OUT["00_exams"] = exams()
