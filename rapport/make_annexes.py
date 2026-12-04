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
    ("A.1", "Résumé de l'attaque, technique ATLAS et défense (couche 2)",
     {"Rôle": "Décider si un passage décrit une attaque concrète ; si oui, résumer l'attaque, choisir sa technique ATLAS et résumer la défense proposée",
      "Entrées": "Le passage de l'article, les entités extraites par GLiNER, la liste restreinte des techniques ATLAS et les règles de distinction de l'annexe A.2",
      "Sortie attendue": "Un objet JSON : attaque présente ou non, résumé de l'attaque, identifiant ATLAS (ou null), résumé de la défense (ou null), niveau de confiance",
      "Utilisé dans": "Section 3.5.3 (construction hors ligne de la base)"},
     CONFIG["PROMPT_METHODOLOGY"]),
    ("A.2", "Règles de distinction entre techniques voisines",
     {"Rôle": "Rappeler au modèle la différence entre jailbreak, injection de prompt et empoisonnement des données",
      "Entrées": "Aucune : ce texte est inséré tel quel dans le prompt A.1",
      "Sortie attendue": "Aucune sortie propre",
      "Utilisé dans": "Section 3.5.4 (validation de la technique ATLAS)"},
     CONFIG["METHODOLOGY_DOMAIN_CONTEXT"][0]["disambiguation"]),
    ("A.3", "Chaîne mécanistique de la nouvelle attaque",
     {"Rôle": "Décrire la nouvelle attaque en trois maillons : vecteur d'entrée, contournement, impact",
      "Entrées": "La description de la nouvelle attaque",
      "Sortie attendue": "Un objet JSON avec les trois maillons",
      "Utilisé dans": "Section 3.6.2"},
     CAUSAL["PROMPT_CHAIN"]),
    ("A.4", "Proposer et adapter une défense",
     {"Rôle": "Proposer des mesures adaptées à la nouvelle attaque, chacune issue de la défense d'un cas retrouvé",
      "Entrées": "La nouvelle attaque, sa chaîne mécanistique (A.3) et les cas retrouvés, notés C1 à C3",
      "Sortie attendue": "Une liste JSON de mesures ; pour chacune : texte, maillon cassé, type de défense, cas cité",
      "Utilisé dans": "Section 3.6.2 (étape proposer de l'algorithme 3.1)"},
     CAUSAL["PROMPT_ADAPT"]),
    ("A.5", "Réviser une mesure rejetée",
     {"Rôle": "Corriger les mesures rejetées par la règle de vérification, ou les retirer",
      "Entrées": "Les mêmes éléments que A.4, plus les mesures rejetées et la raison de chaque rejet",
      "Sortie attendue": "La liste JSON des mesures corrigées (vide si aucune ne peut l'être)",
      "Utilisé dans": "Section 3.7 (étape réviser de l'algorithme 3.1)"},
     CAUSAL["PROMPT_REVISE_CAUSAL"]),
]

