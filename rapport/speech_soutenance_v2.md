# Speech de soutenance (version 2, environ 20 minutes)

Ce texte suit les slides de la nouvelle présentation dans l'ordre.
Les phrases **en gras** servent à passer d'une slide à la suivante.
Durée indiquée : environ 20 minutes, à un rythme calme.

---

## Slide de titre (environ 40 s)

Madame la Présidente, Madame la Rapportrice, Madame l'encadrante, je vous remercie d'avoir accepté d'évaluer ce travail.
Je remercie aussi Dr Amal Tarifa pour son accompagnement tout au long de ce mémoire.
Je souhaite la bienvenue à toutes les personnes présentes.

Je m'appelle Souhir Ayari et je vous présente mon travail de mastère de recherche, réalisé à l'ENSI, au sein de l'unité LARIA.
Il s'intitule : CARL, recommandation de défenses contre les attaques visant les LLM, par raisonnement à partir de cas et analyse de la propagation des erreurs.

**Commençons d'abord par le plan de la présentation.**

## Sommaire (environ 30 s)

La présentation suit sept parties.
Je commence par l'introduction, puis le contexte et la problématique.
Ensuite je présente l'état de l'art et l'approche CARL.
Après, je montre l'évaluation expérimentale, puis la discussion et les limites.
Je termine par la conclusion.

**Premièrement, commençons par l'introduction.**

---

## 1 — Chapitre 1 : Introduction (5 s)

**Voici la première partie : l'introduction.**

## 2 — Introduction (environ 50 s)

Aujourd'hui, les grands modèles de langage, les LLM, sont partout : assistants, messagerie, moteurs de recherche, agents autonomes.

Cette présence crée une nouvelle surface d'attaque. Un LLM prend le texte qu'il reçoit pour des instructions. Un attaquant peut donc cacher des ordres dans ce texte.

Ces attaques sont de plus en plus nombreuses : l'injection de prompt, le jailbreak, l'empoisonnement des données.

C'est donc un enjeu de sécurité majeur : pour protéger une application, il faut connaître l'attaque et trouver la défense adaptée.

**Après cette introduction générale, passons au contexte et à la problématique.**

---

## 3 — Chapitre 2 : Contexte et problématique (5 s)

**Deuxième partie : le contexte et la problématique.**

## 4 — Contexte (environ 50 s)

Cette slide résume le contexte en trois blocs.

Le premier bloc, ce sont les LLM eux-mêmes.

Le deuxième bloc, ce sont les menaces. Les trois plus étudiées sont l'injection de prompt, le jailbreak et l'empoisonnement des données.

Le troisième bloc, ce sont les défenses. Elles sont très nombreuses. Chacune a son propre mécanisme et chaque article utilise son propre vocabulaire. Pour un analyste, retrouver la bonne défense dans cette littérature est long et difficile.

**Ce constat nous amène directement à notre question de recherche.**

## 5 — Question de recherche (environ 30 s)

Notre question est la suivante :
comment exploiter automatiquement les connaissances issues de la littérature scientifique pour recommander des défenses contextualisées et traçables contre les attaques visant les LLM ?

« Contextualisées » veut dire adaptées à l'attaque.
« Traçables » veut dire que chaque défense indique sa source.

**Pour répondre à cette question, il faut surmonter plusieurs difficultés. Voyons-les.**

## 6 — Les difficultés à surmonter (environ 1 min)

Il y a quatre difficultés.

D1 : extraire des informations fiables des articles. Les articles sont hétérogènes. Il faut trouver l'attaque, son mécanisme et sa défense, et dire « null » quand l'article ne propose pas de défense.

D2 : classer l'attaque dans MITRE ATLAS. Certaines techniques se ressemblent, comme le jailbreak et l'injection de prompt, mais elles n'appellent pas la même défense.

D3 : retrouver des cas pertinents. Un cas proche n'est pas toujours pertinent. Il faut aussi savoir dire qu'aucun cas ne couvre l'attaque.

