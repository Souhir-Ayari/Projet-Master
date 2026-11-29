"""
exemples_recommandations.py
-----------------------------
Extrait, en LECTURE SEULE, des exemples de recommandations acceptées et rejetées
à partir des résultats déjà produits par run_remediation.py (fichiers
remediation_<requête>.json), pour l'annexe du mémoire.

Aucun fichier existant n'est modifié ; le seul fichier écrit est
<dossier>/exemples_recommandations.md (créé ou remplacé).

Usage :
    python exemples_recommandations.py --dir results/rq3_raw
    python exemples_recommandations.py --dir results/rq3_raw --verifier labels --n 4
"""

import argparse
import glob
import json
import os


def rows_for(path, verifier):
    with open(path, encoding="utf-8") as f:
        record = json.load(f)
    query = record.get("query", {})
    runs = record.get("runs", {})
    key = next((k for k in runs if k.startswith("retrieval_loop") and (k.endswith("|" + verifier) or k == "retrieval_loop" and verifier == "lexical")), None)
    if key is None:
        return [], []
    run = runs[key]
    accepted = [r for r in run.get("final_plan", []) if r.get("traceable")]
    rejected = [r for r in (run.get("proposed") or []) + (run.get("revised") or []) if not r.get("traceable")]
    name = query.get("name", os.path.basename(path))
    return [(name, r) for r in accepted], [(name, r) for r in rejected]


def cell(text):
    return " ".join(str(text or "—").split()).replace("|", "/")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dir", required=True, help="dossier des résultats de run_remediation.py")
    p.add_argument("--verifier", default="labels")
    p.add_argument("--n", type=int, default=4)
    args = p.parse_args()

    files = sorted(glob.glob(os.path.join(args.dir, "remediation_*.json")))
    if not files:
        raise SystemExit(f"[✗] Aucun fichier remediation_*.json dans {args.dir}")
    acc, rej = [], []
    for f in files:
        a, r = rows_for(f, args.verifier)
        acc += a
        rej += r
    print(f"{len(files)} requêtes ; {len(acc)} recommandations acceptées, {len(rej)} rejets (vérificateur {args.verifier})")

    lines = ["## Recommandations acceptées", "",
             "| Requête | Recommandation | Cas cité | Maillon | Citation inférée | Similarité défense / maillon |",
             "|---|---|---|---|---|---|"]
    for name, r in acc[: args.n]:
        lines.append(f"| {cell(name)} | {cell(r.get('action'))} | {cell(r.get('cited_cases'))} | {cell(r.get('broken_link'))} "
                     f"| {'oui' if r.get('citation_inferred') else 'non'} | {r.get('semantic_support')} / {r.get('link_similarity')} |")
    lines += ["", "## Recommandations rejetées", "",
              "| Requête | Recommandation | Cas cité | Raison du rejet |", "|---|---|---|---|"]
    for name, r in rej[: args.n]:
        lines.append(f"| {cell(name)} | {cell(r.get('action'))} | {cell(r.get('cited_cases'))} | {cell(r.get('reason'))} |")
    out = os.path.join(args.dir, "exemples_recommandations.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"[✓] {out}")


if __name__ == "__main__":
    main()
