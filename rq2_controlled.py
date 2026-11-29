"""
rq2_controlled.py
-------------------
Expérience contrôlée de la RQ2 (demandée par l'encadrante, 2e relecture) :
sépare l'effet des deux corrections de la relecture sur la récupération.

  A  base automatique : 119 cas, techniques du pipeline
  B  identifiants corrigés seulement : 119 cas, techniques de la relecture
     (les cas « garder = n » n'ont pas de technique correcte : ils gardent
     celle du pipeline)
  C  cas non pertinents retirés seulement : cas « garder = n » retirés,
     techniques du pipeline
  D  base révisée : cas retirés ET techniques corrigées (= base curée)

Tout le reste est identique entre A, B, C et D : mêmes vecteurs d'attaque
(le résumé d'attaque n'est jamais modifié par la relecture), mêmes requêtes,
mêmes embeddings de requêtes, même règle de pertinence. La pertinence d'un
cas retrouvé est TOUJOURS jugée sur la technique correcte de la relecture
(un cas retiré n'est jamais pertinent), et l'ensemble des requêtes couvertes
est le même pour les quatre bases. Seules changent les techniques utilisées
par le filtre / le bonus, et la présence des cas retirés.

SÉCURITÉ — ce script ne modifie AUCUN fichier existant :
  - la table, les .npz, le CSV de relecture et les requêtes sont seulement lus ;
  - les quatre bases sont construites en mémoire ;
  - la seule écriture est un nouveau fichier horodaté dans --output-dir
    (par défaut results/rq2_controlled/), qui n'écrase jamais un fichier.

Contrôle de reproduction : A (filtre par technique) doit redonner le Hit@1
publié de 0,571 et D 1,000. Le script l'indique ; si ce n'est pas le cas,
les résultats ne doivent pas être utilisés tels quels.

Usage (Ollama lancé, `ollama pull nomic-embed-text` fait) :
    python rq2_controlled.py --table results/knowledge_table_llm_raw.jsonl \
        --review results/review_knowledge_table_llm.csv
"""

import argparse
import json
import os
import time

from config import RETRIEVAL_CATEGORY_BONUS
from jsonl_utils import save_run_json
from knowledge_table import embed_text, load_table, vector_paths_for
from retrieval import VectorStoreError, check_vector_store, score_cases
from review_cases import NONE_LABEL, _flag, gold_labels, read_review
from vector_store import cosine_similarities, load_vectors

BASES = {
    "A": "base automatique",
    "B": "identifiants corrigés seulement",
    "C": "cas non pertinents retirés seulement",
    "D": "base révisée (les deux corrections)",
}
PUBLISHED_HIT1 = {"A": 0.571, "D": 1.000}  # filtre par technique, article ICAART
THETAS = (0.60, 0.75)


def build_bases(table: list[dict], review_rows: list[dict]) -> tuple[dict, set]:
    """Quatre tables en mémoire (copies : la table lue n'est jamais modifiée)."""
    by_id = {r["record_id"]: r for r in review_rows}
    removed = {rid for rid, r in by_id.items() if not _flag(r["garder"])}
    gold = gold_labels(review_rows)

    def corrected(rec):
        rid = rec["record_id"]
        if rid not in gold:  # cas retiré : pas de technique correcte connue
            return rec.get("category")
        return gold[rid]

    bases = {
        "A": [dict(r) for r in table],
        "B": [{**r, "category": corrected(r)} for r in table],
        "C": [dict(r) for r in table if r["record_id"] not in removed],
        "D": [{**r, "category": corrected(r)} for r in table if r["record_id"] not in removed],
    }
    return bases, removed


def rank_metrics(ranked, expected, gold):
    relevant = [gold.get(c["record_id"]) in expected for c in ranked]
    rr = next((1.0 / k for k, ok in enumerate(relevant, 1) if ok), 0.0)
    return int(bool(relevant) and relevant[0]), int(any(relevant[:3])), rr


def balanced_accuracy(theta, items):
    pos = [c for c, cov in items if cov]
    neg = [c for c, cov in items if not cov]
    tpr = sum(c >= theta for c in pos) / len(pos) if pos else 0.0
    tnr = sum(c < theta for c in neg) / len(neg) if neg else 0.0
    return (tpr + tnr) / 2