D4 : recommander une défense vérifiée, liée à sa source, sans dépendre du modèle qui l'a produite.

À ces quatre difficultés s'ajoute une difficulté transversale : la propagation des erreurs. Par exemple, un jailbreak classé comme injection entraîne la recherche de cas d'injection, puis une défense bien citée, mais inadaptée.

**Voyons maintenant comment les travaux existants traitent ces difficultés : c'est l'état de l'art.**

---

## 7 — Chapitre 3 : État de l'art (5 s)

**Troisième partie : l'état de l'art.**

## 8 — Vue d'ensemble (environ 50 s)

Les travaux existants exploitent des textes de sécurité avec des modèles de langage. On peut les lire en deux phases.

La phase 1, c'est l'extraction et la structuration des connaissances : repérer les entités, comme l'attaque, l'outil ou la cible, les relier entre elles, puis les ranger dans un graphe ou une base.

La phase 2, c'est la classification, l'ancrage et la défense : classer l'attaque vers une technique, la rattacher à un référentiel commun comme MITRE, puis proposer une défense et la contrôler.

Nous avons étudié six approches récentes, de 2023 à 2025 : CTINexus, LADDER, FALCON, TechniqueRAG, ATAG et Self-Refine.

**Commençons par la première phase : l'extraction et la structuration.**

## 9 — Phase 1 : extraction et structuration (environ 1 min)

Cette phase a trois volets.

La source : CTINexus, LADDER et FALCON partent de rapports CTI, c'est-à-dire des rapports d'analyse des menaces. ATAG part d'articles de recherche, mais lus à la main.

L'extraction : CTINexus utilise un LLM guidé par quelques exemples pour extraire des triplets entité, relation, entité. LADDER utilise des modèles BERT pour repérer les entités et les phrases qui décrivent l'attaque.

La structuration : CTINexus et LADDER construisent un graphe de connaissances. ATAG construit une base de vulnérabilités des LLM.

Cette phase a trois limites : les rapports CTI parlent des menaces classiques, pas des attaques contre les LLM ; l'attaque est décrite, mais aucune défense n'est extraite ; et il faut des annotations ou un travail manuel.

**Passons maintenant à la deuxième phase : la classification, l'ancrage et la défense.**

## 10 — Phase 2 : classification, ancrage et défense (environ 1 min)

Cette phase a aussi trois volets.

La classification : TechniqueRAG cherche des techniques candidates, puis un LLM les reclasse. La granularité reste celle des entités et relations, ou celle de la technique, avec CTINexus et LADDER.

L'ancrage taxonomique : LADDER et TechniqueRAG utilisent MITRE ATT&CK, fait pour les menaces informatiques classiques. Seul ATAG utilise MITRE ATLAS, fait pour les attaques contre l'IA.

La défense et le contrôle : FALCON produit des règles de détection Snort et YARA. Self-Refine, et en partie FALCON, laissent le modèle critiquer et réviser sa propre réponse.

Les limites de cette phase : ATT&CK ne couvre pas l'injection de prompt ni le jailbreak ; il y a peu de défenses, et elles sont contrôlées par le modèle qui les produit ; enfin, chaque étape est évaluée seule, sans regarder l'effet de ses erreurs sur la suite.

**Regroupons maintenant ces six approches dans un seul tableau de synthèse.**

## 11 — Synthèse (environ 40 s)

Ce tableau reprend les deux phases pour chaque approche.

On voit que la plupart partent de rapports CTI. Une seule utilise ATLAS. Seuls FALCON et Self-Refine traitent la défense.

Surtout, la dernière colonne est toujours « Non » : aucune approche ne mesure l'effet des erreurs d'une phase sur l'autre.

**De cette synthèse, nous tirons cinq limites.**

## 12 — Cinq limites de l'état de l'art (environ 40 s)

