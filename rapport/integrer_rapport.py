"""Intègre le contenu à jour du mémoire dans le fichier Word de l'étudiante.

Garde la page de garde de ce fichier (mise en page, logos, en-tête, pied de page,
styles), y met le titre définitif, puis reconstruit tout le reste à partir de
rapport/sections/*.md avec build_rapport.py.

Usage : python3.13 rapport/integrer_rapport.py Rapport_Memoire_CARL_1.docx Rapport_Memoire_CARL_final.docx
"""
import copy
import os
import sys
import tempfile

import docx
from docx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_rapport  # noqa: E402

TITRE = build_rapport.GARDE["sujet"]


def page_de_garde(source, cible):
    doc = docx.Document(source)
    body = doc.element.body
    kids = list(body)
    # fin de la page de garde : premier paragraphe qui porte un saut de section
    fin = next(i for i, k in enumerate(kids)
               if k.tag == qn("w:p") and k.find(qn("w:pPr") + "/" + qn("w:sectPr")) is not None)
    sect = kids[fin].find(qn("w:pPr") + "/" + qn("w:sectPr"))
    sect.getparent().remove(sect)
    for k in kids[fin + 1:]:
        body.remove(k)
    body.append(copy.deepcopy(sect))
    # titre définitif, en gardant la mise en forme du premier segment
    for p in doc.paragraphs:
        if p.text.strip().startswith("Nexus Intel") or p.text.strip().startswith("CARL :"):
            p.runs[0].text = TITRE
            for r in p.runs[1:]:
                r.text = ""
            break
    else:
        raise SystemExit("[✗] Titre introuvable sur la page de garde.")
    doc.save(cible)


def main(source, out):
    with tempfile.TemporaryDirectory() as tmp:
        garde = os.path.join(tmp, "garde.docx")
        page_de_garde(source, garde)
        build_rapport.main(garde, out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
