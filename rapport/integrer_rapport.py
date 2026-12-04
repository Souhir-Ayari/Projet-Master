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
SOUTENANCE = "10 décembre 2026"
JURY = {"Président": "Mme Narjes Bellamine Ben Saoud", "Rapporteur": "Mme Fadoua Ouamani"}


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
    # titre définitif : on remplace seulement le segment qui contient le titre
    for p in doc.paragraphs:
        runs = [r for r in p.runs if r.text.strip().startswith(("Nexus Intel", "CARL :"))]
        if runs:
            runs[0].text = TITRE
            break
    else:
        raise SystemExit("[✗] Titre introuvable sur la page de garde.")
    # date de soutenance et jury
    for p in doc.paragraphs:
        if p.text.startswith("Soutenu le"):
            for r in p.runs:
                if "……" in r.text:
                    r.text = r.text.replace("……", SOUTENANCE + " ")
            break
    if doc.tables:
        for row in doc.tables[0].rows:
            label = row.cells[0].text.strip().replace("\xa0", " ").strip()
            name = JURY.get(label.split()[0] if label else "")
            cell = row.cells[-1]
            if name and not cell.text.strip():
                modele = doc.tables[0].rows[-1].cells[-1].paragraphs[0].runs
                run = cell.paragraphs[0].add_run(name)
                if modele:
                    run.font.size = modele[0].font.size
                    run.font.name = modele[0].font.name
    doc.save(cible)


def main(source, out):
    with tempfile.TemporaryDirectory() as tmp:
        garde = os.path.join(tmp, "garde.docx")
        page_de_garde(source, garde)
        build_rapport.main(garde, out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
