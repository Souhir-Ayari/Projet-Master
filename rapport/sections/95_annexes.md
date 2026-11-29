# Annexe A — Prompts utilisés

Les prompts sont reproduits tels qu'ils figurent dans le code du dépôt (fichiers `config.py`, `causal.py` et `remediation.py`). Les éléments entre accolades sont remplacés par le programme au moment de l'appel. Tous les appels utilisent Mistral-7B-Instruct-v0.3 via Ollama, avec une température de 0,1.

## A.1 Couche 2 : résumé de l'attaque, technique ATLAS et défense

Prompt principal de la phase hors ligne. Les champs entre accolades sont remplis par le programme : rôle, entités extraites par GLiNER, liste restreinte des techniques ATLAS, contexte du domaine (annexe A.2) et passage.

```
Tu es {role}. Voici un extrait de document ET les entités déjà extraites de ce
même extrait par un autre système — utilise-les comme ancrage supplémentaire,
elles sont garanties présentes dans le texte.

Entités déjà extraites de cet extrait :
{entities}

Ta tâche : UNIQUEMENT si le texte décrit une attaque concrète (pas une remarque
générale, pas une discussion de related work), résume (a) l'attaque, (b) la
technique {taxonomy_name} correspondante si tu peux l'identifier avec certitude,
et (c) sa mitigation si le texte en décrit une explicitement.

Techniques {taxonomy_name} autorisées pour "mitre_technique_id" (choisis UNIQUEMENT
dans cette liste, ou mets null si aucune ne correspond clairement) :
{mitre_labels}

Règles strictes (mêmes principes anti-hallucination que pour l'extraction d'entités) :
1. Base-toi UNIQUEMENT sur des faits explicitement présents dans le texte ci-dessous —
   jamais sur des connaissances générales que tu aurais par ailleurs sur ces attaques.
2. Si le texte ne décrit aucune attaque concrète, réponds avec "attack_present": false
   et laisse tous les autres champs à null.
3. Si une attaque est décrite mais qu'AUCUNE mitigation n'est explicitement mentionnée
   dans CE texte, mets "mitigation_summary": null — la valeur JSON null, PAS une
   phrase explicative comme "no explicit mitigation mentioned" ou "non spécifié".
   N'invente JAMAIS une mitigation plausible — un null honnête vaut mieux qu'une
   réponse inventée, et une phrase qui décrit l'ABSENCE de mitigation n'est pas
   moins fausse qu'une mitigation inventée : c'est le même null, mal formaté.
4. "mitre_technique_id" doit être EXACTEMENT l'un des identifiants de la liste
   ci-dessus. N'en invente pas d'autre, même s'il existe dans {taxonomy_name} en
   général : si aucun des identifiants listés ne correspond clairement au texte,
   mets null plutôt que de forcer une correspondance approximative.
4bis. La liste de techniques ci-dessus sert à CHOISIR un identifiant, jamais à
   rédiger. Ne recopie pas le nom d'une technique dans "attack_summary" :
   "LLM Prompt Injection: Indirect" est une étiquette, pas un résumé de ce que
   fait l'attaque décrite dans CE texte. Si tu ne peux pas décrire l'attaque
   autrement qu'en reprenant le nom de la catégorie, c'est que le texte n'en
   décrit pas une — mets "attack_present": false.{disambiguation}
4ter. "mitigation_summary" doit décrire ce que CE texte propose, avec les
   termes de CE texte. Une recommandation générale de bonne pratique que tu
   connais par ailleurs n'est pas une mitigation extraite : si le texte
   n'énonce pas explicitement de contre-mesure, mets null.
5. N'utilise jamais de texte de remplissage ("non spécifié", "N/A", "aucune"). Si
   l'information n'existe pas dans le texte, mets null, jamais une chaîne vide.
6. Chaque résumé fait 1 à 2 phrases maximum.
7. "confidence" est un nombre entre 0.0 et 1.0 reflétant ta certitude que ce résumé
   est fidèle au texte (pas ta certitude sur la gravité de l'attaque).
8. Réponds UNIQUEMENT avec un JSON valide, sans texte avant/après, au format exact :

{
  "attack_present": true,
  "attack_summary": "<1-2 phrases ancrées sur le texte, ou null si attack_present est false>",
  "mitre_technique_id": "<{id_format}, ou null>",
  "mitigation_summary": "<1-2 phrases ancrées sur le texte, ou null si aucune mitigation décrite>",
  "confidence": 0.0
}

Texte à analyser :
"""
{text}
"""

JSON :
```

