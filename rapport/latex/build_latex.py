"""Convertit les sections Markdown du mémoire en un projet LaTeX (Overleaf, Prism…).

Usage : python3 rapport/latex/build_latex.py
Produit rapport/latex/main.tex, rapport/latex/chapitres/*.tex et copie les figures.
Les numéros de chapitres, sections, figures et tableaux sont générés par LaTeX
dans le même ordre que dans les fichiers Markdown, ce qui conserve les renvois.
"""
import glob
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
RAPPORT = os.path.dirname(HERE)
SECTIONS = os.path.join(RAPPORT, "sections")

UNICODE = {
    "θ": r"\ensuremath{\theta}", "α": r"\ensuremath{\alpha}", "≥": r"\ensuremath{\geq}",
    "−": r"\ensuremath{-}", "→": r"\ensuremath{\rightarrow}", "●": r"\CIRCLE{}",
    "◐": r"\LEFTcircle{}", "○": r"\Circle{}", "·": r"\textperiodcentered{}", "…": r"\dots{}",
    "τ": r"\ensuremath{\tau}", "ℓ": r"\ensuremath{\ell}", "μ": r"\ensuremath{\mu}", "κ": r"\ensuremath{\kappa}",
    "←": r"\ensuremath{\leftarrow}", "×": r"\ensuremath{\times}", "⊥": r"\ensuremath{\bot}", "∈": r"\ensuremath{\in}",
    "‖": r"\ensuremath{\|}", "≠": r"\ensuremath{\neq}",
}


