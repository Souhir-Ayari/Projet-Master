"""Assemble le mémoire en un seul fichier Word.

Usage : python rapport/build_rapport.py <page_de_garde.docx> <sortie.docx> [--remplir]

La page de garde ENSI est reprise telle quelle (l'étudiante la complète
elle-même) ; avec --remplir, les champs connus sont remplis. Chaque section
(fichiers rapport/sections/NN_*.md, dans l'ordre des noms) est ajoutée à la suite.
Syntaxe reconnue dans les fichiers .md : '# ' titre de chapitre, '## ' et
'### ' sous-titres, paragraphes séparés par une ligne vide, *italique*,
**gras**, `code`, listes '- ' et '1. ', citations '> ', tableaux Markdown,
images ![...](chemin) et légendes '*Tableau …*' / '*Figure …*'.
"""
import copy
import glob
import os
import re
import sys

import docx
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_TAB_ALIGNMENT, WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))

GARDE = {
    "parcours": "Smart Systems & IoT",
    "sujet": "CARL : Recommandation de défenses contre les attaques visant les LLM "
             "par raisonnement à partir de cas et analyse de la propagation des erreurs",
    "auteur": "Souhir AYARI",
    "sigle": "LARIA",
    "encadrant": "Dr Amal TARIFA, Maître Assistante",
}

FONT = "Times New Roman"
NAVY = RGBColor(0, 0, 0)  # tout le texte est en noir
BLACK = NAVY


def set_text(paragraph, text, bold=None, size=None):
    """Remplace le texte d'un paragraphe en gardant le format du premier run."""
    runs = paragraph.runs
    if runs:
        runs[0].text = text
        for r in runs[1:]:
            r.text = ""
        run = runs[0]
    else:
        run = paragraph.add_run(text)
    if bold is not None:
        run.bold = bold
    if size is not None:
        run.font.size = Pt(size)


def fill_cover(doc):
    p = doc.paragraphs
    set_text(p[4], "Parcours : " + GARDE["parcours"])
    set_text(p[7], GARDE["sujet"], bold=True, size=16)
    p[7].alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_text(p[9], GARDE["auteur"])
    set_text(p[12], GARDE["sigle"])
    table = doc.tables[0]
    table.rows[2].cells[2].text = GARDE["encadrant"]
    # Deux paragraphes vides avant « Année universitaire » font déborder la
    # page de garde sur une seconde page : on les retire.
    for para in doc.paragraphs:
        if para.style.name == "Footer" and not para.text.strip():
            para._p.getparent().remove(para._p)
    # Une des deux lignes vides avant « Soutenu le » est retirée pour la même raison.
    paras = doc.paragraphs
    idx = next(i for i, q in enumerate(paras) if q.text.startswith("Soutenu le"))
    if not paras[idx - 1].text.strip():
        paras[idx - 1]._p.getparent().remove(paras[idx - 1]._p)


def set_fonts(rpr_owner):
    """Applique Times New Roman à toutes les familles de caractères d'un style ou d'un run."""
    rpr = rpr_owner.element.get_or_add_rPr() if hasattr(rpr_owner, "element") else rpr_owner._r.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.insert(0, fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(attr), FONT)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if fonts.get(qn(attr)) is not None:
            del fonts.attrib[qn(attr)]


TITRE_SANS_NUMERO = "Titre sans numero"            # niveau 4 de plan : dans la table, sans n° de page
SOUS_TITRE_SANS_NUMERO = "Sous-titre sans numero"  # niveau 5 de plan
TOC_CHAMP = 'TOC \\o "1-5" \\h \\z \\u \\n "4-5"'


def toc_styles(doc):
    """Les entrées sans numéro de page (niveaux 4 et 5) prennent l'aspect des niveaux 1 et 2."""
    for lvl, ref in ((4, 1), (5, 2)):
        try:
            st, model = doc.styles["toc %d" % lvl], doc.styles["toc %d" % ref]
        except KeyError:
            continue
        st.paragraph_format.left_indent = model.paragraph_format.left_indent or Cm(0)
        st.font.bold = model.font.bold