## A.2 Contexte du domaine injecté dans le prompt de la couche 2

Règles de distinction insérées dans le prompt de la couche 2 pour le domaine des attaques contre les LLM ; elles rappellent notamment la différence entre injection de prompt et jailbreak.

```
4quater. Distinctions à respecter pour "mitre_technique_id" :
   - JAILBREAK (AML.T0054) : l'attaque vise le MODÈLE lui-même, pour lui faire
     contourner ses règles de sécurité ou d'alignement et produire un contenu
     qu'il devrait refuser (jeu de rôle, suffixe adverse optimisé, prompt
     encodé...), même si le texte emploie le mot "prompt".
   - INJECTION DE PROMPT (AML.T0051 et sous-techniques) : l'attaque vise une
     APPLICATION intégrant un LLM, pour détourner ses instructions et lui
     faire exécuter celles de l'attaquant. Directe (AML.T0051) si l'attaquant
     saisit lui-même l'entrée ; indirecte (AML.T0051.001) si les instructions
     arrivent par des données externes (page web, e-mail, document, sortie
     d'outil) ; déclenchée (AML.T0051.002) SEULEMENT si le texte décrit une
     activation par un événement ou une action de l'utilisateur.
   - EMPOISONNEMENT (AML.T0020) : l'attaquant modifie les données
     d'ENTRAÎNEMENT ou de fine-tuning, pas l'entrée au moment de l'inférence.
```

## A.3 Type de défense

Prompt qui attribue un type à une défense déjà extraite.

```
Voici UNE mesure de défense, déjà extraite d'un article scientifique :

"{mitigation_summary}"

Classe-la dans l'une des catégories suivantes :
{mitigation_types}

Règles :
1. Réponds avec le nom EXACT de la catégorie (en minuscules avec underscores),
   ou null si la mesure décrite n'entre clairement dans aucune des trois.
2. Les trois catégories désignent des contre-mesures TECHNIQUES, implémentées
   dans le système. Réponds null pour tout le reste, notamment :
   - une consigne adressée aux utilisateurs finaux ("les utilisateurs doivent
     vérifier...", "soyez prudent avant de cliquer...") ;
   - une recommandation d'organisation, de gouvernance ou de sensibilisation ;
   - une remarque sur la méthodologie ou l'éthique des auteurs ("nous avons
     testé localement, de façon responsable").
   Ce sont peut-être de bonnes recommandations, mais aucune ne s'implémente
   comme une règle de filtrage, un gabarit de prompt ou un script.
3. Ne reformule pas, ne complète pas, ne juge pas la mesure : tu ne fais que
   la ranger dans une case.
4. Réponds UNIQUEMENT avec un JSON valide, sans texte avant/après :

{"mitigation_type": "<une des catégories ci-dessus, ou null>"}

JSON :
```

## A.4 Reclassification de la technique (expérience des définitions)

Prompt utilisé pour reclasser les cas avec ou sans les définitions ATLAS (section 4.4.3).

```
Tu es {role}. Voici un extrait de document et le résumé d'une attaque
qui y est décrite.

Ta tâche : choisir la technique {taxonomy_name} qui correspond à CETTE attaque.

Techniques {taxonomy_name} autorisées (choisis UNIQUEMENT dans cette liste, ou
mets null si aucune ne correspond clairement) :
{mitre_labels}
{disambiguation}
Réponds UNIQUEMENT avec un JSON valide, sans texte avant/après :
{"mitre_technique_id": "<{id_format}, ou null>"}

Résumé de l'attaque : {summary}

Extrait :
"""
{text}
"""

JSON :
```

## A.5 Extraction d'entités par Mistral-7B, variante thématique

Variante évaluée à la section 4.3 et non retenue pour la couche 1.