def escape(t):
    t = t.replace("\\", r"\textbackslash{}")
    for a, b in (("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"), ("_", r"\_"),
                 ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")):
        t = t.replace(a, b)
    t = t.replace(r"\textbackslash\{\}", r"\textbackslash{}")
    for a, b in UNICODE.items():
        t = t.replace(a, b)
    return t


# --- références : numéro → clé -------------------------------------------------
def load_refs():
    text = open(os.path.join(SECTIONS, "90_references.md"), encoding="utf-8").read()
    refs = []
    for m in re.finditer(r"^\[(\d+)\] (.+)$", text, re.M):
        n, body = int(m.group(1)), m.group(2)
        first = body.split(",")[0].split(".")[0].strip().lower()
        year = re.search(r"\((\d{4})\)", body)
        key = re.sub(r"[^a-z]", "", first) + (year.group(1) if year else "")
        if body.startswith("MITRE Corporation. MITRE ATLAS"):
            key = "mitreatlas"
        elif body.startswith("MITRE Corporation. MITRE ATT&CK"):
            key = "mitreattack"
        refs.append((n, key, body))
    return refs


REFS = load_refs()
KEY = {n: k for n, k, _ in REFS}
assert len(set(KEY.values())) == len(KEY), "clés de références en double"

TOKEN = re.compile(r"(\*\*(?:[^*]|\*[^*\n]+\*)+?\*\*|\*[^*\n]+\*|`[^`]+`|\[\d+(?:, \d+)*\])")


def inline(t):
    out = []
    for piece in TOKEN.split(t):
        if not piece:
            continue
        if piece.startswith("**") and piece.endswith("**") and len(piece) > 4:
            out.append(r"\textbf{" + inline(piece[2:-2]) + "}")
        elif piece.startswith("*") and piece.endswith("*") and len(piece) > 2:
            out.append(r"\emph{" + inline(piece[1:-1]) + "}")
        elif piece.startswith("`"):
            out.append(r"\texttt{" + escape(piece[1:-1]).replace("/", r"/\allowbreak{}") + "}")
        elif re.fullmatch(r"\[\d+(?:, \d+)*\]", piece):
            nums = [int(x) for x in piece[1:-1].split(",")]
            out.append(r"\cite{" + ",".join(KEY[n] for n in nums) + "}")
        else:
            out.append(subscripts(escape(piece)))
    return "".join(out)


SUB = re.compile(r"(?<=[A-Za-z)}])\\_([A-Za-zÀ-ÿ0-9]+|\\ensuremath\{\\ell\})")


def subscripts(t):
    """Notations « x_y » : y en indice (après échappement, « _ » est devenu « \\_ »)."""
    return SUB.sub(lambda m: r"\textsubscript{" + m.group(1) + "}", t)


def strip_num(title):
    return re.sub(r"^\d+(\.\d+)*\s+", "", title.strip())


def table(block, caption):
    rows = [r.strip() for r in block.splitlines() if r.strip().startswith("|")]
    rows = [r for r in rows if not re.match(r"^\|[\s:|-]+\|$", r)]
    cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
    n = max(len(r) for r in cells)
    size = r"\small" if n <= 4 else (r"\footnotesize" if n <= 6 else r"\scriptsize")
    import math
    weights = []
    for j in range(n):
        lens = [len(r[j]) for r in cells[1:] if j < len(r)] or [1]
        weights.append(math.sqrt(max(sum(lens) / len(lens), len(cells[0][j]) * 0.6 if j < len(cells[0]) else 4, 4)))
    hs = [n * w / sum(weights) for w in weights]
    spec = "".join(r">{\raggedright\arraybackslash\hsize=%.2f\hsize}X" % h for h in hs)
    out = [r"\begin{table}[htbp]", r"\centering", size]
    if caption:
        out.append(r"\caption{" + caption + "}")
    out += [r"\begin{tabularx}{\textwidth}{" + spec + "}", r"\toprule"]
    for i, r in enumerate(cells):
        r = r + [""] * (n - len(r))
        if i == 0:
            out.append(" & ".join(r"\textbf{" + inline(c.replace("**", "")) + "}" for c in r) + r" \\")
            out.append(r"\midrule")
        else:
            out.append(" & ".join(inline(c) for c in r) + r" \\")
    out += [r"\bottomrule", r"\end{tabularx}", r"\end{table}"]
    return "\n".join(out)


def caption_text(block):
    inner = block[1:-1] if block.endswith("*") else block[1:]
    inner = re.sub(r"^(Tableau|Figure) \d+\.\d+ — ", "", inner)
    return inline(inner)


def code_block(text):
    """Bloc ``` (prompts en annexe) : lignes conservées, retrait reproduit, police du texte."""
    paras, cur = [], []
    for line in text.splitlines():
        if not line.strip():
            if cur:
                paras.append(cur)
                cur = []
            continue
        indent = len(line) - len(line.lstrip())
        cur.append((r"\hspace*{%.1fem}" % (indent * 0.5) if indent else "") + escape(line.strip()))
    if cur:
        paras.append(cur)
    body = "\n\\par\\smallskip\n".join("\\\\\n".join(p) for p in paras)
    return (r"\begin{shaded}\small\raggedright\setlength{\parindent}{0pt}" + "\n" + body + "\n"
            + r"\end{shaded}")


def convert(md, english=False):
    codes = []

    def keep_code(m):
        codes.append(m.group(1))
        return f"\n\n@@CODE{len(codes) - 1}@@\n\n"
    md = re.sub(r"```\n(.*?)\n```", keep_code, md, flags=re.S)
    blocks = [b.strip() for b in md.split("\n\n") if b.strip()]
    out, pending_table_caption, i = [], None, 0
    while i < len(blocks):
        b = blocks[i]
        if re.fullmatch(r"@@CODE\d+@@", b):
            out.append(code_block(codes[int(b[6:-2])]))
            i += 1
            continue
        if b.startswith(("## ", "### ")) and re.match(r"^#+ [A-Z]\.\d", b):
            level = "section" if b.startswith("## ") else "subsection"
            title = inline(b.split(" ", 1)[1].strip())
            out.append(r"\%s*{%s}" % (level, title) + "\n" + r"\addcontentsline{toc}{%s}{%s}" % (level, title))
            i += 1
            continue
        if b.startswith("# "):
            title = b[2:].strip()
            m = re.match(r"Chapitre \d+ — (.+)", title)
            if m:
                out.append(r"\chapter{" + inline(m.group(1)) + "}")
            else:
                if title == "Abstract":
                    out.append(r"\begin{otherlanguage}{english}")
                    english = True
                out.append(r"\chapter*{" + inline(title) + "}")
                if title in ("Résumé", "Abstract"):
                    # dans la table des matières, sans numéro de page (comme dans le Word)
                    out.append(r"\addtocontents{toc}{\protect\contentsline{chapter}{" + inline(title)
                               + r"}{}{chapter*.\thepage}}")
                else:
                    out.append(r"\addcontentsline{toc}{chapter}{" + inline(title) + "}")
                out.append(r"\markboth{" + inline(title) + "}{" + inline(title) + "}")
        elif b.startswith("### "):
            out.append(r"\subsection{" + inline(strip_num(b[4:])) + "}")
        elif b.strip() in ("## Introduction", "## Conclusion"):
            # introduction et conclusion de chapitre : titre sans numéro, présent dans la table des matières
            t = b.strip()[3:]
            if t == "Conclusion":
                # aucun tableau ni figure du chapitre ne doit flotter après la conclusion
                out.append(r"\FloatBarrier")
            out.append(r"\section*{" + t + "}" + "\n" + r"\addcontentsline{toc}{section}{" + t + "}")
        elif b.startswith("## "):
            out.append(r"\section{" + inline(strip_num(b[3:])) + "}")
        elif b.startswith("!["):
            path = re.match(r"!\[[^\]]*\]\(([^)]+)\)", b).group(1)
            name = os.path.basename(path)
            cap = ""
            if i + 1 < len(blocks) and blocks[i + 1].startswith("*Figure"):
                cap = caption_text(blocks[i + 1])
                i += 1
            out.append("\n".join([r"\begin{figure}[htbp]", r"\centering",
                                  r"\includegraphics[width=\textwidth]{figures/" + name + "}",
                                  r"\caption{" + cap + "}", r"\end{figure}"]))
        elif b.startswith("*Tableau"):
            pending_table_caption = caption_text(b)
        elif b.startswith("|"):
            out.append(table(b, pending_table_caption))
            pending_table_caption = None
        elif b.startswith("> ") and re.search(r"\s\(\d+\.\d+\)$", b.strip()):
            formula, num = re.match(r"^(.*?)\s+(\(\d+\.\d+\))$", b[2:].strip(), re.S).groups()
            out.append(r"\par\medskip\noindent\hspace*{1.25cm}\emph{" + inline(formula) + r"}\hfill" + num
                       + r"\par\medskip")
        elif b.startswith("> "):
            out.append(r"\begin{quote}" + "\n" + inline(" ".join(l[2:] for l in b.splitlines())) + "\n" + r"\end{quote}")
        elif all(l.startswith("- ") for l in b.splitlines()):
            out.append(r"\begin{itemize}" + "\n" + "\n".join(r"\item " + inline(l[2:]) for l in b.splitlines())
                       + "\n" + r"\end{itemize}")
        elif all(re.match(r"^\d+\. ", l) for l in b.splitlines()):
            out.append(r"\begin{enumerate}" + "\n" + "\n".join(r"\item " + inline(re.sub(r"^\d+\. ", "", l))
                                                               for l in b.splitlines()) + "\n" + r"\end{enumerate}")
        else:
            lines = b.splitlines()
            if len(lines) > 1 and all(l.startswith("- ") for l in lines[1:]):
                out.append(inline(lines[0]))
                out.append(r"\begin{itemize}" + "\n" + "\n".join(r"\item " + inline(l[2:]) for l in lines[1:])
                           + "\n" + r"\end{itemize}")
            elif b.startswith("*") and not b.startswith("**") and b.endswith("*"):
                inner = b[1:-1]
                if inner.endswith("**") and inner.count("**") % 2 == 1:
                    inner += "*"
                out.append(r"{\small " + inline(" ".join(inner.splitlines())) + r"\par}")
            else:
                out.append(inline(" ".join(lines)))
        i += 1
    if english:
        out.append(r"\end{otherlanguage}")
    return "\n\n".join(out) + "\n"


def acronymes():
    lines = []
    for raw in open(os.path.join(RAPPORT, "acronymes.md"), encoding="utf-8"):
        if raw.startswith("#") or ":" not in raw:
            continue
        sigle, definition = raw.split(":", 1)
        lines.append(r"\acro{" + escape(sigle.strip()) + "}{" + inline(definition.strip()) + "}")
    lines.sort(key=lambda l: l.lower())
    return "\n".join(lines) + "\n"


def bibliographie():
    out = [r"\begin{thebibliography}{99}",
           r"\markboth{Références bibliographiques}{}"]  # en-tête sans majuscules
    for n, key, body in REFS:
        out.append(r"\bibitem{" + key + "} " + inline(body))
    out.append(r"\end{thebibliography}")
    return "\n".join(out) + "\n"


def main():
    chap = os.path.join(HERE, "chapitres")
    os.makedirs(chap, exist_ok=True)
    for f in glob.glob(os.path.join(chap, "*.tex")):
        os.remove(f)
    for path in sorted(glob.glob(os.path.join(SECTIONS, "*.md"))):
        name = os.path.splitext(os.path.basename(path))[0]
        if name.startswith("90_"):
            continue
        tex = convert(open(path, encoding="utf-8").read())
        open(os.path.join(chap, name + ".tex"), "w", encoding="utf-8").write(tex)
    open(os.path.join(HERE, "acronymes.tex"), "w", encoding="utf-8").write(acronymes())
    open(os.path.join(HERE, "bibliographie.tex"), "w", encoding="utf-8").write(bibliographie())
    for png in glob.glob(os.path.join(RAPPORT, "figures", "*.png")):
        shutil.copy(png, os.path.join(HERE, "figures"))
    print("projet LaTeX écrit dans", HERE)


if __name__ == "__main__":
    main()