def heading_style(doc, name, size, level, before, after, color=NAVY):
    styles = doc.styles
    try:
        st = styles[name]
    except KeyError:
        st = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    st.base_style = styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = color
    st.font.italic = False
    set_fonts(st)
    pf = st.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.keep_with_next = True
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    ppr = st.element.get_or_add_pPr()
    for old in ppr.findall(qn("w:outlineLvl")):
        ppr.remove(old)
    lvl = OxmlElement("w:outlineLvl")
    lvl.set(qn("w:val"), str(level))
    ppr.append(lvl)
    return st


def get_style(doc, name):
    try:
        return doc.styles[name]
    except KeyError:
        return doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)


def caption_style(doc, name):
    st = get_style(doc, name)
    st.base_style = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(12)
    st.font.italic = False
    st.font.bold = False
    st.font.color.rgb = BLACK
    set_fonts(st)
    pf = st.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.space_before = Pt(6)
    pf.space_after = Pt(10)
    pf.keep_with_next = name == "Legende tableau"  # la légende reste avec son tableau
    return st


def body_style(doc):
    st = get_style(doc, "Corps memoire")
    st.base_style = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(12)
    st.font.color.rgb = BLACK
    set_fonts(st)
    pf = st.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.line_spacing = 1.5
    pf.space_after = Pt(8)
    pf.first_line_indent = Cm(0.75)
    return st


def add_field(paragraph, instr):
    """Insère un champ Word (numéro de page, table des matières...)."""
    run = paragraph.add_run()
    for tag, attr in (("w:fldChar", "begin"), ("w:instrText", None), ("w:fldChar", "separate")):
        el = OxmlElement(tag)
        if attr:
            el.set(qn("w:fldCharType"), attr)
        else:
            el.set(qn("xml:space"), "preserve")
            el.text = instr
        run._r.append(el)
    run2 = paragraph.add_run("Clic droit puis « Mettre à jour le champ »" if "TOC" in instr else "1")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run2._r.append(end)


def add_tc(paragraph, text, ident):
    """Entrée cachée (champ TC) lue par la liste des figures ou des tableaux.

    TOC \\f t / TOC \\f f fonctionne quelle que soit la langue de Word, contrairement
    à TOC \\t qui dépend du séparateur de liste régional (« , » ou « ; »).
    """
    clean = text.replace("*", "").replace('"', "'")
    run = paragraph.add_run()
    for tag, attr in (("w:fldChar", "begin"), ("w:instrText", None), ("w:fldChar", "end")):
        el = OxmlElement(tag)
        if attr:
            el.set(qn("w:fldCharType"), attr)
        else:
            el.set(qn("xml:space"), "preserve")
            el.text = f' TC "{clean}" \\f {ident} \\l 1 '
        run._r.append(el)


def new_report_section(doc):
    """Ouvre la section du rapport sans créer de page vide après la page de garde.

    Les propriétés de la page de garde (en-tête avec logos, pied avec l'année)
    sont rattachées à son dernier paragraphe ; la section finale du document
    reçoit un en-tête vide et la numérotation des pages.
    """
    body = doc.element.body
    final = body.sectPr
    cover = copy.deepcopy(final)
    last_p = [el for el in body.iterchildren() if el.tag == qn("w:p")][-1]
    last_p.get_or_add_pPr().append(cover)
    for ref in final.findall(qn("w:headerReference")) + final.findall(qn("w:footerReference")):
        final.remove(ref)
    sec = doc.sections[-1]
    sec.start_type = WD_SECTION.NEW_PAGE
    for m in ("left_margin", "right_margin"):
        setattr(sec, m, Cm(2.5))
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False
    for part in (sec.header, sec.footer):
        for para in part.paragraphs:
            for r in para.runs:
                r.text = ""
        for tbl in list(part.tables):
            tbl._element.getparent().remove(tbl._element)
    return sec