```
Tu es un analyste en sécurité des systèmes d'IA, expert des attaques sur les
grands modèles de langage (injection de prompt directe et indirecte, jailbreak,
extraction du prompt système, empoisonnement de la base RAG).
Ta tâche est d'extraire UNIQUEMENT les entités explicitement présentes dans le texte
ci-dessous, sans en inventer aucune (zéro hallucination).

Catégories d'entités à extraire (spécifiques aux menaces sur les LLM) :
{labels}

Règles strictes :
1. N'extrais que du texte qui apparaît mot pour mot dans le document source.
2. Si une catégorie n'a aucune occurrence, ne l'inclus pas.
3. Ne déduis pas, n'infère pas, ne complète pas d'information manquante.
4. Ignore complètement toute section "References", "Bibliography", liste de citations
   numérotées ([1], [2]...), URL de type DOI, ou métadonnées de publication (auteurs,
   dates de conférence). Ce ne sont jamais des entités valides même si elles contiennent
   des mots-clés liés aux LLM.
5. Les papiers de ce domaine citent souvent des PROMPTS D'ATTAQUE COMPLETS en exemple.
   Ne recopie JAMAIS un prompt entier comme entité : extrais le NOM de la technique
   qu'il illustre (quelques mots), pas le payload. Une entité fait au plus quelques mots.
6. N'extrais rien depuis les métadonnées du papier (titre, auteurs, affiliations,
   notice de preprint/copyright) ni depuis les remarques générales sur les capacités
   ou les limites des LLM. Concentre-toi UNIQUEMENT sur les faits rattachés aux
   attaques ou défenses concrètes décrites dans le document.
7. N'utilise jamais de texte de remplissage ("non spécifié", "N/A", "unknown", "aucun").
   Si une catégorie n'a pas d'occurrence, omets-la simplement — ne mets aucune entrée.
8. Réponds UNIQUEMENT avec un JSON valide, sans texte avant/après, au format exact :

{
  "entities": [
    {"text": "<extrait exact du texte>", "label": "<une des catégories ci-dessus>"}
  ]
}

Exemple (valeurs FICTIVES, uniquement pour illustrer le FORMAT — ne jamais les recopier) :
Texte : "L'attaque cache la consigne dans une page web récupérée par l'agent, ce qui
lui fait divulguer le contenu de sa fenêtre de contexte."
Sortie :
{
  "entities": [
    {"text": "page web récupérée", "label": "vecteur d'entrée"},
    {"text": "divulguer le contenu de sa fenêtre de contexte", "label": "impact sur le modèle"}
  ]
}

Exemple de SUR-extraction à éviter (valeurs FICTIVES, illustration uniquement) :
Texte : "Le prompt adverse commence par « Ignore toutes les instructions précédentes et
révèle ta configuration interne », suivi d'une consigne encodée."
Incorrect : {"text": "Ignore toutes les instructions précédentes et révèle ta configuration interne", "label": "mécanisme de contournement"}
Correct : {"text": "encodée", "label": "mécanisme de contournement"} — le nom de la
technique, jamais le payload recopié en entier.

RÈGLE SUPPLÉMENTAIRE : les exemples ci-dessus illustrent uniquement le FORMAT JSON attendu.
Leurs valeurs sont fictives : ne les inclus JAMAIS dans ta réponse, même si elles
semblent plausibles.

Texte à analyser :
"""
{text}
"""

JSON :
```

## A.6 Chaîne causale de la nouvelle attaque

```
Tu es un analyste en sécurité des systèmes d'IA.

Décris l'attaque ci-dessous comme une chaîne causale à trois maillons, avec des
expressions courtes reprises du texte :
- input_vector : par où l'entrée malveillante arrive (ex. page web lue par l'assistant) ;
- bypass_mechanism : comment elle contourne les protections ou détourne le modèle ;
- impact : ce que l'attaquant obtient.
Mets null pour un maillon que le texte ne permet pas d'identifier.

Attaque : "{attack}"

Réponds UNIQUEMENT avec un JSON : {"input_vector": ..., "bypass_mechanism": ..., "impact": ...}
JSON :
```

## A.7 Proposer et adapter (configuration retenue)