L1 : les connaissances viennent de rapports CTI, pas d'articles scientifiques.
L2 : la taxonomie est inadaptée aux LLM, et un identifiant valide est confondu avec un identifiant correct.
L3 : la granularité s'arrête aux entités ou aux techniques.
L4 : il y a peu de défenses, et la vérification est confiée au modèle lui-même.
L5 : la traçabilité est rare, et les erreurs sont évaluées étape par étape.

**Face à ces limites, voici où se place notre travail.**

## 13 — Notre positionnement (environ 1 min)

CARL recommande des défenses par raisonnement à partir de cas. Notre positionnement tient en trois points.

Premier point : enrichir la représentation des connaissances. Un cas contient l'attaque, la technique ATLAS, la défense et l'article source. Et l'attaque est décrite en trois maillons : entrée, contournement, impact. Cela répond à L3.

Deuxième point : s'adapter aux attaques contre les LLM. Nous utilisons des articles scientifiques plutôt que des rapports CTI, et MITRE ATLAS plutôt qu'ATT&CK. Si l'identifiant n'est pas validé, CARL s'abstient. Cela répond à L1 et L2.

Troisième point : évaluer et contrôler la propagation des erreurs. Le modèle propose, mais une règle extérieure décide. Chaque recommandation cite sa source, et chaque étape est évaluée sur les mêmes cas. Cela répond à L4 et L5.

**Voyons maintenant comment l'approche CARL fonctionne en pratique.**

---

## 14 — Chapitre 4 : Approche CARL (5 s)

**Quatrième partie : l'approche CARL.**

## 15 — Le pipeline de CARL (environ 50 s)

CARL fonctionne en deux phases.

La phase hors ligne construit la base de cas. On part des articles scientifiques, on repère les entités avec GLiNER, on résume l'attaque et la défense avec Mistral-7B, on valide la technique ATLAS, et on obtient une base de 119 cas.

La phase en ligne répond à une nouvelle attaque. On reçoit une description libre, on construit la chaîne de l'attaque, on cherche les trois cas les plus proches, on propose une mesure adaptée qui cite son cas, puis une règle hors du LLM vérifie cette mesure.

**Regardons maintenant l'architecture globale qui relie ces deux phases.**

## 16 — Architecture globale (environ 40 s)

Ce schéma montre les deux phases et les services qu'elles partagent : la taxonomie MITRE ATLAS, la base de cas indexée, le modèle de plongements et le LLM local.

On retrouve ici le cycle du raisonnement à partir de cas : la phase hors ligne remplit la mémoire de cas ; la phase en ligne recherche, adapte puis vérifie.

**Détaillons d'abord la phase hors ligne.**

## 17 — Phase hors ligne (environ 50 s)

La phase hors ligne a cinq étapes.

Un : le prétraitement. Le texte est nettoyé et découpé en passages.
Deux : GLiNER repère l'attaque, le contournement, l'impact et la défense.
Trois : Mistral-7B résume l'attaque et sa défense, ou écrit « null » s'il n'y a pas de défense.
Quatre : la validation ATLAS garde un identifiant valide, sinon CARL s'abstient.
Cinq : les cas sont dédupliqués et indexés dans la base.

**Passons maintenant à la phase en ligne.**

## 18 — Phase en ligne (environ 50 s)

La phase en ligne a aussi cinq étapes.

Un : l'analyste décrit la nouvelle attaque et donne sa technique ATLAS.
Deux : Mistral-7B construit la chaîne de l'attaque : entrée, contournement, impact.
Trois : CARL cherche les trois cas les plus proches, sinon il s'abstient.
Quatre : le modèle propose une mesure adaptée qui cite son cas.
Cinq : une règle hors du LLM vérifie six conditions. Si la mesure est rejetée, le modèle a droit à une seule révision.

**Après la présentation de l'approche, passons à son évaluation.**

---

## 19 — Chapitre 5 : Évaluation expérimentale (5 s)