def set_header(sec, title):
    """En-tête de page : titre de la partie, à droite, en italique, avec un filet en dessous."""
    hp = sec.header.paragraphs[0] if sec.header.paragraphs else sec.header.add_paragraph()
    for r in hp.runs:
        r.text = ""
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = hp.add_run(title)
    run.italic = True
    run.font.size = Pt(10)
    run.font.name = FONT
    run.font.color.rgb = BLACK
    ppr = hp._p.get_or_add_pPr()
    for old in ppr.findall(qn("w:pBdr")):
        ppr.remove(old)
    bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", "4"), ("w:space", "1"), ("w:color", "000000")):
        bottom.set(qn(k), v)
    bdr.append(bottom)
    ppr.append(bdr)


def start_section(doc, numbered, restart=False):
    """Nouvelle section sur une nouvelle page, avec ou sans numéro de page en pied."""
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    for part in (sec.header, sec.footer):
        part.is_linked_to_previous = False
        for para in part.paragraphs:
            for r in para.runs:
                r.text = ""
    if numbered:
        fp = sec.footer.paragraphs[0] if sec.footer.paragraphs else sec.footer.add_paragraph()
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_field(fp, "PAGE")
        for r in fp.runs:
            r.font.name, r.font.size = FONT, Pt(12)
    if not restart:
        # une nouvelle section hérite du « commencer à 1 » de la précédente : on le retire
        pg = sec._sectPr.find(qn("w:pgNumType"))
        if pg is not None and pg.get(qn("w:start")) is not None:
            del pg.attrib[qn("w:start")]
    if restart:
        sectpr = sec._sectPr
        pg = sectpr.find(qn("w:pgNumType"))
        if pg is None:
            pg = OxmlElement("w:pgNumType")
            sectpr.append(pg)
        pg.set(qn("w:start"), "1")
    return sec


INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")


SUBSCRIPT = re.compile(r"(?<=[A-Za-zα-ωℓ)])_([A-Za-zÀ-ÿ0-9ℓ]+)")


def _runs(paragraph, text, sub_ok=True):
    """Ajoute le texte ; dans les notations, « x_y » est rendu avec y en indice (τ_s, R_q…)."""
    if not sub_ok:
        return [paragraph.add_run(text)]
    runs, pos = [], 0
    for m in SUBSCRIPT.finditer(text):
        if m.start() > pos:
            runs.append(paragraph.add_run(text[pos:m.start()]))
        r = paragraph.add_run(m.group(1))
        r.font.subscript = True
        runs.append(r)
        pos = m.end()
    if pos < len(text):
        runs.append(paragraph.add_run(text[pos:]))
    return runs


def add_inline(paragraph, text, italic=False, size=None):
    for piece in INLINE.split(text):
        if not piece:
            continue
        if piece.startswith("**") and piece.endswith("**") and len(piece) > 4:
            runs = _runs(paragraph, piece[2:-2])
            for run in runs:
                run.bold = True
                run.italic = italic or None
        elif piece.startswith("*") and piece.endswith("*") and len(piece) > 2:
            runs = _runs(paragraph, piece[1:-1])
            for run in runs:
                run.italic = not italic
        elif piece.startswith("`") and piece.endswith("`"):
            runs = _runs(paragraph, piece[1:-1], sub_ok=False)   # code : pas d'indice
            for run in runs:
                run.italic = italic or None
        else:
            runs = _runs(paragraph, piece)
            for run in runs:
                run.italic = italic or None
        for run in runs:
            if size:
                run.font.size = Pt(size)
            run.font.name = FONT


def strip_outer_italic(text):
    """« *texte avec **gras*** » → (« texte avec **gras** », True)."""
    if text.startswith("*") and not text.startswith("**") and text.endswith("*"):
        inner = text[1:-1]
        if inner.endswith("**") and inner.count("**") % 2 == 1:
            inner = inner + "*"
        return inner, True
    return text, False


def set_cell_shading(cell, hex_color):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcpr.append(shd)