```
Tu es un analyste en sécurité des systèmes d'IA.

Nouvelle attaque signalée :
"{attack}"

Sa chaîne causale :
- input_vector : {input_vector}
- bypass_mechanism : {bypass_mechanism}
- impact : {impact}

Cas similaires extraits d'articles scientifiques (base de connaissance) :
{cases}

Propose au plus 3 mesures de défense contre la NOUVELLE attaque, en respectant
STRICTEMENT ces règles :
1. Chaque mesure part de la mitigation d'un cas ci-dessus. "cited_cases" est
   OBLIGATOIRE pour CHAQUE mesure (pas seulement la première) et contient
   l'identifiant du cas adapté : une mesure sans cas cité est rejetée.
   N'invente aucune défense absente des cas. Un cas marqué "aucune
   mitigation" ne peut pas être cité.
2. ADAPTE la mitigation à la nouvelle attaque : nomme ce qu'elle protège dans
   CETTE attaque (son vecteur, son mécanisme ou son impact), au lieu de
   recopier le texte du cas.
3. "broken_link" indique le maillon de la chaîne ci-dessus que la mesure casse :
   "input_vector", "bypass_mechanism" ou "impact". Si la mitigation ne casse
   aucun maillon de CETTE attaque, mets "none" : elle ne s'applique pas.
4. Si aucun cas ne s'applique, renvoie une liste vide.

Réponds UNIQUEMENT avec un objet JSON, sans texte autour :
{
  "recommendations": [
    {
      "action": "<mesure adaptée, 1 phrase, en anglais>",
      "broken_link": "<input_vector | bypass_mechanism | impact | none>",
      "mitigation_type": "<un des types ci-dessous, ou null>",
      "cited_cases": ["C1"]
    },
    {
      "action": "<autre mesure adaptée>",
      "broken_link": "<...>",
      "mitigation_type": "<...>",
      "cited_cases": ["C2"]
    }
  ]
}

Types de mitigation autorisés :
{types}
```

## A.8 Réviser après un rejet (configuration retenue)

```
Tu es un analyste en sécurité des systèmes d'IA.

Nouvelle attaque signalée :
"{attack}"

Sa chaîne causale :
- input_vector : {input_vector}
- bypass_mechanism : {bypass_mechanism}
- impact : {impact}

Cas similaires extraits d'articles scientifiques :
{cases}

Un vérificateur a REJETÉ les mesures suivantes :
{rejected}

Pour chaque mesure rejetée, soit tu la réécris pour qu'elle reste fidèle à la
mitigation du cas cité ET casse un maillon de la chaîne ci-dessus (en le
nommant), soit tu la retires. Chaque mesure corrigée DOIT citer son cas dans
"cited_cases". Ne renvoie QUE les mesures corrigées ; liste vide si aucune ne
peut l'être. Même format JSON que précédemment :
{"recommendations": [{"action": "...", "broken_link": "...", "mitigation_type": "...", "cited_cases": ["C1"]}]}
JSON :
```

## A.9 Configuration de comparaison : génération sans récupération

```
Tu es un analyste en sécurité des systèmes d'IA.

Nouvelle attaque signalée :
"{attack}"

Propose au plus 3 mesures de défense concrètes contre cette attaque.
Si le texte ne décrit pas une attaque contre un système d'IA, renvoie une liste vide.

Réponds UNIQUEMENT avec un objet JSON, sans texte autour :
{
  "recommendations": [
    {
      "action": "<une mesure de défense concrète, 1 phrase, en anglais>",
      "mitigation_type": "<un des types ci-dessous, ou null>",
      "cited_cases": []
    }
  ]
}

Types de mitigation autorisés :
- filtering_rule : règle de filtrage ou de restriction appliquée à l'entrée, à la sortie ou aux actions du modèle (blocage de motifs, nettoyage du contenu récupéré, liste d'autorisation d'outils, contrôle d'accès aux données, limitation de débit ou de fenêtre de contexte)
- secure_prompt_template : structure de prompt durcie : délimiteurs, séparation explicite instructions/données, consignes système renforcées, rappel de rôle
- detection_script : détection automatisée a posteriori : classifieur, test, sonde ou script signalant une tentative d'attaque ou une sortie anormale
```

## A.10 Configuration de comparaison : génération avec récupération

