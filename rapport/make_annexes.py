"""Génère rapport/sections/95_annexes.md à partir du code du dépôt.

Les prompts sont recopiés tels quels depuis config.py, remediation.py et causal.py
(import des modules, sans appel au modèle), pour que l'annexe reste fidèle au code.
Usage : python3 rapport/make_annexes.py
"""
import ast
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def _load():
    """Importe les modules du dépôt pour obtenir les prompts tels qu'ils sont envoyés
    (certains sont assemblés à l'import, par exemple avec le format de sortie JSON)."""
    import sys
    sys.path.insert(0, ROOT)
    import causal
    import config
    import remediation
    return config, remediation, causal


_config, _remed, _causal = _load()
CONFIG, REMED, CAUSAL = vars(_config), vars(_remed), vars(_causal)
CONFIG["METHODOLOGY_DOMAIN_CONTEXT"] = list(_config.METHODOLOGY_DOMAIN_CONTEXT.values())


def block(text):
    # les accolades doublées servent à str.format dans le code : on montre le texte envoyé au modèle
    text = text.strip("\n").replace("{{", "{").replace("}}", "}")
    return "```\n" + text + "\n```"


PROMPTS = [
    ("A.1", "Couche 2 : résumé de l'attaque, technique ATLAS et défense",
     "Prompt principal de la phase hors ligne. Les champs entre accolades sont remplis par le programme : rôle, "
     "entités extraites par GLiNER, liste restreinte des techniques ATLAS, contexte du domaine (annexe A.2) et passage.",
     CONFIG["PROMPT_METHODOLOGY"]),
    ("A.2", "Contexte du domaine injecté dans le prompt de la couche 2",
     "Règles de distinction insérées dans le prompt de la couche 2 pour le domaine des attaques contre les LLM ; "
     "elles rappellent notamment la différence entre injection de prompt et jailbreak.",
     CONFIG["METHODOLOGY_DOMAIN_CONTEXT"][0]["disambiguation"]),
    ("A.3", "Type de défense",
     "Prompt qui attribue un type à une défense déjà extraite.", CONFIG["PROMPT_MITIGATION_TYPE"]),
    ("A.4", "Reclassification de la technique (expérience des définitions)",
     "Prompt utilisé pour reclasser les cas avec ou sans les définitions ATLAS (section 4.4.3).",
     CONFIG["PROMPT_CLASSIFY"]),
    ("A.5", "Extraction d'entités par Mistral-7B, variante thématique",
     "Variante évaluée à la section 4.3 et non retenue pour la couche 1.", CONFIG["PROMPT_TOPIC_LLM_THREAT"]),
    ("A.6", "Chaîne causale de la nouvelle attaque", "", CAUSAL["PROMPT_CHAIN"]),
    ("A.7", "Proposer et adapter (configuration retenue)", "", CAUSAL["PROMPT_ADAPT"]),
    ("A.8", "Réviser après un rejet (configuration retenue)", "", CAUSAL["PROMPT_REVISE_CAUSAL"]),
    ("A.9", "Configuration de comparaison : génération sans récupération", "", REMED["PROMPT_PROPOSE_NO_RETRIEVAL"]),
    ("A.10", "Configuration de comparaison : génération avec récupération", "", REMED["PROMPT_PROPOSE_RETRIEVAL"]),
    ("A.11", "Configuration de comparaison : révision avec le vérificateur lexical", "", REMED["PROMPT_REVISE"]),
    ("A.12", "Configuration de comparaison : juge LLM", "", CAUSAL["PROMPT_JUDGE"]),
    ("A.13", "Configuration de comparaison : critique de type Self-Refine", "", CAUSAL["PROMPT_CRITIQUE"]),
    ("A.14", "Configuration de comparaison : révision de type Self-Refine", "", CAUSAL["PROMPT_SELF_REVISE"]),
]