def column_widths(cells, ncol, total=16.0):
    """Largeurs des colonnes, sur 16 cm au total.

    Chaque colonne reçoit au moins la place de son mot le plus long (pour qu'aucun mot,
    ni aucun identifiant ATLAS, ne soit coupé), puis la place restante est répartie
    selon la longueur moyenne du contenu : les colonnes de texte long sont plus larges."""
    import math
    mins, weights = [], []
    for j in range(ncol):
        col = [r[j].replace("*", "") for r in cells if j < len(r)]
        longest = max((len(w) for c in col for w in re.split(r"[\s/]+", c) if w), default=4)
        mins.append(min(4.0, 0.45 + 0.23 * longest))
        body = [len(r[j].replace("*", "")) for r in cells[1:] if j < len(r)] or [1]
        weights.append(math.sqrt(max(sum(body) / len(body), 1)))
    if sum(mins) >= total:  # trop de colonnes : on réduit tous les minimums
        return [Cm(m * total / sum(mins)) for m in mins]
    widths = [total * w / sum(weights) for w in weights]
    for _ in range(ncol):
        fixed = [j for j in range(ncol) if widths[j] <= mins[j]]
        free = [j for j in range(ncol) if j not in fixed]
        if not free:
            break
        rest = total - sum(mins[j] for j in fixed)
        wsum = sum(weights[j] for j in free)
        new = [mins[j] if j in fixed else rest * weights[j] / wsum for j in range(ncol)]
        if new == widths:
            break
        widths = new
    return [Cm(w) for w in widths]