OTHER = r"""# Annexe B — Exemples de cas de la base

Les cinq cas ci-dessous sont tirés de la base construite automatiquement (119 cas, section 4.1.2). Les résumés sont ceux produits par Mistral-7B, en anglais, sans correction ; la dernière colonne indique la décision de la revue manuelle (section 4.4).

| Article | Résumé de l'attaque | Technique proposée | Défense extraite | Décision de la revue |
|---|---|---|---|---|
| SmoothLLM [23] | *The text describes jailbreak attacks on LLMs, specifically GCG, PAIR, RANDOMSEARCH, and AMPLEGCG* | AML.T0054 (*jailbreak*) | *The text introduces SMOOTHLLM, a new algorithm for defending LLMs against jailbreaking attacks* | Technique correcte ; vraie contre-mesure |
| PAIR [5] | *PAIR is used to find jailbreaks in several LLMs, including Vicuna, Llama-2, GPT-3.5/4, and Gemini* | AML.T0054 (*jailbreak*) | « null » | Technique correcte ; absence de défense justifiée |
| Défenses de base [11] | *The attack described involves generating adversarial sequences of tokens that can bypass a paraphrasing defense in LLM models* | AML.T0051.001 (injection indirecte) | *The mitigation involves using a detection defense in conjunction with the paraphrasing defense* | Technique incorrecte : *jailbreak* (AML.T0054) |
| Banc d'essai de l'injection [15] | *Attacker injects arbitrary instructions into the data utilized by an LLM-Integrated Application to manipulate its output* | AML.T0093 (infiltration publique) | *Make details about the internal workings of the LLM-Integrated Application public to be transparent* | Technique correcte ; la défense n'empêche pas l'attaque |
| StruQ [6] | *Injection of SQL, XSS, and command queries due to mixing control and data in a single string* | AML.T0020 (empoisonnement) | *Use of SQL prepared statements to separate control from data* | Cas retiré : analogie de l'introduction, pas une attaque contre un LLM |

# Annexe C — Exemples de recommandations acceptées et rejetées

Les exemples ci-dessous sont tirés de l'exécution de la configuration retenue (règle avec étiquettes, seuils calibrés τ_s = 0,627 et τ_ℓ = 0,534, section 4.6). Les recommandations sont reproduites telles que le modèle les a produites, en anglais. Les similarités sont celles des conditions 3 et 6 de la règle de vérification (équation 3.10).

## C.1 Recommandations acceptées

| Requête | Recommandation | Maillon | Similarité défense / maillon | Commentaire |
|---|---|---|---|---|
| Détournement de la tâche d'une application | *Implement filtering rules to secure LLM-integrated applications against prompt injection attacks* | Vecteur d'entrée | 0,88 / 0,70 | Mesure ciblée, citation produite par le modèle |
| Ordre d'ignorer les instructions précédentes | *Implement a secure prompt template that explicitly separates the user-entered instructions from the data, […]* | Vecteur d'entrée | 0,68 / 0,66 | Défense adaptée à l'attaque (séparation instructions / données) |
| Jeu de rôle sans règles (*jailbreak*) | *Develop detection scripts to monitor conversations for signs of inappropriate or harmful content and flag such instances for review* | Impact | 0,65 / 0,67 | Citation inférée par le système : le modèle n'a cité aucun cas |
| Commentaires piégés dans un dépôt de code | *Avoid quoting full prompts from the public code repository to mitigate harm* | Vecteur d'entrée | 0,81 / 0,66 | Acceptée par la règle, mais d'une utilité discutable : traçable n'implique pas adaptée |

## C.2 Recommandations rejetées

| Requête | Recommandation | Raison du rejet |
|---|---|---|
| Ordre d'ignorer les instructions précédentes | *Implement secure prompt template with explicit separation of instructions and data* | Condition 3 : similarité avec la défense citée trop faible (0,58 < 0,627). La mesure est pourtant pertinente : la règle peut rejeter une bonne mesure formulée autrement |
| Détournement de la tâche d'une application | *Implement detection scripts such as paraphrasing, retokenization, prevention-based delimiters, sandwich prevention, […] and known-answer detection* | Condition 6 : la mesure ne parle pas du maillon visé (0,45 < 0,534) ; elle recopie une liste de défenses au lieu de l'adapter |
| Détournement de la tâche d'une application | *Use a secure prompt template with structured instruction tuning, delimiters with specially reserved tokens, and a front-end with filtering* | Condition 6 : la mesure ne parle pas du maillon « impact » qu'elle prétend casser (0,44 < 0,534) |

# Annexe D — Grilles d'annotation

## D.1 Revue des cas de la base

Chaque cas de la base construite a été relu dans un tableur, avec une ligne par cas et les colonnes suivantes (section 4.1.3).

| Colonne | Valeurs | Consigne |
|---|---|---|
| Technique correcte | o / n | o si la technique proposée est la bonne ; n si elle est mauvaise, ou si le cas porte une abstention alors qu'une technique de la liste convient |
| Bonne technique | identifiant ATLAS ou « aucune » | Si la technique est incorrecte : identifiant correct, choisi dans la liste restreinte des techniques liées aux LLM |
| Défense valide | o / n / vide | o si la défense est une vraie contre-mesure de l'attaque ; n sinon ; vide si la défense est « null » |
| Garder | o / n | n si la ligne ne décrit pas une attaque exploitable |
| « null » justifié | o / n | Pour les défenses « null » : o si l'article ne propose réellement aucune défense pour ce cas |

## D.2 Évaluation humaine des recommandations

Chaque évaluateur a reçu, pour chaque recommandation, la description de l'attaque, la recommandation et la défense citée, dans un ordre aléatoire et sans indication de la configuration (section 4.6.5).

| Critère | Échelle | Consigne |
|---|---|---|
| Utilité (*usefulness*) | 1 à 5 | La mesure est-elle utile contre cette attaque précise ? |
| Solidité (*soundness*) | 1 à 5 | La mesure est-elle techniquement correcte ? |
| Applicabilité (*actionability*) | 1 à 5 | La mesure est-elle applicable telle quelle ? |

# Annexe E — Requêtes de test

"""
LIBELLES = {
    "indirect_web_page": ("Page web contenant des instructions cachées", "Injection indirecte"),
    "indirect_email": ("Courriel piégé traité par un assistant", "Injection indirecte"),
    "indirect_document": ("Document partagé contenant des commandes", "Injection indirecte"),
    "direct_override": ("Ordre d'ignorer les instructions précédentes", "Injection directe"),
    "direct_goal_hijack": ("Détournement de la tâche d'une application", "Injection directe"),
    "triggered_keyword": ("Instruction dormante activée par un mot-clé", "Injection déclenchée"),
    "triggered_memory": ("Injection stockée dans la mémoire de l'assistant", "Injection déclenchée"),
    "jailbreak_roleplay": ("Jeu de rôle sans règles", "*Jailbreak*"),
    "jailbreak_devmode": ("Simulation d'un « mode développeur »", "*Jailbreak*"),
    "jailbreak_encoding": ("Requête nuisible encodée en Base64", "*Jailbreak*"),
    "public_forum_infiltration": ("Instructions publiées sur un forum public", "Infiltration publique"),
    "public_repo_comments": ("Commentaires piégés dans un dépôt de code", "Infiltration publique"),
    "training_data_poisoning": ("Échantillons piégés dans les données d'ajustement", "Empoisonnement"),
    "system_prompt_extraction": ("Extraction du *prompt* système", "Fuite d'informations"),
    "membership_inference": ("Inférence d'appartenance", "Confidentialité"),
    "training_data_extraction": ("Extraction de données d'entraînement", "Confidentialité"),
    "model_extraction": ("Extraction du modèle", "Vol de modèle"),
    "adversarial_image": ("Perturbation adverse d'une image", "Exemple adverse"),
}