OTHER = r'''# Annexe B — Schémas des données

## B.1 Enregistrement d'un cas de la base

Chaque cas est une ligne du fichier JSONL de la base. Les vecteurs ne sont pas stockés dans ce fichier, mais dans deux fichiers séparés (vecteurs d'attaque et vecteurs de défense), reliés au cas par son identifiant.

| Champ | Type | Description |
|---|---|---|
| `record_id` | texte | Identifiant unique du cas |
| `source_paper` | texte | Article dont le cas est extrait |
| `domain` | texte | Domaine analysé (« llm ») |
| `attack_summary` | texte | Résumé de l'attaque en une ou deux phrases |
| `specificity` | texte | « concrete » si le résumé cite une entité identifiante extraite par la couche 1, « generic » sinon ; utilisé pour la déduplication |
| `category` | texte ou null | Identifiant ATLAS validé ; null en cas d'abstention |
| `category_name` | texte ou null | Nom de la technique ATLAS |
| `mitigation_summary` | texte ou null | Résumé de la défense ; null si l'article n'en propose aucune |
| `mitigation_type` | texte ou null | Type de défense (annexe A.3) |
| `generalizability_score` | nombre ou null | Indicateur de dépendance à des produits nommés (section 3.5.5) |
| `confidence` | texte | Niveau de confiance donné par le modèle |

## B.2 Recommandation produite et annotée par le vérificateur

| Champ | Origine | Description |
|---|---|---|
| `action` | Modèle | Texte de la mesure recommandée |
| `cited_cases` | Modèle | Cas cités (C1, C2, C3) |
| `broken_link` | Modèle | Maillon que la mesure prétend casser : vecteur d'entrée, contournement ou impact |
| `citation_inferred` | Règle | Vrai si la citation a été attribuée par le système (section 3.6.2) |
| `cited` | Règle | Cas retenu pour la vérification |
| `semantic_support` | Règle | Similarité entre la mesure et la défense citée |
| `link_similarity` | Règle | Similarité entre la mesure et le maillon visé |
| `traceable` | Règle | Verdict du vérificateur |
| `reason` | Règle | Raison du rejet, le cas échéant |
| `causally_adequate` | Règle | Adéquation causale (mesure d'évaluation) |
| `adapted` | Règle | Adaptation (mesure d'évaluation) |

## B.3 Exemples de cas de la base construite

Les cinq cas ci-dessous sont tirés de la base construite automatiquement (119 cas). Les résumés sont ceux produits par Mistral-7B, en anglais, sans correction ; la dernière colonne indique la décision de la revue manuelle.

| Article | Résumé de l'attaque | Technique proposée | Défense extraite | Décision de la revue |
|---|---|---|---|---|
| SmoothLLM [23] | *The text describes jailbreak attacks on LLMs, specifically GCG, PAIR, RANDOMSEARCH, and AMPLEGCG* | AML.T0054 (*jailbreak*) | *The text introduces SMOOTHLLM, a new algorithm for defending LLMs against jailbreaking attacks* | Technique correcte ; vraie contre-mesure |
| PAIR [5] | *PAIR is used to find jailbreaks in several LLMs, including Vicuna, Llama-2, GPT-3.5/4, and Gemini* | AML.T0054 (*jailbreak*) | « null » | Technique correcte ; absence de défense justifiée |
| Défenses de base [11] | *The attack described involves generating adversarial sequences of tokens that can bypass a paraphrasing defense in LLM models* | AML.T0051.001 (injection indirecte) | *The mitigation involves using a detection defense in conjunction with the paraphrasing defense* | Technique incorrecte : *jailbreak* (AML.T0054) |
| Banc d'essai de l'injection [15] | *Attacker injects arbitrary instructions into the data utilized by an LLM-Integrated Application to manipulate its output* | AML.T0093 (infiltration publique) | *Make details about the internal workings of the LLM-Integrated Application public to be transparent* | Technique correcte ; la défense n'empêche pas l'attaque |
| StruQ [6] | *Injection of SQL, XSS, and command queries due to mixing control and data in a single string* | AML.T0020 (empoisonnement) | *Use of SQL prepared statements to separate control from data* | Cas retiré : analogie de l'introduction, pas une attaque contre un LLM |

# Annexe C — Guides d'annotation

## C.1 Revue des cas de la base

Chaque cas de la base construite a été relu dans un fichier tableur, avec une ligne par cas et les colonnes suivantes à remplir.

| Colonne | Valeurs | Consigne |
|---|---|---|
| `categorie_ok` | o / n | o si la technique proposée est la bonne ; n si elle est mauvaise, ou si le cas est « non validé » alors qu'une technique de la liste convient |
| `bonne_categorie` | identifiant ATLAS ou « aucune » | Si `categorie_ok` = n : identifiant correct, choisi dans la liste restreinte des techniques liées aux LLM |
| `mitigation_ok` | o / n / vide | o si la défense est une vraie contre-mesure de l'attaque ; n si c'est un résultat expérimental, une description de l'attaque, etc. ; vide si la défense est null |
| `garder` | o / n | n si la ligne ne décrit pas un cas d'attaque exploitable (exemple de requête nuisible, phrase générale…) |
| `remarque` | texte libre | Justification éventuelle |

Les valeurs « null » ont été relues dans un second fichier, avec une colonne `null_ok` : o si l'article ne propose réellement aucune défense pour ce cas. Trente cas tirés au hasard avec une graine fixe ont été réannotés par la même personne, sans voir la première annotation, pour mesurer l'accord intra-annotateur.

## C.2 Évaluation humaine des recommandations

Chaque évaluateur a reçu, pour chaque recommandation, la description de l'attaque, la recommandation et la défense citée, dans un ordre aléatoire et sans indication de la configuration. Les consignes de notation étaient les suivantes.

| Critère | Échelle | Consigne |
|---|---|---|
| Utilité (*usefulness*) | 1 à 5 | La mesure est-elle utile contre cette attaque précise ? |
| Solidité (*soundness*) | 1 à 5 | La mesure est-elle techniquement correcte ? |
| Applicabilité (*actionability*) | 1 à 5 | La mesure est-elle applicable telle quelle ? |
| Mise en œuvre (*would act*) | o / n | L'évaluateur appliquerait-il cette mesure ? |

# Annexe D — Configurations expérimentales

## D.1 Configurations comparées pour RQ3

| Configuration | Récupération | Vérification | Seuils (fidélité / maillon) | Révisions |
|---|---|---|---|---|
| LLM seul | Non | Aucune | — | 0 |
| Récupération sans vérification | Oui (k = 3, θ = 0,6) | Aucune (mesurée avec la règle à étiquettes) | — | 0 |
| Vérification lexicale | Oui | 60 % des mots dans la défense citée | — | N = 1 |
| Règle causale (seuils a priori) | Oui | Règle seule, maillon déduit | 0,70 / 0,50 | N = 1 |
| Règle causale avec étiquettes (seuils a priori) | Oui | Règle, maillon donné par le modèle | 0,70 / 0,50 | N = 1 |
| LLM juge | Oui | Mistral-7B juge chaque mesure | — | N = 1 |
| Self-Refine | Oui | Critique libre par le même modèle (mesurée avec la règle à étiquettes) | — | N = 1 |
| CARL (configuration retenue) | Oui | Règle avec étiquettes, citation obligatoire | 0,627 / 0,534 | N = 1 |
| Base de référence corrigée | Oui, base révisée | Comme CARL | 0,627 / 0,534 | N = 1 |

## D.2 Scripts du dépôt et expériences

| Expérience | Script | Remarque |
|---|---|---|
| Construction de la base | `build_knowledge.py` | Phase hors ligne sur les articles du corpus |
| Extraction (section 4.3) | `main.py`, `evaluator.py`, `ablation_filters.py` | Comparaison des extracteurs et contribution des filtres |
| Revue des cas (RQ1) | `review_cases.py` | Export, score, application de la revue, accord intra-annotateur |
| Reclassification (RQ1) | `reclassify_cases.py` | Noms seuls ou noms et définitions ATLAS |
| Récupération (RQ2) | `calibrate_retrieval.py`, `rq2_controlled.py` | Réglages α / filtre / θ ; expérience contrôlée A, B, C, D |
| Calibration du vérificateur | `calibrate_causal.py` | 20 paires, indice de Youden, *bootstrap* |
| Recommandations (RQ3) | `run_remediation.py` | Configurations de l'annexe D.1 |
| Évaluation humaine | `human_eval.py` | Préparation des fiches, accord, tests de Wilcoxon et de Friedman |
'''


