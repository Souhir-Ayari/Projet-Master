# Annexe A — Prompts utilisés

Les prompts sont reproduits tels qu'ils figurent dans le code du dépôt (fichiers `config.py` et `causal.py`) pour les étapes de la configuration retenue. Les éléments entre accolades sont remplacés par le programme au moment de l'appel. Tous les appels utilisent Mistral-7B-Instruct-v0.3 via Ollama, avec une température de 0,1.

## A.1 Couche 2 : résumé de l'attaque, technique ATLAS et défense

Prompt de la phase hors ligne (section 3.5.3). Les éléments entre accolades sont remplis par le programme : rôle, entités extraites par GLiNER, liste restreinte des techniques ATLAS, règles de distinction (annexe A.2) et passage à analyser.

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

## A.2 Règles de distinction entre techniques voisines

Texte inséré dans le prompt A.1 ; il rappelle la différence entre jailbreak, injection de prompt et empoisonnement (section 3.5.4).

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

## A.3 Chaîne causale de la nouvelle attaque

Prompt qui décrit la nouvelle attaque en trois maillons (section 3.6.2).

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

## A.4 Proposer et adapter

Prompt de l'étape proposer de la configuration retenue (section 3.6.2).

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

## A.5 Réviser après un rejet

Prompt de l'étape réviser de la configuration retenue (section 3.7, algorithme 3.1).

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

# Annexe B — Exemples de cas de la base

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

**Recommandations acceptées**

| Requête | Recommandation | Maillon | Similarité défense / maillon | Commentaire |
|---|---|---|---|---|
| Détournement de la tâche d'une application | *Implement filtering rules to secure LLM-integrated applications against prompt injection attacks* | Vecteur d'entrée | 0,88 / 0,70 | Mesure ciblée, citation produite par le modèle |
| Ordre d'ignorer les instructions précédentes | *Implement a secure prompt template that explicitly separates the user-entered instructions from the data, […]* | Vecteur d'entrée | 0,68 / 0,66 | Défense adaptée à l'attaque (séparation instructions / données) |
| Jeu de rôle sans règles (*jailbreak*) | *Develop detection scripts to monitor conversations for signs of inappropriate or harmful content and flag such instances for review* | Impact | 0,65 / 0,67 | Citation inférée par le système : le modèle n'a cité aucun cas |
| Commentaires piégés dans un dépôt de code | *Avoid quoting full prompts from the public code repository to mitigate harm* | Vecteur d'entrée | 0,81 / 0,66 | Acceptée par la règle, mais d'une utilité discutable : traçable n'implique pas adaptée |

**Recommandations rejetées**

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
