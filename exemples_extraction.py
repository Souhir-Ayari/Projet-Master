"""
exemples_extraction.py
------------------------
Extrait, en LECTURE SEULE, des exemples d'entités correctement extraites,
d'erreurs (faux positifs) et d'omissions (faux négatifs) à partir d'un résultat
déjà produit par main.py, pour la section 4.3 du mémoire. Ajoute, s'il est
fourni, le contenu de l'audit manuel des faux positifs.

Les correspondances sont calculées exactement comme dans evaluator.evaluate
(dédoublonnage, appariement glouton, similarité de chaînes >= 0,85).

Aucun fichier existant n'est modifié ; le seul fichier écrit est
<dossier du résultat>/exemples_extraction.md (créé ou remplacé).

Usage :
    python exemples_extraction.py --case results/rq1_prompt_injection/case1_gliner.json \
        --ground-truth ground_truth_prompt_injection.json \
        --audit results/rq1_prompt_injection/audit_fp_topic.csv
"""

import argparse
import json
import os

from audit_false_positives import read_csv_rows
from evaluator import _dedupe_by_text, greedy_match, strict_matcher


def cell(text):
    return " ".join(str(text or "—").split()).replace("|", "/")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--case", required=True, help="résultat de main.py, ex. results/rq1_prompt_injection/case1_gliner.json")
    p.add_argument("--ground-truth", required=True)
    p.add_argument("--audit", default=None, help="CSV de l'audit des faux positifs (facultatif)")
    args = p.parse_args()

    with open(args.case, encoding="utf-8") as f:
        case = json.load(f)
    with open(args.ground_truth, encoding="utf-8") as f:
        gt = json.load(f)["entities"]
    preds = _dedupe_by_text(case["entities"])
    pred_ok, gt_ok = greedy_match(preds, gt, strict_matcher(True))
    tp = [e for e, ok in zip(preds, pred_ok) if ok]
    fp = [e for e, ok in zip(preds, pred_ok) if not ok]
    fn = [e for e, ok in zip(gt, gt_ok) if not ok]
    print(f"{case.get('method', '?')} : {len(preds)} prédictions, {len(tp)} VP, {len(fp)} FP, {len(fn)} FN")

    lines = [f"# Exemples d'extraction — {case.get('method', '?')}", "",
             f"{len(preds)} prédictions, {len(tp)} vrais positifs, {len(fp)} faux positifs, "
             f"{len(fn)} entités annotées non retrouvées.", ""]
    for title, items in (("Entités correctement extraites (vrais positifs)", tp),
                         ("Entités extraites absentes de l'annotation (faux positifs)", fp),
                         ("Entités annotées non retrouvées (faux négatifs)", fn)):
        lines += [f"## {title}", "", "| Entité | Étiquette |", "|---|---|"]
        lines += [f"| {cell(e.get('text'))} | {cell(e.get('label'))} |" for e in items]
        lines.append("")
    if args.audit and os.path.exists(args.audit):
        rows = read_csv_rows(args.audit)
        lines += ["## Audit manuel des faux positifs", "",
                  "| Entité | Étiquette | Valide | Raison |", "|---|---|---|---|"]
        lines += [f"| {cell(r.get('entite'))} | {cell(r.get('label'))} | {cell(r.get('valide'))} | {cell(r.get('raison'))} |"
                  for r in rows]
        lines.append("")
    out = os.path.join(os.path.dirname(args.case) or ".", "exemples_extraction.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[✓] {out}")


if __name__ == "__main__":
    main()