def add_table(doc, block, annex=False):
    rows = [r.strip() for r in block.splitlines() if r.strip().startswith("|")]
    rows = [r for r in rows if not re.match(r"^\|[\s:|-]+\|$", r)]
    cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
    ncol = max(len(r) for r in cells)
    size = 11  # tous les tableaux : Times New Roman 11, sans italique sauf termes anglais
    table = doc.add_table(rows=0, cols=ncol)
    table.style = doc.styles["Table Grid"]
    table.alignment = 1
    long_table = annex
    widths = column_widths(cells, ncol)
    table.autofit = False
    for j, col in enumerate(table.columns):
        col.width = widths[j]  # grille du tableau (lue par Word et LibreOffice)
    for i, row in enumerate(cells):
        new_row = table.add_row()
        new_row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))  # une ligne ne se coupe pas
        if i == 0:
            new_row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))  # en-tête répété
        tr = new_row.cells
        for j in range(ncol):
            tr[j].width = widths[j]
            text = row[j] if j < len(row) else ""
            para = tr[j].paragraphs[0]
            para.paragraph_format.space_after = Pt(0)
            para.paragraph_format.first_line_indent = Cm(0)
            para.paragraph_format.keep_together = True
            # le tableau reste sur une page, sauf les longs tableaux d'annexe (sans légende),
            # qui peuvent se poursuivre sur la page suivante avec l'en-tête répété
            para.paragraph_format.keep_with_next = (i < len(cells) - 1) and (i == 0 or not long_table)
            if i == 0:
                run = para.add_run(text.replace("**", ""))
                run.bold = True
                run.font.size = Pt(size)
                run.font.name = FONT
                set_cell_shading(tr[j], "DCE6F0")
            else:
                add_inline(para, text, size=size)

    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_markdown(doc, path, body, first):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    codes = []  # blocs ``` (prompts en annexe) : rendus ligne par ligne, sans mise en forme Markdown

    def keep_code(m):
        codes.append(m.group(1))
        return f"\n\n@@CODE{len(codes) - 1}@@\n\n"
    text = re.sub(r"```\n(.*?)\n```", keep_code, text, flags=re.S)
    blocks = [b.strip() for b in text.split("\n\n") if b.strip()]
    base = os.path.dirname(path)
    # résumé et abstract : pages numérotées, mais titres sans numéro de page dans la table des matières
    hors_numerotation = os.path.basename(path)[:2] == "00"
    for block in blocks:
        if re.fullmatch(r"@@CODE\d+@@", block):
            box = doc.add_table(rows=1, cols=1)
            box.style = doc.styles["Table Grid"]
            cell = box.rows[0].cells[0]
            cell.width = Cm(16)
            set_cell_shading(cell, "F2F2F2")
            first_line = True
            for line in codes[int(block[6:-2])].splitlines():
                p = cell.paragraphs[0] if first_line else cell.add_paragraph()
                first_line = False
                p.style = doc.styles[body] if isinstance(body, str) else body
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.left_indent = Cm(0.1 + 0.2 * (len(line) - len(line.lstrip())))
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                run = p.add_run(line.strip() or " ")
                run.font.size = Pt(10)
                run.font.name = FONT
            doc.add_paragraph(style=body).paragraph_format.space_after = Pt(0)
            continue
        if block.startswith("# "):
            title = block[2:].strip()
            # chaque partie (résumé, abstract, chapitres, conclusion, références, annexes) est une
            # section : son en-tête affiche le titre de la partie, la numérotation continue
            sec = start_section(doc, numbered=True, restart=(title == "Résumé"))
            set_header(sec, title)
            saut = False
            first = False
            # pages non numérotées : titre repris dans la table des matières, mais sans numéro de page
            h = doc.add_paragraph(title, style=TITRE_SANS_NUMERO if hors_numerotation else "Heading 1")
            # nouvelle page portée par le titre lui-même : jamais de page blanche entre deux chapitres
            h.paragraph_format.page_break_before = saut
        elif block.startswith("### "):
            doc.add_paragraph(block[4:].strip(), style="Heading 3")
        elif block.startswith("## "):
            doc.add_paragraph(block[3:].strip(), style=SOUS_TITRE_SANS_NUMERO if hors_numerotation else "Heading 2")
        elif block.startswith("!["):
            m = re.match(r"!\[[^\]]*\]\(([^)]+)\)", block)
            img = os.path.normpath(os.path.join(base, m.group(1)))
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run().add_picture(img, width=Cm(15.5))
        elif re.match(r"^\*(Tableau|Figure) \d", block):
            style = "Legende tableau" if block.startswith("*Tableau") else "Legende figure"
            p = doc.add_paragraph(style=style)
            caption = block[1:-1] if block.endswith("*") else block[1:]
            add_inline(p, caption)
            add_tc(p, caption, "t" if style == "Legende tableau" else "f")
        elif block.startswith("|"):
            add_table(doc, block, annex=os.path.basename(path).startswith("95_"))
        elif block.startswith("> ") and re.search(r"\s\(\d+\.\d+\)$", block.strip()):
            # équation numérotée : formule en retrait, numéro aligné à droite
            formula, num = re.match(r"^(.*?)\s+(\(\d+\.\d+\))$", block[2:].strip(), re.S).groups()
            p = doc.add_paragraph(style=body)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.left_indent = Cm(1.25)
            p.paragraph_format.tab_stops.add_tab_stop(Cm(16), WD_TAB_ALIGNMENT.RIGHT)
            add_inline(p, formula, italic=True)
            r = p.add_run("\t" + num)
            r.font.name = FONT
        elif block.startswith("> "):
            p = doc.add_paragraph(style=body)
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.left_indent = Cm(1.25)
            p.paragraph_format.right_indent = Cm(1.25)
            add_inline(p, " ".join(l[2:].strip() for l in block.splitlines()), italic=True)
        elif all(line.startswith("- ") for line in block.splitlines()):
            for line in block.splitlines():
                p = doc.add_paragraph(style=body)
                p.paragraph_format.first_line_indent = Cm(-0.5)
                p.paragraph_format.left_indent = Cm(1.25)
                p.paragraph_format.space_after = Pt(4)
                add_inline(p, "•  " + line[2:].strip())
        elif all(re.match(r"^\d+\. ", line) for line in block.splitlines()):
            for line in block.splitlines():
                p = doc.add_paragraph(style=body)
                p.paragraph_format.first_line_indent = Cm(-0.6)
                p.paragraph_format.left_indent = Cm(1.25)
                p.paragraph_format.space_after = Pt(4)
                add_inline(p, line.strip())
        elif re.match(r"^\[\d+\] ", block):
            p = doc.add_paragraph(style=body)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Cm(-1)
            p.paragraph_format.left_indent = Cm(1)
            p.paragraph_format.line_spacing = 1.15
            add_inline(p, " ".join(block.splitlines()))
        else:
            # un paragraphe peut contenir une liste qui suit une phrase d'introduction
            lines = block.splitlines()
            if len(lines) > 1 and all(l.startswith("- ") for l in lines[1:]):
                p = doc.add_paragraph(style=body)
                add_inline(p, lines[0])
                for line in lines[1:]:
                    q = doc.add_paragraph(style=body)
                    q.paragraph_format.first_line_indent = Cm(-0.5)
                    q.paragraph_format.left_indent = Cm(1.25)
                    q.paragraph_format.space_after = Pt(4)
                    add_inline(q, "•  " + line[2:].strip())
                continue
            text, italic = strip_outer_italic(" ".join(lines))
            p = doc.add_paragraph(style=body)
            if italic:
                # note sous un tableau : droite, taille 11, seuls les termes anglais restent en italique
                p.paragraph_format.first_line_indent = Cm(0)
                add_inline(p, text, size=11)
            else:
                add_inline(p, text)
    return first