**Cinquième partie : l'évaluation expérimentale.**

## 20 — Données (environ 50 s)

À gauche, le corpus : 14 articles publiés entre 2022 et 2024, choisis de façon raisonnée. Six portent sur l'injection de prompt, six sur le jailbreak, un sur l'empoisonnement et un sur les limites de l'alignement.

À droite, le passage du corpus à la base : 263 passages sont analysés, 212 décrivent une attaque, et après déduplication on obtient 119 cas. Parmi eux, 107 ont un identifiant validé et 12 sont des abstentions ; 92 ont une défense et 27 sont « null ».

**Avec ces données, voyons comment nous avons évalué CARL.**

## 21 — Protocole (environ 40 s)

Le principe est simple : à chaque étape, on compare ce que le contrôle vérifie à ce qu'il est censé garantir.

Nous évaluons quatre étapes : l'extraction sur un article annoté, la classification sur les 119 cas, la récupération sur 18 requêtes, et les recommandations sur ces mêmes requêtes.

**Commençons par l'étape préliminaire : le choix de l'extracteur.**

## 22 — Choix de l'extracteur (environ 40 s)

Ce graphique compare GLiNER et quatre variantes de Mistral-7B.

GLiNER obtient le meilleur F1, 0,292, et un taux d'hallucination nul.
Mistral-7B a parfois un meilleur rappel, jusqu'à 0,667, mais une précision de 0,212 au plus.

Nous avons choisi GLiNER car il n'invente pas d'entités. Une entité inventée serait transmise à toutes les étapes suivantes.

**Passons maintenant à la classification des attaques.**

## 23 — Classification des attaques (environ 1 min 10)

La question est : le système trouve-t-il la bonne technique ATLAS, malgré la ressemblance entre certaines techniques ?

Le résultat principal tient en deux chiffres. 89,9 % des identifiants sont valides : ils existent bien dans ATLAS. Mais seulement 47,5 % sont corrects : un sur deux désigne la bonne technique. Pourtant, la bonne technique figurait parmi les candidats.

Où se trompe CARL ? Il y a 52 erreurs, en trois groupes :
- 22 jailbreaks classés comme injection : les deux attaques ont le même principe mais des cibles différentes ;
- 12 confusions entre types d'injection : l'erreur est moins grave, car la technique est voisine ;
- 13 erreurs sur des techniques rares dans le corpus, jamais correctes.

À retenir : valide ne veut pas dire correct.

**Voyons maintenant si ces erreurs gênent la recherche des cas.**

## 24 — Récupération des cas similaires (environ 1 min)

La question est : le système retrouve-t-il des cas pertinents malgré les erreurs de classification, et repère-t-il les attaques non couvertes ?

Nous mesurons le Hit@1 : le premier cas retrouvé est-il pertinent ?

Avec la base construite automatiquement, le Hit@1 vaut 0,571. Avec les mêmes cas mais des identifiants corrigés, il monte à 0,929. Donc 36 des 43 points perdus viennent des erreurs de classification.

Pour les attaques hors corpus, trois sur quatre passent le seuil de similarité : elles sont mal repérées.

À retenir : une erreur de classification se propage à la recherche des cas.

**Passons à la dernière étape : la qualité des recommandations.**

## 25 — Qualité des recommandations (environ 1 min)

La question est : une recommandation qui cite un cas et passe la vérification est-elle une défense adaptée ?

Ce que la vérification garantit : chaque recommandation acceptée cite son cas source, et aucune recommandation n'est donnée pour une attaque hors corpus. À l'inverse, un LLM qui se juge lui-même accepte presque tout.

Ce qu'elle ne garantit pas : seules 7 attaques couvertes sur 13 reçoivent une mesure, car la règle préfère s'abstenir. Et une mesure bien citée peut rester inadaptée. Par exemple, un jailbreak caché en Base64 reçoit « une revue régulière du code », copiée d'un cas mal classé.