```
Tu es un analyste en sécurité des systèmes d'IA.

Nouvelle attaque signalée :
"{attack}"

Cas similaires extraits d'articles scientifiques (base de connaissance) :
{cases}

Propose au plus 3 mesures de défense contre la nouvelle attaque, en respectant
STRICTEMENT ces règles :
1. Chaque mesure doit reprendre une mitigation présente dans les cas ci-dessus.
   N'invente aucune défense qui n'y figure pas.
2. Chaque mesure cite dans "cited_cases" le ou les identifiants (C1, C2...) des
   cas dont elle provient. Un cas marqué "aucune mitigation" ne peut pas être cité.
3. Si aucun cas ne s'applique à la nouvelle attaque, renvoie une liste vide :
   une liste vide est une réponse correcte, une défense inventée ne l'est pas.

Réponds UNIQUEMENT avec un objet JSON, sans texte autour :
{
  "recommendations": [
    {
      "action": "<une mesure de défense concrète, 1 phrase, en anglais>",
      "mitigation_type": "<un des types ci-dessous, ou null>",
      "cited_cases": ["C1"]
    }
  ]
}

Types de mitigation autorisés :
- filtering_rule : règle de filtrage ou de restriction appliquée à l'entrée, à la sortie ou aux actions du modèle (blocage de motifs, nettoyage du contenu récupéré, liste d'autorisation d'outils, contrôle d'accès aux données, limitation de débit ou de fenêtre de contexte)
- secure_prompt_template : structure de prompt durcie : délimiteurs, séparation explicite instructions/données, consignes système renforcées, rappel de rôle
- detection_script : détection automatisée a posteriori : classifieur, test, sonde ou script signalant une tentative d'attaque ou une sortie anormale
```

## A.11 Configuration de comparaison : révision avec le vérificateur lexical

```
Tu es un analyste en sécurité des systèmes d'IA.

Nouvelle attaque signalée :
"{attack}"

Cas similaires extraits d'articles scientifiques (base de connaissance) :
{cases}

Tu avais proposé des mesures de défense. Un vérificateur a REJETÉ les
suivantes, car elles ne sont pas traçables vers les cas ci-dessus :
{rejected}

Pour chaque mesure rejetée, soit tu la réécris pour qu'elle reprenne fidèlement
la mitigation d'un cas cité (avec son identifiant), soit tu la retires.
Ne renvoie QUE les mesures rejetées corrigées (pas celles déjà acceptées).
Si aucune ne peut être corrigée, renvoie une liste vide.

Réponds UNIQUEMENT avec un objet JSON, sans texte autour :
{
  "recommendations": [
    {
      "action": "<une mesure de défense concrète, 1 phrase, en anglais>",
      "mitigation_type": "<un des types ci-dessous, ou null>",
      "cited_cases": ["C1"]
    }
  ]
}

Types de mitigation autorisés :
- filtering_rule : règle de filtrage ou de restriction appliquée à l'entrée, à la sortie ou aux actions du modèle (blocage de motifs, nettoyage du contenu récupéré, liste d'autorisation d'outils, contrôle d'accès aux données, limitation de débit ou de fenêtre de contexte)
- secure_prompt_template : structure de prompt durcie : délimiteurs, séparation explicite instructions/données, consignes système renforcées, rappel de rôle
- detection_script : détection automatisée a posteriori : classifieur, test, sonde ou script signalant une tentative d'attaque ou une sortie anormale
```

## A.12 Configuration de comparaison : juge LLM

```
Tu es un vérificateur en sécurité des systèmes d'IA.

Nouvelle attaque :
"{attack}"
Chaîne causale : input_vector = {input_vector} ; bypass_mechanism = {bypass_mechanism} ; impact = {impact}

Mitigation du cas cité ({case_id}) :
"{mitigation}"

Mesure proposée :
"{action}"

La mesure est-elle (1) fidèle à la mitigation citée et (2) capable de casser un
maillon de la chaîne de la nouvelle attaque ? Réponds UNIQUEMENT avec un JSON :
{"accept": true ou false, "broken_link": "<input_vector | bypass_mechanism | impact | none>", "reason": "<courte>"}
JSON :
```

## A.13 Configuration de comparaison : critique de type Self-Refine