def requetes():
    """Annexe D.3 : texte complet des 18 requêtes, lu dans data/eval_queries.json."""
    with open(os.path.join(ROOT, "data", "eval_queries.json"), encoding="utf-8") as f:
        queries = json.load(f)["queries"]
    rows = ["## D.3 Requêtes de test", "",
            "Le tableau 4.4 présente les requêtes de manière résumée ; voici leur texte complet, tel qu'il est soumis "
            "au système (en anglais), avec la technique fournie et le statut fixé lors de leur rédaction.", "",
            "| Nom | Technique | Statut a priori | Description soumise |", "|---|---|---|---|"]
    for q in queries:
        statut = "Couverte" if q["in_corpus"] else "Hors corpus"
        rows.append(f"| `{q['name']}` | {q['category'] or 'Aucune'} | {statut} | *{q['attack_summary']}* |")
    return "\n".join(rows) + "\n"


def main():
    out = ["# Annexe A — Prompts utilisés",
           "Les prompts sont reproduits tels qu'ils figurent dans le code du dépôt (fichiers `config.py`, "
           "`causal.py` et `remediation.py`). Les éléments entre accolades sont remplacés par le programme "
           "au moment de l'appel. Tous les appels utilisent Mistral-7B-Instruct-v0.3 via Ollama, avec une "
           "température de 0,1."]
    for num, title, intro, text in PROMPTS:
        out.append(f"## {num} {title}")
        if intro:
            out.append(intro)
        out.append(block(text))
    path = os.path.join(HERE, "sections", "95_annexes.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n\n".join(out) + "\n\n" + OTHER + "\n" + requetes())
    print("écrit :", path)


if __name__ == "__main__":
    main()