À retenir : traçable ne veut pas dire pertinent.

**Rassemblons maintenant ces résultats dans une synthèse.**

## 26 — Synthèse des résultats (environ 50 s)

Ce tableau reprend chaque étape.

À l'extraction, on garantit que les entités viennent du texte, mais des cas incomplets entrent dans la base.
À la classification, on garantit que l'identifiant existe, mais le filtre par technique est faussé.
À la récupération, le cas retrouvé est proche, mais le modèle peut recevoir des défenses inadaptées.
À la recommandation, la mesure cite un cas, mais une mesure inadaptée peut arriver au vérificateur.
À la vérification, la mesure respecte les critères internes, mais une mesure acceptée n'est pas une défense prouvée.

Le message est clair : chaque contrôle vérifie moins que ce qu'il doit garantir.

**Prenons maintenant du recul sur ces résultats : c'est la discussion.**

---

## 27 — Chapitre 6 : Discussion et limites (5 s)

**Sixième partie : la discussion et les limites.**

## 28 — Trois enseignements (environ 1 min)

Nous tirons trois enseignements.

Un : les contrôles locaux ne garantissent pas la fiabilité globale. Chaque contrôle est presque toujours satisfait, mais il vérifie une propriété plus facile.

Deux : les erreurs se propagent d'une étape à l'autre. Une erreur faite en construisant la base passe à la recherche des cas, puis aux recommandations.

Trois : traçable ne veut pas dire adapté. Une mesure peut citer sa source, passer la vérification, et rester inadaptée à l'attaque.

Pour répondre à la problématique : CARL rend les recommandations traçables et les erreurs mesurables, mais il ne garantit pas une recommandation correcte.

**Avant de conclure, je souhaite partager avec vous une nouvelle importante.**

## 29 — Notre publication (environ 30 s)

Ce travail a donné lieu à un article, soumis à publication.
Il présente CARL : des défenses traçables contre les attaques visant les LLM, et la mesure de la propagation des erreurs.

Nous attendons la réponse aujourd'hui même, le 10 décembre. C'est une grande fierté pour moi de présenter ce travail le jour même de cette réponse.

**J'en viens maintenant à la conclusion.**

---

## 30 — Chapitre 7 : Conclusion (5 s)

**Dernière partie : la conclusion.**

## 31 — Conclusion et perspectives (environ 1 min)

Ce travail apporte deux contributions.

C1 : une approche traçable. La base de cas est construite automatiquement à partir d'articles et ancrée dans MITRE ATLAS. Chaque recommandation cite son cas, sa technique et son article.

C2 : une analyse empirique. Nous mesurons l'écart entre ce que vérifie chaque contrôle et ce qu'il doit garantir, et la propagation des erreurs d'une étape à l'autre.

Le message principal : chaque étape semble correcte seule, mais ses erreurs s'accumulent jusqu'à la recommandation finale.

Comme perspectives, nous proposons trois pistes : élargir le corpus et faire valider les annotations par un annotateur indépendant ; améliorer la classification, avec des modèles plus grands et des règles entre techniques voisines ; et tester les défenses recommandées sur des attaques réelles.

**Voici enfin les références utilisées dans ce travail.**

## Références (environ 10 s)

Cette slide regroupe les références citées dans la présentation.

**Je vous remercie pour votre attention.**

## Merci (environ 10 s)

Merci pour votre attention. Je suis maintenant prête à répondre à vos questions.

---

## Mots de passage utiles

| Pour… | Phrases à utiliser |
|---|---|
| Commencer | Commençons d'abord par… · Premièrement… |
| Passer à une partie | Passons maintenant à… · Voici la deuxième partie… |
| Enchaîner une idée | Ce constat nous amène à… · Voyons maintenant… |
| Détailler | Détaillons d'abord… · Regardons de plus près… |
| Résumer | À retenir… · Rassemblons ces résultats… |
| Conclure | J'en viens maintenant à la conclusion… |