def main():
    p = argparse.ArgumentParser(description="RQ2 : expérience contrôlée A/B/C/D (lecture seule).")
    p.add_argument("--table", required=True, help="table AUTOMATIQUE (119 cas), ex. results/knowledge_table_llm_raw.jsonl")
    p.add_argument("--review", required=True, help="CSV de relecture, ex. results/review_knowledge_table_llm.csv")
    p.add_argument("--queries", default="data/eval_queries.json")
    p.add_argument("--output-dir", default="results/rq2_controlled")
    args = p.parse_args()

    # --- lecture et contrôles (aucune écriture) ---------------------------
    table = load_table(args.table)
    if not table:
        raise SystemExit(f"[✗] Table vide ou absente : {args.table}")
    if any("review" in r for r in table):
        raise SystemExit(
            f"[✗] {args.table} est la table DÉJÀ corrigée (champ 'review').\n"
            "    Il faut la table automatique : results/knowledge_table_llm_raw.jsonl,\n"
            "    ou results/knowledge_table_llm.jsonl.before_review (sauvegarde faite par apply).")
    attack_npz, _ = vector_paths_for(args.table)
    if args.table.endswith(".before_review"):
        attack_npz = os.path.splitext(args.table[: -len(".before_review")])[0]
        attack_npz = vector_paths_for(attack_npz + ".jsonl")[0] + ".before_review"
    try:
        check_vector_store(table, attack_npz)
    except VectorStoreError as e:
        raise SystemExit(f"[✗] {e}")
    _, review_rows = read_review(args.review)
    review_ids = {r["record_id"] for r in review_rows}
    missing = [r["record_id"] for r in table if r["record_id"] not in review_ids]
    if missing:
        raise SystemExit(f"[✗] {len(missing)} cas de la table absents de la relecture : "
                         "ce n'est pas la table qui a été relue.")

    ids, matrix = load_vectors(attack_npz)
    gold = gold_labels(review_rows)
    bases, removed = build_bases(table, review_rows)
    gold_categories = {c for c in gold.values() if c}
    print(f"Table : {args.table} — {len(table)} cas ; {len(removed)} cas « garder = n » ; "
          f"{sum(1 for r in table if r['record_id'] in gold and gold[r['record_id']] != r.get('category'))} "
          f"techniques corrigées")
    for k, b in bases.items():
        print(f"   base {k} ({BASES[k]}) : {len(b)} cas")

    with open(args.queries, encoding="utf-8") as f:
        queries = json.load(f)["queries"]
    print(f"\nEmbeddings des {len(queries)} requêtes via Ollama...")
    for q in queries:
        q["sims"] = cosine_similarities(embed_text(q["attack_summary"]), matrix)
        q["covered"] = bool(set(q["expected"]) & gold_categories)  # identique pour A, B, C, D
    covered = [q for q in queries if q["covered"]]
    n = len(covered)

    # --- récupération -----------------------------------------------------
    configs = [("filtre par technique", RETRIEVAL_CATEGORY_BONUS, True),
               ("bonus α = 0,05", 0.05, False), ("sans technique (α = 0)", 0.0, False)]
    results, per_query = {}, {}
    for k, base in bases.items():
        rec_by_id = {r["record_id"]: r for r in base}
        results[k] = {}
        for label, alpha, filt in configs:
            h1 = h3 = rr = 0.0
            for q in covered:
                ranked = score_cases(q["sims"], ids, rec_by_id, q["category"],
                                     category_bonus=alpha, category_filter=filt, top_k=len(base))
                a, b, c = rank_metrics(ranked, set(q["expected"]), gold)
                h1, h3, rr = h1 + a, h3 + b, rr + c
                if filt:
                    per_query.setdefault(q["name"], {})[k] = {
                        "hit@1": a, "hit@3": b,
                        "top3": [(x["record_id"][:8], x.get("category"), gold.get(x["record_id"], "retiré"),
                                  x["similarity_score"]) for x in ranked[:3]]}
            results[k][label] = {"hit@1": round(h1 / n, 3), "hit@3": round(h3 / n, 3), "mrr": round(rr / n, 3),
                                 "hit@1_count": int(h1), "n": n}

    # --- couverture (θ) : cosinus brut du meilleur cas, sans technique ----
    theta = {}
    for k, base in bases.items():
        keep = {r["record_id"] for r in base}
        mask = [i for i, rid in enumerate(ids) if rid in keep]
        items = [(float(max(q["sims"][mask])), q["covered"]) for q in queries]
        theta[k] = {f"{t:.2f}": round(balanced_accuracy(t, items), 3) for t in THETAS}

    # --- affichage --------------------------------------------------------
    print(f"\nRécupération — {n} requêtes couvertes (pertinence jugée sur la relecture)")
    for label, *_ in configs:
        print(f"\n  {label}")
        print(f"  {'base':4} {'Hit@1':>12} {'Hit@3':>7} {'MRR':>7}")
        for k in bases:
            r = results[k][label]
            print(f"  {k:4} {r['hit@1']:>6.3f} ({r['hit@1_count']:>2}/{n}) {r['hit@3']:>7.3f} {r['mrr']:>7.3f}")
    print("\nDétection hors corpus (exactitude équilibrée, cosinus brut)")
    for k in bases:
        print(f"  {k} : " + "  ".join(f"θ = {t} → {v:.3f}" for t, v in theta[k].items()))

    main_cfg = "filtre par technique"
    print("\nContrôle de reproduction (filtre par technique) :")
    ok = True
    for k, val in PUBLISHED_HIT1.items():
        got = results[k][main_cfg]["hit@1"]
        same = abs(got - val) < 0.0015
        ok &= same
        print(f"  {k} : obtenu {got:.3f}, publié {val:.3f} → {'✓ identique' if same else '✗ DIFFÉRENT'}")
    if not ok:
        print("  [⚠] Les valeurs publiées ne sont pas reproduites : vérifier la table et la relecture\n"
              "      utilisées avant d'exploiter ce résultat (rien n'a été modifié).")

    a, b, c, d = (results[x][main_cfg]["hit@1"] for x in "ABCD")
    print(f"\nEffets sur le Hit@1 (filtre) : correction des identifiants {b - a:+.3f} ; "
          f"retrait des cas {c - a:+.3f} ; les deux {d - a:+.3f}")

    payload = {
        "run": {"script": "rq2_controlled.py", "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "table": args.table, "review": args.review, "queries": args.queries,
                "n_cases": len(table), "n_removed": len(removed), "n_covered_queries": n,
                "reproduces_published": ok},
        "bases": {k: {"description": BASES[k], "n_cases": len(v)} for k, v in bases.items()},
        "retrieval": results, "theta_balanced_accuracy": theta, "per_query_filter": per_query,
    }
    path = save_run_json(payload, args.output_dir, "rq2_controlled")
    print(f"\n[✓] Résultats écrits dans {path} (aucun autre fichier modifié)")


if __name__ == "__main__":
    main()