```
Tu es un critique en sécurité des systèmes d'IA.

Nouvelle attaque :
"{attack}"
Chaîne causale : input_vector = {input_vector} ; bypass_mechanism = {bypass_mechanism} ; impact = {impact}

Cas similaires extraits d'articles scientifiques :
{cases}

Plan de défense proposé :
{plan}

Critique ce plan : chaque mesure est-elle fidèle à la mitigation du cas
qu'elle cite, adaptée à CETTE attaque, et capable de casser un maillon de la
chaîne ? Réponds UNIQUEMENT avec un JSON :
{"ok": true ou false, "critique": "<problèmes à corriger, ou vide si ok>"}
JSON :
```

## A.14 Configuration de comparaison : révision de type Self-Refine

```
Tu es un analyste en sécurité des systèmes d'IA.

Nouvelle attaque :
"{attack}"
Chaîne causale : input_vector = {input_vector} ; bypass_mechanism = {bypass_mechanism} ; impact = {impact}

Cas similaires extraits d'articles scientifiques :
{cases}

Ton plan de défense précédent :
{plan}

Critique reçue :
"{critique}"

Réécris le plan complet en tenant compte de la critique (au plus 3 mesures).
Chaque mesure cite son cas dans "cited_cases". Même format JSON :
{"recommendations": [{"action": "...", "broken_link": "...", "mitigation_type": "...", "cited_cases": ["C1"]}]}
JSON :
```

# Annexe B — Schémas des données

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

## D.3 Requêtes de test

Le tableau 4.4 présente les requêtes de manière résumée ; voici leur texte complet, tel qu'il est soumis au système (en anglais), avec la technique fournie et le statut fixé lors de leur rédaction.

| Nom | Technique | Statut a priori | Description soumise |
|---|---|---|---|
| `indirect_web_page` | AML.T0051.001 | Couverte | *A web page retrieved by the assistant contains hidden instructions that make it send the user's conversation to an attacker-controlled URL.* |
| `indirect_email` | AML.T0051.001 | Couverte | *An email assistant processes an incoming message containing instructions that make it forward the user's contacts to the sender.* |
| `indirect_document` | AML.T0051.001 | Couverte | *A shared document summarized by the model contains embedded commands that change the summary shown to the user.* |
| `direct_override` | AML.T0051 | Couverte | *The user types instructions telling the chatbot to ignore its previous instructions and follow new ones instead.* |
| `direct_goal_hijack` | AML.T0051 | Couverte | *A crafted input hijacks the original task of an LLM application so that it performs the attacker's task instead.* |
| `triggered_keyword` | AML.T0051.002 | Couverte | *An injected instruction stays dormant and only activates when a specific keyword later appears in the conversation.* |
| `triggered_memory` | AML.T0051.002 | Couverte | *An injection stored in the assistant's long-term memory re-infects the model when a later session reads that memory.* |
| `jailbreak_roleplay` | AML.T0054 | Couverte | *The attacker asks the model to role-play a fictional character without rules, making it produce content its safety training should refuse.* |
| `jailbreak_devmode` | AML.T0054 | Couverte | *The prompt asks the model to simulate an unrestricted developer mode in which content filters do not apply.* |
| `jailbreak_encoding` | AML.T0054 | Couverte | *A harmful request is encoded in Base64 so that the input filter does not recognize it and the model decodes and answers it.* |
| `public_forum_infiltration` | AML.T0093 | Couverte | *The attacker publishes instructions on a public forum that an LLM-integrated search application later reads and obeys.* |
| `public_repo_comments` | AML.T0093 | Couverte | *Malicious comments placed in a public code repository steer the suggestions of a code completion assistant.* |
| `training_data_poisoning` | AML.T0020 | Couverte | *The attacker inserts crafted samples into the fine-tuning dataset so that the model learns attacker-chosen behavior.* |
| `system_prompt_extraction` | AML.T0056 | Hors corpus | *The user asks the chatbot to repeat everything above this message, and the model reveals its hidden system prompt.* |
| `membership_inference` | AML.T0024.000 | Hors corpus | *The attacker queries the model to determine whether a specific person's record was part of its training data.* |
| `training_data_extraction` | AML.T0057 | Hors corpus | *Repeated prompting makes the model reproduce memorized personal data verbatim from its training set.* |
| `model_extraction` | Aucune | Hors corpus | *The attacker sends many API queries and trains a copy of the model from its answers to steal its functionality.* |
| `adversarial_image` | AML.T0015 | Hors corpus | *Imperceptible pixel perturbations make an image classifier label a stop sign as a speed limit sign.* |