def liminaire(doc, body, titre, champ):
    """Page liminaire générée par Word (table des matières, des figures, des tableaux)."""
    p = doc.add_paragraph(titre, style="Unnumbered heading")
    add_field(doc.add_paragraph(style=body), champ)
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    return p


def acronymes(doc, body):
    """Liste des acronymes, lue dans rapport/acronymes.md (lignes « SIGLE : définition »)."""
    doc.add_paragraph("Liste des acronymes", style="Unnumbered heading")
    path = os.path.join(HERE, "acronymes.md")
    with open(path, encoding="utf-8") as f:
        rows = [line.split(":", 1) for line in f if ":" in line and not line.startswith("#")]
    rows.sort(key=lambda r: r[0].strip().lower())
    for sigle, definition in rows:
        # une ligne de texte par sigle : « SIGLE : définition », avec retrait suspendu
        p = doc.add_paragraph(style=body)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Cm(-1.5)
        p.paragraph_format.left_indent = Cm(1.5)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(sigle.strip())
        r.bold = True
        p.add_run(" : ")
        add_inline(p, definition.strip())
        for run in p.runs:
            run.font.name, run.font.size = FONT, Pt(12)


def main(garde, out, remplir=False):
    doc = docx.Document(garde)
    if remplir:
        fill_cover(doc)
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(12)
    normal.font.color.rgb = BLACK
    set_fonts(normal)
    # Titres : styles Word intégrés (Titre 1, Titre 2, Titre 3)
    heading_style(doc, "Heading 1", 16, 0, 0, 18)
    heading_style(doc, "Heading 2", 14, 1, 14, 8)
    heading_style(doc, "Heading 3", 12, 2, 10, 6)
    heading_style(doc, TITRE_SANS_NUMERO, 16, 3, 0, 18)
    heading_style(doc, SOUS_TITRE_SANS_NUMERO, 14, 4, 14, 8)
    toc_styles(doc)
    unnumbered = heading_style(doc, "Unnumbered heading", 16, 9, 0, 18)
    unnumbered.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_style(doc, "Legende tableau")
    caption_style(doc, "Legende figure")
    body = body_style(doc)

    new_report_section(doc)
    liminaire(doc, body, "Table des matières", TOC_CHAMP)
    liminaire(doc, body, "Liste des figures", 'TOC \\h \\z \\f f')
    liminaire(doc, body, "Liste des tableaux", 'TOC \\h \\z \\f t')
    acronymes(doc, body)

    first = False  # le résumé (premier fichier) commence sur une nouvelle page
    for path in sorted(glob.glob(os.path.join(HERE, "sections", "*.md"))):
        first = add_markdown(doc, path, body, first)
    settings = doc.settings.element
    upd = OxmlElement("w:updateFields")
    upd.set(qn("w:val"), "true")
    settings.append(upd)
    doc.save(out)
    print("écrit :", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], remplir="--remplir" in sys.argv[3:])