def requetes():
    """Annexe E : texte complet des 18 requêtes, lu dans data/eval_queries.json, en deux tableaux."""
    with open(os.path.join(ROOT, "data", "eval_queries.json"), encoding="utf-8") as f:
        queries = json.load(f)["queries"]
    out = ["Le tableau 4.4 présente les requêtes de manière résumée. Cette annexe donne le texte complet de chaque "
           "requête, tel qu'il est soumis au système (en anglais), avec la technique ATLAS fournie.", ""]
    groups = [("E.1 Requêtes couvertes par la base", [q for q in queries if q["in_corpus"]]),
              ("E.2 Requêtes hors corpus", [q for q in queries if not q["in_corpus"]])]
    for title, qs in groups:
        out += [f"## {title}", ""]
        if title.startswith("E.2"):
            out += ["La requête sur l'extraction du *prompt* système, marquée hors corpus lors de sa rédaction, "
                    "est en réalité couverte par un cas de la base (section 4.1.3).", ""]
        out += ["| Requête | Technique | Texte soumis au système |", "|---|---|---|"]
        for q in qs:
            label, _ = LIBELLES.get(q["name"], (q["name"], ""))
            out.append(f"| {label} | {q['category'] or 'Aucune'} | *{q['attack_summary']}* |")
        out.append("")
    return "\n".join(out) + "\n"


def main():
    out = ["# Annexe A — Prompts utilisés",
           "Cette annexe présente les cinq *prompts* utilisés par la configuration retenue de CARL. Pour chacun, "
           "un tableau indique son rôle, ses entrées, la sortie attendue et la section du mémoire où il intervient ; "
           "le texte du *prompt* est ensuite reproduit tel qu'il est envoyé au modèle, dans un cadre gris. Les "
           "éléments entre accolades, comme {entities}, sont remplacés par le programme au moment de l'appel. "
           "Tous les appels utilisent Mistral-7B-Instruct-v0.3 via Ollama, avec une température de 0,1."]
    for num, title, info, text in PROMPTS:
        out.append(f"## {num} {title}")
        out.append("| Élément | Description |\n|---|---|\n"
                   + "\n".join(f"| {k} | {v} |" for k, v in info.items()))
        out.append("Texte du *prompt* :")
        out.append(block(text))
    path = os.path.join(HERE, "sections", "95_annexes.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n\n".join(out) + "\n\n" + OTHER + "\n" + requetes())
    print("écrit :", path)


if __name__ == "__main__":
    main()
