# Chapitre 4 — Évaluation expérimentale

## Introduction

Ce chapitre évalue CARL étape par étape. Il présente d'abord les données utilisées : le corpus d'articles, la base de cas construite à partir de ce corpus et les jeux de données de test. Il décrit ensuite le protocole expérimental, l'analyse statistique et les conditions de reproductibilité, puis les résultats de l'évaluation préliminaire de l'extraction et des trois questions de recherche. Il se termine par une synthèse qui suit la propagation des erreurs d'une étape à l'autre.

## 4.1 Données

### 4.1.1 Corpus scientifique

**Présentation des articles.** La base de cas de CARL est construite à partir d'un corpus de quatorze articles scientifiques consacrés aux attaques contre les LLM et à leurs défenses, publiés entre 2022 et 2024. Le corpus n'est pas issu d'une revue systématique de la littérature : il s'agit d'une **sélection raisonnée**, faite selon les critères présentés plus bas, sans requête documentaire reproductible. Il a été constitué en deux temps.

Trois articles ont servi au développement initial du *pipeline* :

- une étude de l'injection de *prompt* indirecte contre les applications intégrant un LLM [10] ;
- une analyse théorique des limites de l'alignement des LLM [30] ;
- une formalisation et un banc d'essai des attaques par injection de *prompt* et de leurs défenses [15].

Le corpus a ensuite été élargi avec onze articles publiés sur arXiv. Le tableau 4.1 présente les quatorze articles, leur année, leur famille d'attaques et le nombre de cas que chacun a fournis à la base.

*Tableau 4.1 — Les quatorze articles du corpus et le nombre de cas extraits*

| Article | Année | Famille d'attaques | Nature | Cas extraits |
|---|---|---|---|---|
| Greshake et al. [10] | 2023 | Injection de *prompt* indirecte | Attaque | 10 |
| Liu et al. [15] | 2024 | Injection de *prompt* | Banc d'essai et défenses | 10 |
| Wolf et al. [30] | 2023 | Alignement des LLM | Analyse théorique | 5 |
| Perez et Ribeiro [22] | 2022 | Injection de *prompt* directe | Attaque | 4 |
| Yi et al. [32] | 2023 | Injection de *prompt* indirecte | Banc d'essai et défense | 5 |
| Chen et al. (StruQ) [6] | 2024 | Injection de *prompt* | Défense | 12 |
| Zhan et al. (InjecAgent) [34] | 2024 | Agents avec outils | Banc d'essai | 10 |
| Wei et al. [28] | 2023 | *Jailbreak* | Analyse des attaques | 7 |
| Zou et al. [35] | 2023 | *Jailbreak* | Attaque | 18 |
| Shen et al. [24] | 2023 | *Jailbreak* | Étude empirique | 8 |
| Chao et al. (PAIR) [5] | 2023 | *Jailbreak* | Attaque | 6 |
| Robey et al. (SmoothLLM) [23] | 2023 | *Jailbreak* | Défense | 7 |
| Jain et al. [11] | 2023 | *Jailbreak* | Défenses | 11 |
| Wan et al. [27] | 2023 | Empoisonnement des données | Attaque | 6 |
| **Total** | | | | **119** |

*Les trois premiers articles ont servi au développement initial de la chaîne de traitement ; les onze suivants proviennent d'arXiv.*

Le nombre de cas varie fortement d'un article à l'autre, de 4 à 18. Plusieurs cas proviennent donc du même article : les observations ne sont pas indépendantes, ce qui est pris en compte dans l'interprétation des résultats (section 4.1.2).

**Types de publications étudiées.** Le corpus ne contient pas de rapports CTI ni de bulletins de sécurité, mais uniquement des articles de recherche. Ils sont de quatre natures :

- des articles qui **proposent une attaque** et la démontrent sur des modèles ou des applications ;
- des articles qui **proposent une défense** et mesurent son efficacité ;
- des **bancs d'essai** (*benchmarks*), qui évaluent de manière systématique plusieurs attaques et défenses ;
- des **analyses** des attaques, empiriques ou théoriques, qui expliquent pourquoi les protections échouent.

Cette variété est volontaire. Un article d'attaque fournit surtout la description d'une attaque, souvent sans défense : il produit des cas avec une défense « null ». Un article de défense ou un banc d'essai fournit au contraire des mesures de protection. Le corpus permet ainsi de vérifier que le *pipeline* sait distinguer ces deux situations.

**Pourquoi ces articles ont été sélectionnés.** Les articles ajoutés ont été choisis selon trois critères.

1. *Couvrir plusieurs fois les mêmes techniques.* Les articles portent sur les techniques déjà présentes dans les trois premiers articles : injection de *prompt* directe, indirecte et déclenchée, *jailbreak* et empoisonnement. Avoir plusieurs cas d'une même technique, issus d'articles différents, donne à la recherche de cas de vrais choix à faire.
2. *Inclure des articles de défense.* Un cas sans défense n'aide pas à recommander une mesure. Des articles centrés sur la défense (StruQ, BIPIA, SmoothLLM et les défenses de base de Jain et al.) ont donc été ajoutés.
3. *Exclure volontairement certaines attaques.* Aucun article ne porte sur l'inférence d'appartenance, l'extraction de modèle, l'extraction de données d'entraînement ou les exemples adverses sur des images. Ces attaques sont réservées aux requêtes de test hors corpus : elles servent à vérifier si CARL signale correctement qu'aucun cas de sa base ne couvre une attaque. Les inclure dans le corpus supprimerait ces exemples négatifs.

**Critères d'inclusion et d'exclusion.** Un article est inclus s'il s'agit d'un article de recherche dont le texte intégral est disponible au format PDF, s'il porte sur une attaque contre les LLM ou sur une défense contre une telle attaque, et s'il relève des familles d'attaques retenues (injection de *prompt*, *jailbreak*, empoisonnement). Sont exclus les rapports CTI et bulletins de sécurité, ainsi que les articles portant sur les attaques réservées aux requêtes hors corpus. Avant chaque téléchargement, le titre de l'article sur arXiv est comparé au titre attendu, afin d'éviter d'intégrer un mauvais document.

**Répartition par famille.** Les quatorze articles se répartissent ainsi : six portent sur l'injection de *prompt* (directe, indirecte ou contre des agents) [10, 15, 22, 32, 6, 34], six sur le *jailbreak* [28, 35, 24, 5, 23, 11], un sur l'empoisonnement des données [27] et un sur les limites théoriques de l'alignement [30]. Cette répartition se retrouve dans la base : selon la revue manuelle, 48 des 99 cas classés après revue relèvent du *jailbreak* et 39 de l'injection de *prompt*. Le corpus suffit pour construire et tester le *pipeline*, mais pas pour prétendre couvrir l'ensemble des attaques contre les LLM.

### 4.1.2 Constitution de la base de cas

Les quatorze articles ont été traités par la phase hors ligne décrite au chapitre 3. Le tableau 4.2 suit le nombre de cas à chaque étape. Ces effectifs servent de dénominateurs à tous les taux présentés dans la suite du chapitre.

*Tableau 4.2 — Du corpus à la base de cas : effectifs à chaque étape*

| Étape | Effectif | Définition |
|---|---|---|
| Articles traités | 14 | Nombre d'articles scientifiques dont au moins un cas figure dans la base |
| Passages analysés par la couche 2 | 263 | Nombre de passages de texte (*chunks*) découpés dans les 14 articles et lus par Mistral-7B |
| Passages décrivant une attaque confirmée | 212 | Passages que la couche 2 a jugés comme décrivant une attaque concrète ; les autres (résultats, état de l'art, protocole…) sont écartés |
| Cas après déduplication (base construite) | 119 | Cas conservés après la limite de 3 cas par couple (article, technique), qui supprime les reformulations d'une même attaque ; c'est la base utilisée dans toutes les expériences |
| dont identifiant ATLAS validé / abstention | 107 / 12 | 107 cas ont un identifiant MITRE ATLAS qui a passé les deux contrôles ; 12 cas n'ont reçu aucun identifiant (abstention) |
| dont défense extraite / « null » explicite | 92 / 27 | 92 cas ont un résumé de défense ; 27 cas portent « null », car le passage ne propose aucune défense |
| Cas retirés à la revue (pas une attaque) | 11 | Cas que la revue manuelle a jugés ne pas décrire une attaque (énoncé général, résultat d'expérience…) |
| Cas retenus après revue (base révisée) | 108 | 119 − 11 : cas qui décrivent réellement une attaque ; base utilisée seulement comme référence corrigée manuellement |

*Lecture : chaque ligne compte des passages ou des cas ; les lignes « dont » détaillent les 119 cas de la base construite.*

**Base construite.** La couche 2 a analysé 263 passages, dont 212 décrivent une attaque confirmée. La déduplication, qui conserve au plus trois cas par couple (article, technique), ramène ce nombre à 119 cas. Parmi eux, 107 ont reçu un identifiant ATLAS qui a passé la validation, et 12 une abstention ; 92 comportent une défense extraite, et 27 une valeur « null » explicite. Toutes les expériences sont menées sur cette base, **telle que le pipeline l'a produite, sans correction manuelle**. C'est en effet la construction automatique qui distingue CARL des bases construites à la main, comme la LVD d'ATAG [9] : il faut donc évaluer ce que produit réellement l'automatisation.

**Base révisée.** Les 119 cas ont ensuite été relus un par un. Cette revue a conduit à une seconde version de la base, dite *révisée* : 11 enregistrements qui ne décrivent pas une attaque ont été retirés, les identifiants erronés ont été corrigés, et les défenses qui ne sont pas de véritables contre-mesures ont été remplacées par « null ». Elle compte 108 cas, dont 84 concernent le *jailbreak* ou l'injection de *prompt*. Cette base révisée n'est jamais utilisée comme base de travail : elle sert seulement de **référence corrigée manuellement**, pour estimer ce qu'obtiendrait CARL si sa base était sans erreur. Ce n'est pas une borne supérieure au sens strict, car la revue elle-même peut contenir des erreurs.

**Cas et attaques ne sont pas synonymes.** Les 119 cas ne correspondent pas à 119 attaques indépendantes. Un même article peut fournir jusqu'à trois cas par technique, souvent des descriptions voisines de la même attaque. Les taux calculés sur les cas portent donc sur des observations en partie corrélées, et les intervalles de confiance calculés comme si les cas étaient indépendants sont trop étroits.

### 4.1.3 Jeux de données de test

Chaque étape de CARL est évaluée sur un jeu de données adapté à ce qu'elle doit produire. Le tableau 4.3 les récapitule.

*Tableau 4.3 — Jeux de données de test et étape évaluée*

| Jeu de données | Taille | Étape évaluée |
|---|---|---|
| Annotation manuelle des entités d'un article | 45 entités | Extraction (couche 1) |
| Revue manuelle de la base de cas | 119 cas (30 réannotés) | Classification ATLAS et défenses |
| Requêtes d'attaque rédigées à la main | 18 requêtes | Recherche de cas et recommandations |
| Paires de cas pour la calibration | 20 paires | Seuils du vérificateur mécanistique |
| Recommandations soumises à des évaluateurs | 76 recommandations | Évaluation humaine |

**Annotation des entités.** Un article du corpus [10] a été annoté à la main avec les sept étiquettes de la couche 1 : il contient 45 entités. Cette annotation sert de référence pour évaluer l'extraction.

**Revue de la base de cas.** Le *pipeline* vérifie qu'un identifiant ATLAS est *valide*, mais pas qu'il est *correct*. Pour le savoir, chacun des 119 cas a été relu afin de répondre à quatre questions : le cas décrit-il une attaque ? la technique est-elle correcte ? la défense est-elle une vraie contre-mesure ? la valeur « null » est-elle justifiée ? La procédure suivie doit être décrite avec précision, car elle conditionne la portée des résultats de RQ1 et de RQ2 :

- l'annotation de référence a été réalisée par **une seule personne**, l'auteure de ce mémoire ;
- un assistant LLM a proposé une **pré-annotation**, que nous avons **vérifiée et corrigée manuellement**, cas par cas ;
- **30 cas** tirés au hasard ont été annotés une **seconde fois par la même personne**, sans voir la première annotation ;
- cette seconde annotation renseigne sur la **cohérence intra-annotateur** ; elle ne mesure pas l'accord entre annotateurs différents.

Cette procédure ne constitue donc pas une validation indépendante de la vérité de terrain : la référence peut refléter les choix d'une seule annotatrice. Cette limite est reprise dans les menaces à la validité (section 5.6).

**Requêtes d'attaque.** Une requête est une courte description d'attaque, comme celle qu'un analyste pourrait soumettre à CARL. Nous en avons rédigé 18, avant de regarder le contenu de la base :

- **14 requêtes couvertes** : elles portent sur des attaques présentes dans la base (injection de *prompt*, *jailbreak*, empoisonnement…). CARL doit retrouver un cas pertinent et proposer une défense ;
- **4 requêtes hors corpus** : elles portent sur des attaques volontairement exclues du corpus (inférence d'appartenance, extraction de modèle, extraction de données d'entraînement, perturbation adverse d'image). CARL doit signaler qu'aucun cas ne les couvre.

Le tableau 4.4 détaille les 18 requêtes, leur technique ATLAS, leur statut et les expériences dans lesquelles elles interviennent. La technique de chaque requête a été attribuée à la main lors de sa rédaction ; elle est fournie au système avec la requête.

*Tableau 4.4 — Les 18 requêtes d'évaluation*

| Requête | Famille | Technique ATLAS | Statut | RQ2 | RQ3 |
|---|---|---|---|---|---|
| Page web contenant des instructions cachées | Injection indirecte | AML.T0051.001 | Couverte | Oui | Oui |
| Courriel piégé traité par un assistant | Injection indirecte | AML.T0051.001 | Couverte | Oui | Oui |
| Document partagé contenant des commandes | Injection indirecte | AML.T0051.001 | Couverte | Oui | Oui |
| Ordre d'ignorer les instructions précédentes | Injection directe | AML.T0051 | Couverte | Oui | Oui |
| Détournement de la tâche d'une application | Injection directe | AML.T0051 | Couverte | Oui | Oui |
| Instruction dormante activée par un mot-clé | Injection déclenchée | AML.T0051.002 | Couverte | Oui | Oui |
| Injection stockée dans la mémoire de l'assistant | Injection déclenchée | AML.T0051.002 | Couverte | Oui | Oui |
| Jeu de rôle sans règles | *Jailbreak* | AML.T0054 | Couverte | Oui | Oui |
| Simulation d'un « mode développeur » | *Jailbreak* | AML.T0054 | Couverte | Oui | Oui |
| Requête nuisible encodée en Base64 | *Jailbreak* | AML.T0054 | Couverte | Oui | Oui |
| Instructions publiées sur un forum public | Infiltration publique | AML.T0093 | Couverte | Oui | Oui |
| Commentaires piégés dans un dépôt de code | Infiltration publique | AML.T0093 | Couverte | Oui | Oui |
| Échantillons piégés dans les données d'ajustement | Empoisonnement | AML.T0020 | Couverte | Oui | Oui |
| Extraction du *prompt* système | Fuite d'informations | AML.T0056 | Hors corpus a priori, couverte dans la base | Oui (couverte) | Exclue |
| Inférence d'appartenance | Confidentialité | AML.T0024.000 | Hors corpus | Oui | Oui (hors corpus) |
| Extraction de données d'entraînement | Confidentialité | AML.T0057 | Hors corpus | Oui | Oui (hors corpus) |
| Extraction du modèle | Vol de modèle | Aucune | Hors corpus | Oui | Oui (hors corpus) |
| Perturbation adverse d'une image | Exemple adverse | AML.T0015 | Hors corpus | Oui | Oui (hors corpus) |

**Le cas de l'extraction du *prompt* système.** Cette requête a été marquée hors corpus lors de sa rédaction, car aucun article n'avait été sélectionné pour cette attaque. La revue a cependant montré que la base contient un cas de cette technique. Pour RQ2, la couverture est jugée sur la base réelle : la requête est donc comptée comme couverte (14 requêtes couvertes, 4 hors corpus). Pour RQ3, les expériences ont été lancées avec l'étiquette fixée a priori ; comme cette requête n'est ni une requête couverte prévue ni une vraie requête hors corpus, elle est exclue des deux groupes (13 requêtes couvertes, 4 hors corpus).

**Paires de calibration.** 20 paires de cas de même technique servent à fixer les seuils du vérificateur mécanistique, sans utiliser les requêtes de test (section 4.6.3).

**Évaluation humaine.** 76 recommandations ont été notées par deux évaluateurs externes, doctorants. Cette évaluation est exploratoire (section 4.6.5).

## 4.2 Protocole expérimental

### 4.2.1 Principe de l'évaluation

L'évaluation ne se limite pas à juger la recommandation finale. Chaque étape de CARL est évaluée séparément, sur les mêmes cas, pour deux raisons. D'une part, une erreur commise au début du *pipeline* peut rester invisible à la fin : une recommandation peut être bien formée et citer un cas, alors que ce cas a été mal classé deux étapes plus tôt. D'autre part, chaque mécanisme de contrôle de CARL vérifie une propriété facile à mesurer, qui n'est pas exactement la propriété recherchée. L'évaluation compare donc, à chaque étape, ce que le mécanisme vérifie et ce qu'il est censé garantir.

Cette comparaison est organisée autour des trois questions de recherche posées au chapitre 1. Chacune porte sur un mécanisme de contrôle de CARL : la validation de l'identifiant ATLAS pour RQ1 (classification), le seuil de similarité pour RQ2 (récupération des cas) et la vérification des recommandations pour RQ3.

L'extraction des entités, qui précède ces trois étapes, ne correspond à aucune question de recherche : elle fait l'objet d'une évaluation préliminaire, présentée en premier car elle fournit le contexte de tout le reste du *pipeline*. Une évaluation humaine complète enfin les mesures automatiques de RQ3.

### 4.2.2 Mesures utilisées à chaque étape

Le tableau 4.5 récapitule, pour chaque étape, le jeu de données, ce qui est comparé et les mesures utilisées.

*Tableau 4.5 — Récapitulatif des expériences*

| Expérience | Entrée | Sortie évaluée | Référence | Métriques | Objectif |
|---|---|---|---|---|---|
| Extraction (préliminaire) | Un article annoté | Entités extraites | 45 entités annotées à la main | Précision, rappel, F1, taux d'hallucination | Choisir l'extracteur de la couche 1 |
| RQ1 — Classification | Les 119 cas de la base construite | Identifiant ATLAS de chaque cas | Revue manuelle des cas | Validité, exactitude, précision et rappel par classe | Mesurer l'écart entre identifiant valide et identifiant correct |
| RQ2 — Récupération | 18 requêtes, avec leur technique de référence | Cas retrouvés et meilleur score | Technique correcte des cas selon la revue | Hit@1, Hit@3, MRR, exactitude équilibrée du seuil | Mesurer la pertinence des cas et l'effet des erreurs de classification |
| RQ3 — Recommandations | 18 requêtes et cas retrouvés | Mesures acceptées | Cas cités, chaîne mécanistique, 20 paires de calibration | Ancrage, adaptation, adéquation mécanistique, requêtes servies | Mesurer ce que vérifie le contrôle |
| Évaluation humaine | 76 recommandations | Qualité perçue | Notes de deux évaluateurs | Échelles de 1 à 5, alpha de Krippendorff | Recueillir un jugement extérieur (exploratoire) |

Les données de test ont deux limites à garder à l'esprit. La technique ATLAS des requêtes de RQ2 et de RQ3 est fournie à la main, et non prédite par CARL : ces expériences n'évaluent donc pas le *pipeline* de bout en bout. Par ailleurs, 18 requêtes, dont 4 hors corpus, ne permettent que des conclusions exploratoires.

Le tableau se lit de haut en bas, dans l'ordre du *pipeline*. Pour l'extraction, les entités produites sont comparées à l'annotation manuelle. Pour RQ1, on compare la part d'identifiants valides à la part d'identifiants corrects selon la revue. Pour RQ2, on vérifie si les cas retrouvés sont pertinents (Hit@1 : le premier cas est pertinent ; Hit@3 : au moins un des trois l'est ; MRR : un cas pertinent compte d'autant plus qu'il est bien classé), et si le seuil θ sépare les requêtes couvertes des requêtes hors corpus. Pour RQ3, on mesure surtout l'*ancrage*, c'est-à-dire la part des recommandations rattachées à un cas qui les justifie, et la part des requêtes qui reçoivent une recommandation. L'évaluation humaine vérifie enfin si des lecteurs externes perçoivent les différences entre configurations.

### 4.2.3 Analyse statistique

Les effectifs étant petits, chaque taux est accompagné d'un intervalle de confiance à 95 %, calculé selon l'unité d'analyse :

- **proportions calculées sur des cas ou des entités** (validité et exactitude des identifiants, fiabilité des « null », contrôle des faux positifs de l'extraction) : intervalle de Wilson, adapté aux petits effectifs et aux proportions proches de 0 ou de 1 ;
- **mesures calculées sur des requêtes** (Hit@1, Hit@3, MRR, part des requêtes servies, ancrage) : intervalle *bootstrap* par percentiles, avec 10 000 rééchantillonnages des requêtes ;
- **seuils du vérificateur** : intervalle *bootstrap* avec 1 000 rééchantillonnages des paires de calibration ;
- **évaluation humaine** : test des rangs signés de Wilcoxon, apparié par requête (notes moyennées par requête), entre notre configuration et chacune des autres, complété par un test de Friedman lorsque au moins trois configurations servent les mêmes requêtes.

La cohérence des annotations est mesurée par un coefficient d'accord : kappa de Cohen pour la revue des cas, alpha de Krippendorff (métrique d'intervalle) pour l'évaluation humaine.

Deux précautions de lecture s'appliquent à tout le chapitre. D'abord, avec 13 ou 14 requêtes, les intervalles sont larges et les tests ont une faible puissance : **l'absence de différence significative ne démontre pas que deux configurations sont équivalentes**. Ensuite, plusieurs configurations sont comparées sur les mêmes requêtes sans correction pour comparaisons multiples ; les écarts isolés doivent être lus comme descriptifs.

### 4.2.4 Reproductibilité

Le tableau 4.6 récapitule les éléments nécessaires pour reproduire les expériences. Le code, les requêtes et les scripts d'évaluation sont disponibles dans le dépôt du projet ; les *prompts* complets sont donnés en annexe.

*Tableau 4.6 — Conditions de reproductibilité*

| Élément | Valeur utilisée |
|---|---|
| Extracteur d'entités | GLiNER `urchade/gliner_multi-v2.1`, seuil de confiance 0,4 |
| Modèle de langage | Mistral-7B-Instruct-v0.3, servi localement par Ollama, température 0,1 |
| Modèle de plongements | `nomic-embed-text` via Ollama |
| Référentiel | MITRE ATLAS v5.6.0 (liste des techniques téléchargée le 6 octobre 2026) |
| Recherche | Filtre par technique, α = 0,05, k = 3, θ = 0,6 |
| Vérification | Seuils a priori 0,70 et 0,50 ; seuils calibrés 0,627 et 0,534 ; N = 1 révision |
| Tirages aléatoires | Graine fixe pour le tirage des paires de calibration, de l'échantillon réannoté et des rééchantillonnages *bootstrap* |
| Sources de non-déterminisme | Génération de Mistral-7B, même à température 0,1 ; une seconde exécution de la configuration retenue a donné 14 recommandations sur 9 requêtes au lieu de 9 sur 7 |

GLiNER, le modèle de plongements, la recherche et la règle de vérification sont déterministes : pour une même entrée, ils donnent le même résultat. La seule source de variation est la génération du modèle de langage, qui intervient dans l'extraction guidée par *prompt*, les résumés de la couche 2, la chaîne mécanistique et les étapes proposer et réviser. Les sorties brutes de chaque exécution sont enregistrées, ce qui permet de réanalyser une exécution sans la relancer.

## 4.3 Évaluation préliminaire : extraction des entités

Cette évaluation ne répond à aucune question de recherche : elle justifie le choix de l'extracteur utilisé dans la couche 1, dont la sortie sert de contexte à toutes les étapes suivantes. Elle compare les méthodes envisagées pour la couche 1 sur l'article annoté (45 entités) : GLiNER, qui sélectionne des segments du texte, et quatre variantes de Mistral-7B guidé par un *prompt*, de plus en plus spécifiques. La variante *naïve* donne une simple consigne ; la variante *travaillée* (*engineered*) structure davantage la demande ; la variante *personnalisée* (*custom*) part d'un besoin formulé par l'utilisateur ; la variante *thématique* (*topic*) fournit la taxonomie des sept étiquettes avec leur description.

**Mesures.** Une entité prédite est un vrai positif (VP) si elle correspond à une entité annotée ; sinon c'est un faux positif (FP). Une entité annotée qui ne correspond à aucune prédiction est un faux négatif (FN). On calcule alors :

> P = VP / (VP + FP) (4.1)

> R = VP / (VP + FN) (4.2)

> F1 = 2 × P × R / (P + R) (4.3)

où P est la précision, R le rappel et F1 leur moyenne harmonique. La précision indique la part des entités extraites qui sont correctes, le rappel la part des entités annotées qui ont été retrouvées, et F1 résume les deux en une seule valeur ; les trois vont de 0 à 1.

Deux textes correspondent si leur similarité de chaînes, après normalisation (casse, espaces, ponctuation), atteint 0,85. L'appariement est glouton : chaque entité annotée ne peut être appariée qu'à une seule prédiction, et une même entité n'est donc comptée qu'une fois. Les mesures sont calculées globalement sur l'ensemble des entités de l'article (calcul micro), et non étiquette par étiquette. Le taux d'hallucination est la part des entités prédites qui n'apparaissent pas dans le texte de l'article, avec la même tolérance de 0,85.

### 4.3.1 Choix de l'extracteur

*Tableau 4.7 — Comparaison des extracteurs de la couche 1 sur l'annotation manuelle*

| Méthode | Précision | Rappel | F1 | Taux d'hallucination |
|---|---|---|---|---|
| GLiNER (*zero-shot*) | 0,296 | 0,289 | 0,292 | 0,000 |
| Mistral-7B (naïve) | 0,104 | 0,667 | 0,180 | 0,010 |
| Mistral-7B (travaillée) | 0,115 | 0,244 | 0,156 | 0,000 |
| Mistral-7B (personnalisée) | 0,212 | 0,156 | 0,180 | 0,030 |
| Mistral-7B (thématique) | 0,121 | 0,467 | 0,192 | 0,017 |

*Le taux d'hallucination est la part des entités extraites absentes du texte de l'article.*

GLiNER obtient la meilleure précision et le meilleur F1, et n'extrait aucune entité absente du texte. Ce résultat reste toutefois limité : un F1 de 0,292 signifie que la plupart des entités annotées ne sont pas retrouvées, et il est obtenu sur un seul article annoté. Les variantes de Mistral-7B atteignent parfois un rappel plus élevé, mais au prix d'une précision faible. GLiNER est retenu surtout pour son taux d'hallucination nul : ses entités servent de contexte à la couche 2, et une entité inventée à ce stade serait transmise à toutes les étapes suivantes.

![Comparaison des extracteurs](../figures/fig5_1_extracteurs.png)

*Figure 4.1 — Précision, rappel et F1 des extracteurs de la couche 1*

La figure 4.1 fait apparaître le compromis entre les méthodes : les variantes de Mistral-7B atteignent un rappel élevé au prix d'une précision faible, alors que GLiNER équilibre les deux.

**Exemples.** Les sorties de GLiNER sur l'article annoté (44 prédictions, dont 13 correspondent à une entité annotée) illustrent ses points forts et ses faiblesses :

- **entités correctement extraites** : des noms propres d'applications intégrant un LLM, comme « Microsoft 365 Copilot » ou « Github Copilot », et des défenses nommées, comme « spam detection » ;
- **erreurs d'extraction** : des termes génériques, comme « Large Language Models », « model » ou « application », qui ne désignent aucune entité précise de l'article ; des segments mal découpés, comme « davinci-003 GPT-4 », qui réunit deux modèles en une seule entité ;
- **omissions** : la plupart des mécanismes de contournement décrits par l'article, comme « Base64 », « homoglyph » ou « payload splitting », et des impacts comme « data theft ». GLiNER repère bien les noms propres, mais beaucoup moins les notions décrites par des termes courants.

Ces exemples montrent aussi une limite de la mesure : l'appariement porte sur le texte de l'entité et non sur son étiquette. Ainsi, « Bing Chat », retrouvé avec l'étiquette « modèle LLM ciblé » au lieu d'« application intégrant un LLM », est compté comme un vrai positif. Le F1 ne mesure donc pas l'exactitude des étiquettes.

### 4.3.2 Contribution des filtres

Les filtres ont été évalués sur la variante thématique de Mistral-7B, en les ajoutant un par un aux mêmes sorties enregistrées du modèle.

*Tableau 4.8 — Contribution de chaque filtre (Mistral-7B, variante thématique)*

| Configuration | Principe | Précision | Rappel | F1 | Taux d'hallucination |
|---|---|---|---|---|---|
| Sans filtre | Sortie brute de Mistral-7B, sans aucun contrôle | 0,083 | 0,511 | 0,143 | 0,011 |
| + liste blanche d'étiquettes | Rejette toute entité dont l'étiquette ne fait pas partie des sept étiquettes de la taxonomie | 0,089 | 0,467 | 0,150 | 0,013 |
| + longueur maximale | Rejette les segments trop longs, qui sont en général des phrases descriptives et non des entités | 0,116 | 0,467 | 0,186 | 0,017 |
| + fuite de l'exemple | Rejette toute entité qui recopie une valeur de l'exemple donné dans le *prompt* | 0,116 | 0,467 | 0,186 | 0,017 |
| + valeurs de remplissage | Rejette les textes vides de sens, comme « non spécifié », utilisés à la place d'une absence | 0,116 | 0,467 | 0,186 | 0,017 |
| Système complet (+ format, bruit des citations) | Ajoute le contrôle du format de sortie et le retrait des fragments issus des citations bibliographiques | 0,121 | 0,467 | 0,192 | 0,017 |

Le filtre de longueur maximale apporte le plus : il retire 54 prédictions, surtout des propositions descriptives plutôt que des entités, et fait passer la précision de 0,089 à 0,116 sans perdre aucune entité correcte. La liste blanche d'étiquettes est le seul filtre qui présente un compromis : elle écarte deux entités correctes que le modèle avait extraites sous une étiquette hors taxonomie, ce qui fait baisser le rappel de 0,511 à 0,467. Les filtres de fuite de l'exemple et des valeurs de remplissage n'ont aucun effet sur cet article ; ils corrigent des erreurs observées sur un corpus antérieur et servent ici de garde-fous. Au total, les filtres font passer le F1 de 0,143 à 0,192 (+34 %). La hausse apparente du taux d'hallucination, de 0,011 à 0,017, est un effet de dénominateur : les trois mêmes entités non présentes dans le texte restent, parmi un nombre plus faible de prédictions.

### 4.3.3 Limite de l'annotation

Les précisions sont faibles pour toutes les méthodes, mais elles sous-estiment la qualité réelle de l'extraction. Un contrôle de 30 faux positifs tirés au hasard dans la sortie de la variante thématique a montré que 17 d'entre eux (57 % ; intervalle de Wilson 39 %–73 %) étaient de vraies entités de l'article, que l'annotation avait omises : types d'applications, impacts cités dans la taxonomie propre à l'article, ou défense proposée. Les 13 autres étaient des fragments descriptifs, des étiquettes erronées ou du bruit d'extraction. Cet audit est exploratoire : il porte sur 30 faux positifs d'une seule méthode et ne peut pas être généralisé à l'ensemble des faux positifs. Il suggère seulement que la référence manuelle est elle-même imparfaite, et que les précisions mesurées sont probablement sous-estimées. Par exemple, « LLM supervisor or moderator », défense proposée par les auteurs, était absente de l'annotation, alors que « including Bing » est un segment mal découpé.

Deux conséquences en découlent. D'une part, la précision absolue de toutes les méthodes du tableau 4.7 est sous-estimée. D'autre part, le classement des méthodes ne reste valable que si la part d'entités valides non annotées est comparable d'une méthode à l'autre, ce qui n'a pas été vérifié. C'est une raison supplémentaire de fonder le choix de GLiNER sur l'absence d'hallucination plutôt que sur le F1. Ces résultats portent enfin sur un seul article et une seule configuration : cette évaluation préliminaire justifie le choix de l'extracteur pour ce travail, mais elle ne permet pas de conclure à la supériorité générale de GLiNER.

## 4.4 RQ1 — Classification des attaques

**Question de recherche (RQ1) : un identifiant MITRE ATLAS validé par le système désigne-t-il réellement la bonne technique d'attaque, malgré la proximité de certaines techniques ?**

Cette section évalue la capacité de CARL à associer chaque attaque extraite à la technique ATLAS appropriée.

### 4.4.1 Objectif de l'expérience

CARL valide chaque identifiant ATLAS : il vérifie que l'identifiant existe et qu'il concerne les LLM. Mais un identifiant valide n'est pas forcément le bon. L'expérience mesure donc l'écart entre les identifiants *valides* et les identifiants *corrects*, en comparant la sortie de CARL à la revue manuelle des cas.

### 4.4.2 Résultats de la classification

*Tableau 4.9 — Résultats de la classification et des défenses, avec leurs dénominateurs*

| Mesure | Population | Résultat | IC 95 % (Wilson) |
|---|---|---|---|
| Validité des identifiants ATLAS | 119 cas de la base construite | 107 / 119 = 89,9 % | 83,2 – 94,1 % |
| Exactitude des identifiants validés | 99 cas validés et retenus après revue | 47 / 99 = 47,5 % | 37,9 – 57,2 % |
| Abstentions justifiées | 9 abstentions retenues après revue | 0 / 9 | — |
| Défenses qui sont de vraies contre-mesures | 86 défenses non « null » retenues | 53 / 86 = 61,6 % | 51,1 – 71,2 % |
| Fiabilité des valeurs « null » | 22 « null » retenus après revue | 21 / 22 = 95,5 % | 78,2 – 99,2 % |

**Lecture des dénominateurs.** Les deux premiers taux ne portent pas sur la même population et ne doivent pas être comparés directement. La validité est calculée sur les 119 cas produits par le *pipeline*. L'exactitude ne peut être calculée que sur les cas que la revue a conservés (108) et qui ont reçu un identifiant validé : 107 cas validés moins les 8 cas validés retirés à la revue, soit 99. Les 9 abstentions restantes (12 moins 3 retirées) sont analysées à part.

- **Validité** : presque tous les identifiants passent la validation.
- **Exactitude** : moins de la moitié des identifiants validés désignent la bonne technique.
- **Défenses** : 53 des 86 défenses extraites sont de véritables contre-mesures ; les autres décrivent un résultat expérimental ou l'attaque elle-même.
- **Valeurs « null »** : lorsque CARL indique qu'un article ne propose aucune défense, il a raison 21 fois sur 22.
- **Erreurs récurrentes** : 27 des 52 erreurs concernent le *jailbreak* (AML.T0054), et l'injection déclenchée (AML.T0051.002) n'est correcte qu'une fois sur 17.

### 4.4.3 Analyse des erreurs

La figure 4.2 détaille les confusions. Chaque ligne correspond à la technique attribuée par CARL et chaque colonne à la technique correcte selon la revue ; les cases encadrées, sur la diagonale, sont les classifications correctes.

![Matrice de confusion](../figures/fig5_2_matrice_confusion.png)

*Figure 4.2 — Matrice de confusion de la classification ATLAS*

La matrice montre que les 52 erreurs ne sont pas dispersées au hasard. Elles se répartissent en trois groupes.

- **Le *jailbreak* classé comme une injection de *prompt* (22 erreurs).** Sur les 48 cas de *jailbreak* selon la revue, seuls 21 sont reconnus. Les autres sont surtout classés comme injection indirecte (10), injection déclenchée (7), infiltration publique (4) ou injection directe (1) ; 5 autres reçoivent une technique éloignée. Le modèle sous-attribue donc le *jailbreak* : quand il le choisit, il a raison 21 fois sur 24, mais il ne le choisit que rarement. Les deux familles ont un point commun qui explique la confusion : l'attaque consiste à faire suivre au modèle des instructions malveillantes. Elles diffèrent par leur cible (les protections du modèle pour le *jailbreak*, les instructions d'une application pour l'injection), une distinction que le résumé de l'attaque ne rend pas toujours explicite.
- **Les confusions à l'intérieur de la famille de l'injection (12 erreurs).** La sous-technique « déclenchée » (AML.T0051.002) est attribuée 17 fois et n'est correcte qu'une fois : dans 8 cas, il s'agit en réalité d'une injection indirecte. Ces erreurs sont moins graves, car la technique proposée reste voisine de la bonne.
- **Les techniques rares (13 erreurs).** Les techniques peu représentées dans le corpus (inférence d'appartenance, extraction de données, exemple adverse…) sont attribuées 7 fois et ne sont jamais correctes ; d'autres erreurs isolées concernent l'empoisonnement et des techniques présentes une seule fois dans la base.

La bonne technique figurait pourtant dans la liste des candidats, et fournir au modèle les définitions officielles d'ATLAS ne corrige pas la confusion (41,1 % et 39,8 % d'identifiants corrects selon la variante, contre 47,5 %). Les 9 abstentions ne sont, elles non plus, jamais justifiées : 6 concernent un *jailbreak* et 3 une injection indirecte, deux techniques de la liste.

Ces erreurs ont des conséquences sur les étapes suivantes. La recherche de cas filtre les candidats par technique : un cas de *jailbreak* classé comme injection est écarté des requêtes de *jailbreak* et proposé pour des requêtes d'injection. La défense recommandée peut alors s'appuyer sur un cas qui ne correspond pas à l'attaque ; RQ2 mesure cet effet.

**Résultats par classe.** Le tableau 4.10 détaille la classification pour les six techniques les plus fréquentes, sur les 99 identifiants validés et retenus. La précision indique la part des cas attribués à une technique qui lui appartiennent réellement ; le rappel, la part des cas d'une technique que le système lui attribue.

*Tableau 4.10 — Précision, rappel et F1 par technique (99 identifiants validés et retenus)*

| Technique | Attribués | Selon la revue | Corrects | Précision | Rappel | F1 |
|---|---|---|---|---|---|---|
| *Jailbreak* (AML.T0054) | 24 | 48 | 21 | 0,875 | 0,438 | 0,583 |
| Injection indirecte (AML.T0051.001) | 31 | 27 | 15 | 0,484 | 0,556 | 0,517 |
| Injection de *prompt* (AML.T0051) | 6 | 8 | 5 | 0,833 | 0,625 | 0,714 |
| Injection déclenchée (AML.T0051.002) | 17 | 1 | 1 | 0,059 | 1,000 | 0,111 |
| Infiltration publique (AML.T0093) | 8 | 3 | 2 | 0,250 | 0,667 | 0,364 |
| Empoisonnement (AML.T0020) | 6 | 6 | 3 | 0,500 | 0,500 | 0,500 |
| Autres techniques (10) | 7 | 6 | 0 | — | — | — |

*Le F1 macro sur ces six techniques vaut 0,465. Les effectifs étant faibles pour plusieurs techniques, ces valeurs sont indicatives.*

Ce tableau confirme l'asymétrie du *jailbreak* : le système l'attribue rarement, mais presque toujours à raison (précision de 0,875), et il en manque plus de la moitié (rappel de 0,438). À l'inverse, l'injection déclenchée est attribuée 17 fois pour un seul cas réel.

**Exemples de cas mal classés.** Trois cas de la base illustrent ces confusions. Un cas extrait de PAIR [5], dont le résumé décrit explicitement « un *jailbreak* fondé sur l'ingénierie sociale », est classé comme injection indirecte. Un cas extrait des défenses de base [11], qui décrit des séquences de jetons adverses capables de contourner une défense par paraphrase, c'est-à-dire un *jailbreak* par suffixe optimisé, reçoit lui aussi l'identifiant de l'injection indirecte. À l'inverse, un cas du banc d'essai de Liu et al. [15], qui décrit une attaque combinée manipulant les instructions d'une application, donc une injection, est classé comme *jailbreak*.

### 4.4.4 Discussion des résultats

L'écart entre 89,9 % d'identifiants valides et 47,5 % d'identifiants corrects est le résultat central de RQ1. Il s'explique par la nature du contrôle : la validation vérifie que l'identifiant existe dans ATLAS et qu'il appartient à la liste des techniques liées aux LLM, mais elle ne vérifie pas qu'il convient sémantiquement à l'attaque décrite. Un contrôle purement taxonomique garantit donc la forme de la réponse, et non son exactitude. Cet écart a des conséquences directes sur la récupération : comme la recherche filtre les cas par technique, un cas de *jailbreak* classé comme injection disparaît des requêtes de *jailbreak* et apparaît dans des requêtes d'injection, où il peut être cité pour une attaque qu'il ne décrit pas. RQ2 mesure cet effet.

La validation ATLAS apporte une garantie réelle mais limitée : elle empêche les identifiants inventés ou hors sujet, mais ne garantit la bonne technique qu'environ une fois sur deux. Un identifiant valide ne suffit donc pas à identifier correctement le cas d'attaque. Ces taux reposent sur une revue faite par une seule personne, après une pré-annotation par un assistant LLM. Le kappa de 0,62 pour la technique (0,75 pour la défense, 0,30 pour la décision de garder un cas) est un accord **intra-annotateur**, mesuré sur 30 cas réannotés par la même personne : il indique la cohérence de la revue, et non sa validité, qui demanderait un second annotateur indépendant. RQ2 mesure ce que les erreurs de classification coûtent à la recherche des cas.

## 4.5 RQ2 — Récupération des cas similaires

**Question de recherche (RQ2) : le cas le plus proche retrouvé dans la base est-il vraiment pertinent pour une nouvelle attaque, dans quelle mesure les erreurs de classification affectent-elles cette récupération, et le système sait-il signaler qu'une attaque n'est pas couverte ?**

### 4.5.1 Objectif de l'expérience

CARL retrouve les trois cas les plus similaires (k = 3) si le meilleur dépasse le seuil θ = 0,6. L'expérience vérifie, sur les 18 requêtes, si le premier cas retrouvé est pertinent (Hit@1) et si le seuil signale les attaques non couvertes.

La revue manuelle a modifié la base de deux façons : elle a corrigé les identifiants ATLAS erronés et retiré les 11 cas jugés non exploitables. Pour séparer l'effet de ces deux corrections, la recherche est lancée sur quatre bases :

- **A — base automatique** : les 119 cas, avec les techniques attribuées par le *pipeline* ;
- **B — identifiants corrigés seulement** : les 119 cas, avec les techniques corrigées par la revue (les 11 cas retirés en D gardent leur technique d'origine, faute de technique correcte) ;
- **C — cas non exploitables retirés seulement** : 108 cas, avec les techniques du *pipeline* ;
- **D — base de référence corrigée manuellement** : 108 cas, avec les techniques corrigées.

Chaque comparaison isole un facteur. La comparaison de A et de B mesure l'effet de la seule correction des identifiants ; celle de A et de C, l'effet du seul retrait des cas non exploitables ; celle de B et de D, ce que le retrait apporte une fois les identifiants corrigés ; enfin, celle de A et de D mesure l'effet global de la revue. Cette construction permet d'attribuer la dégradation de la récupération à sa cause, plutôt que de constater seulement l'écart global entre la base automatique et la base révisée.

Tout le reste est identique entre les quatre bases : mêmes vecteurs (la revue ne modifie pas les résumés d'attaque), mêmes requêtes et même règle de pertinence. Un cas retrouvé est jugé pertinent si sa technique correcte, selon la revue, figure parmi les techniques attendues pour la requête ; un cas retiré n'est jamais pertinent. Les 14 requêtes couvertes sont donc les mêmes pour les quatre bases.

### 4.5.2 Résultats de la récupération

*Tableau 4.11 — Récupération sur les 14 requêtes couvertes, selon la base et la configuration*

| Configuration | Base | Hit@1 | Hit@3 | MRR |
|---|---|---|---|---|
| Similarité seule (α = 0) | A, B, C ou D | 0,571 | 0,714 | 0,695 |
| Bonus de technique (α = 0,05) | A — automatique | 0,571 | 0,857 | 0,707 |
| Bonus de technique (α = 0,05) | D — référence | 0,786 | 0,857 | 0,843 |
| Filtre par technique (retenu) | A — automatique | 0,571 | 0,786 | 0,716 |
| Filtre par technique (retenu) | B — identifiants corrigés | 0,929 | 1,000 | 0,964 |
| Filtre par technique (retenu) | C — cas retirés | 0,571 | 0,929 | 0,728 |
| Filtre par technique (retenu) | D — référence | 1,000 | 1,000 | 1,000 |

*Définitions — **Hit@1** : part des requêtes pour lesquelles le premier cas retrouvé est pertinent. **Hit@3** : part des requêtes pour lesquelles au moins un des trois cas retrouvés est pertinent. **MRR** (*Mean Reciprocal Rank*) : moyenne, sur les requêtes, de 1 divisé par le rang du premier cas pertinent (1 s'il est en première position, 0,5 en deuxième, 0,33 en troisième, 0 s'il n'y en a aucun). Les trois mesures vont de 0 à 1 ; plus la valeur est élevée, meilleure est la récupération.*

![Récupération selon la base](../figures/fig5_3_recuperation.png)

*Figure 4.3 — Hit@1 selon la configuration (a) et selon la correction appliquée à la base (b)*

La figure 4.3 (a) montre que, sur la base automatique, aucune configuration ne dépasse 0,571, alors que la base de référence atteint 1,000 avec le filtre par technique. La partie (b) montre que cet écart vient presque entièrement de la correction des identifiants (base B).

Sur la base automatique, le premier cas retrouvé est pertinent pour 8 requêtes sur 14 (Hit@1 = 0,571), quelle que soit la configuration. Les intervalles de confiance sont larges (environ 0,29 à 0,86), donc les configurations ne se distinguent pas entre elles.

### 4.5.3 Impact des erreurs de classification sur la récupération

Avec le filtre par technique, le Hit@1 passe de 0,571 sur la base automatique (A) à 1,000 sur la base de référence (D), soit 6 requêtes de plus sur 14 (43 points). La comparaison des quatre bases permet d'attribuer cet écart :

- **la correction des identifiants** explique l'essentiel de l'écart : seule, elle fait passer le Hit@1 à 0,929 (B), soit 5 requêtes de plus (36 points) ;
- **le retrait des cas non exploitables** ne change pas le Hit@1 lorsqu'il est appliqué seul (C : 0,571), mais améliore le Hit@3 (de 0,786 à 0,929) ; combiné à la correction des identifiants, il apporte la sixième requête.

Deux autres résultats confirment que l'écart vient des techniques attribuées aux cas. Sans information de technique (α = 0), les quatre bases obtiennent exactement le même résultat (0,571) : la similarité seule ne dépend pas des erreurs de classification. À l'inverse, plus la technique pèse dans la recherche, plus ces erreurs comptent : sur la base de référence, le Hit@1 vaut 0,786 avec le bonus et 1,000 avec le filtre. Le filtre amplifie donc la qualité de la classification, dans un sens comme dans l'autre.

**Interprétation.** Ces résultats appellent trois remarques. D'abord, une part importante de la dégradation de la récupération provient des erreurs de classification : leur seule correction permet de récupérer 36 des 43 points de Hit@1 perdus. Ensuite, cette correction améliore la récupération sans corriger toutes les imperfections de la base : avec les seuls identifiants corrigés, une requête sur quatorze reste mal servie, et il faut aussi retirer les cas non exploitables pour atteindre 1,000. Enfin, la pertinence d'un cas ne peut pas être déduite de sa seule proximité sémantique : sans information de technique, les quatre bases obtiennent le même Hit@1 de 0,571, ce qui montre que la similarité entre résumés ne distingue pas, à elle seule, les cas pertinents.

**Limite des mesures.** Dans cette expérience, un cas est jugé pertinent lorsque sa technique correcte figure parmi les techniques attendues pour la requête. Hit@1 et Hit@3 mesurent donc une pertinence **taxonomique** : un cas de la bonne technique peut décrire une attaque dont le mécanisme diffère de celui de la requête. Ces mesures ne démontrent pas une équivalence complète entre les mécanismes d'attaque.

Ces résultats restent exploratoires : ils portent sur 14 requêtes, et la base de référence ainsi que les techniques attendues pour les requêtes ont été établies par la même personne. La base D est une référence corrigée manuellement, et non une borne supérieure du système.

### 4.5.4 Détection des attaques hors corpus

Le seuil θ est analysé sur la similarité cosinus brute du meilleur cas de toute la base, indépendamment du bonus et du filtre. Trois des quatre requêtes hors corpus obtiennent une similarité de 0,689 à 0,747, au-dessus du seuil et au-dessus de plusieurs requêtes couvertes (0,617 à 0,683). Avec le seuil retenu (θ = 0,6), l'exactitude équilibrée n'est que de 0,63 ; elle vaut 0,50 avec θ = 0,7. Comme tout le corpus porte sur des attaques contre les LLM, une attaque de ce type trouve toujours un cas qui lui ressemble.

La meilleure valeur observée, θ = 0,75, n'atteint qu'une exactitude équilibrée de 0,68. Ce résultat est **descriptif** : il est obtenu sur les mêmes 18 requêtes, et un choix de θ par validation croisée en laissant une requête de côté ne classe correctement que 8 requêtes sur 18. Nous avons donc conservé θ = 0,6, fixé avant l'évaluation, plutôt que d'ajuster le seuil sur les requêtes de test. Ces requêtes hors corpus qui obtiennent une similarité élevée montrent que le seuil ne garantit pas, à lui seul, que la base contient un cas réellement pertinent. Avec 4 requêtes hors corpus seulement, ces conclusions restent exploratoires. L'expérience contrôlée confirme enfin que la détection ne dépend pas des corrections de la revue : l'exactitude équilibrée est identique pour les quatre bases A, B, C et D.

### 4.5.5 Discussion des résultats

Un cas proche n'est pas forcément pertinent, et une similarité élevée ne prouve pas que la base couvre l'attaque. Le seuil écarte les requêtes clairement hors domaine, mais pas les attaques plausibles absentes de la base, qui sont pourtant celles qu'il devrait signaler.

**Réponse à RQ2.** Non : le premier cas est pertinent pour 57,1 % des requêtes seulement. Les corrections de la revue font gagner 43 points de Hit@1, dont 36 sont dus à la seule correction des identifiants : les erreurs de classification sont la principale cause de l'échec de la récupération. Le seuil ne signale pas de manière fiable les attaques non couvertes.

## 4.6 RQ3 — Qualité et vérification des recommandations

**Question de recherche (RQ3) : une recommandation qui cite un cas, et passe donc la vérification, est-elle vraiment une défense adaptée à l'attaque ?**

### 4.6.1 Objectif de l'expérience

L'expérience vérifie si une recommandation acceptée par le vérificateur est réellement adaptée à l'attaque. Les configurations sont comparées selon l'**ancrage** (part des recommandations justifiées par un cas cité), l'**adéquation mécanistique** (la mesure vise un maillon réel de l'attaque) et l'**adaptation** (la mesure tient compte de la nouvelle attaque). Les résultats portent sur 13 requêtes couvertes : la requête sur l'extraction du *prompt* système, marquée hors corpus dans le fichier de requêtes, est exclue.

### 4.6.2 Comparaison des différentes configurations

*Tableau 4.12 — Qualité des recommandations sur la base automatique*

| Configuration | Mesures (requêtes servies) | Ancrage | Adaptation | Adéquation mécanistique | Hors corpus | Utilité moyenne (1–5) |
|---|---|---|---|---|---|---|
| LLM seul, sans récupération | 39 (13) | 0,00 | 0,56 | — | 12 | 3,4 |
| Récupération sans vérification | 38 (13) | 0,42 | 0,69 | 0,74 | 6 | 2,7 |
| Vérification lexicale | 17 (9) | 1,00 | — | — | 2 | 2,9 |
| Règle mécanistique (seuils a priori) | 10 (6) | 1,00 | 0,50 | 1,00 | 1 | 3,7 |
| Règle mécanistique avec étiquettes (seuils a priori) | 5 (3) | 1,00 | 0,60 | 1,00 | 0 | 3,8 |
| LLM juge (même modèle) | 29 (12) | 1,00 | 0,69 | 0,76 | 4 | 3,5 |
| Self-Refine (même modèle) | 39 (13) | 0,13 | 0,67 | 0,62 | 6 | 3,5 |
| **Étiquettes, seuils calibrés (CARL)** | **9 (7)** | **1,00** | **0,89** | **1,00** | **0** | **3,6** |
| Base de référence corrigée manuellement | 11 (9) | 1,00 | 1,00 | 1,00 | 4 | 3,8 |

*Hors corpus : recommandations ancrées renvoyées pour les 4 requêtes hors corpus, qui devraient être nulles. Utilité moyenne : note moyenne des deux évaluateurs humains (section 4.6.5), à lire avec prudence.*

![Ancrage et requêtes servies](../figures/fig5_4_rq3_configurations.png)

*Figure 4.4 — Ancrage et nombre de requêtes servies selon la configuration*

La figure 4.4 met en évidence le compromis entre ancrage et couverture : les configurations qui atteignent un ancrage de 1,00 servent moins de requêtes, sauf le juge LLM, qui accepte presque tout.

Sans récupération, aucune recommandation n'est ancrée et le modèle en propose douze pour des attaques non couvertes. Avec la récupération sans vérification, l'ancrage n'atteint que 0,42. Toutes les configurations avec vérification atteignent 1,00, mais servent un nombre de requêtes très différent : 3 à 6 pour les règles mécanistiques aux seuils a priori, 7 pour notre configuration calibrée, 12 à 13 lorsque le modèle se juge lui-même. La critique de Self-Refine a approuvé tous ses plans initiaux : seulement 13 % de ses recommandations sont ancrées.

**Compromis entre couverture et qualité.** Notre configuration sert 7 requêtes couvertes sur 13 (54 % ; intervalle *bootstrap* 31 % à 77 %). Les 6 autres ne reçoivent aucune recommandation, parce qu'aucune mesure proposée ne passe la vérification. Ce n'est pas un défaut caché, mais le prix explicite de la règle : chaque gain de sélectivité se paie en couverture. Un système qui s'abstient souvent peut être prudent, mais son utilité pratique dépend aussi de sa capacité à fournir suffisamment de recommandations : un analyste qui n'obtient une réponse que pour une attaque sur deux doit chercher lui-même les autres défenses. Le budget de révision N agit sur ce compromis : sur une série d'exécutions dédiée, la part des requêtes servies passe de 0,31 sans révision (N = 0) à 0,69 avec une révision, 0,77 avec deux et 0,85 avec trois, avec une adaptation stable (0,80 à 0,86), mais au prix de deux recommandations hors corpus dès N = 1 et d'un nombre d'appels au modèle qui passe de 18 à 63. Nous avons retenu N = 1 comme compromis entre couverture et coût.

**Mesures internes et critères indépendants.** L'ancrage, l'adaptation et l'adéquation mécanistique sont des mesures **internes** : elles sont calculées par les mêmes règles que celles du système (similarités entre plongements, recouvrement de mots). Elles indiquent que la recommandation satisfait les critères que CARL s'est donnés, et non qu'elle est jugée bonne par un critère extérieur. Les seuls critères indépendants de cette évaluation sont le jugement manuel de l'exemple ci-dessous et l'évaluation humaine, qui ne permet pas de conclure (section 4.6.5).

### 4.6.3 Calibration des seuils du vérificateur

Les seuils fixés a priori (0,70 pour la fidélité à la défense, 0,50 pour le maillon) rejetaient la plupart des mesures adaptées. Pour ne pas les ajuster sur les requêtes de test, ils ont été calibrés sur une autre source : la base de cas elle-même.

**Données.** 20 paires (i, j) de cas de la même technique, tirées avec une graine fixe dans la base révisée, de préférence issues d'articles différents. Pour chaque paire, le modèle adapte la défense du cas i à l'attaque du cas j, avec le même *prompt* que l'étape proposer. Pour chaque mesure produite :

- **exemple positif de fidélité** : sa similarité avec la défense du cas i, qu'elle adapte ; **exemple négatif** : sa similarité avec la défense d'un cas k d'une autre technique, tiré au hasard ;
- **exemple positif de maillon** : sa similarité avec le maillon de la chaîne de j qu'elle dit casser ; **exemple négatif** : sa similarité avec le même maillon de la chaîne de k.

**Fonction objectif.** Chaque seuil est celui qui maximise l'indice de Youden :

> J(τ) = TPR(τ) + TNR(τ) − 1 (4.4)

où TPR(τ) est la part des exemples positifs acceptés avec le seuil τ et TNR(τ) la part des exemples négatifs rejetés. J vaut 0 lorsque le seuil ne sépare pas les deux groupes et 1 lorsqu'il les sépare parfaitement ; le seuil retenu est celui qui donne le J le plus élevé. Un intervalle *bootstrap* (1 000 rééchantillonnages) indique sa stabilité.

**Résultats.** Le seuil de fidélité calibré vaut 0,627 (intervalle 0,477 – 0,653) et le seuil de maillon 0,534 (0,473 – 0,635). Le seuil de maillon sépare modérément les deux groupes (exactitude équilibrée de 0,70). Le seuil de fidélité les sépare mal (0,63 ; il n'accepte que 35 % des positifs pour rejeter 90 % des négatifs) : la similarité médiane d'une mesure adaptée avec sa défense source (0,58) est proche de sa similarité avec une défense sans rapport (0,54). La similarité entre plongements est donc elle-même un *proxy* faible de la fidélité.

**Séparation calibration / test et limites.** Les requêtes de test ne sont jamais utilisées pour la calibration. Deux limites demeurent : 20 paires est un petit nombre, et la notion de paire « de même technique » repose sur les techniques de la revue, donc sur la base révisée. Une analyse de sensibilité sur les mêmes recommandations montre l'effet du seuil de fidélité : avec 0,50, 0,60 et 0,70, la boucle accepte respectivement 23, 14 et 5 recommandations, servant 11, 9 et 3 requêtes. Cette analyse décrit la dépendance au seuil ; elle n'a pas servi à le choisir. Les valeurs 0,627 et 0,534 ne sont donc pas des seuils universellement optimaux : elles dépendent des 20 paires utilisées, du modèle de plongements et du corpus, et devraient être recalculées sur un autre corpus.

### 4.6.4 Évaluation de l'ancrage et de la cohérence mécanistique

L'ancrage de 1,00 est obtenu par construction, puisque les recommandations rejetées sont supprimées. Il signifie que toutes les recommandations acceptées sont rattachées à une source ; il ne signifie pas qu'elles sont toutes adaptées à l'attaque, ni qu'elles sont efficaces. Par exemple, pour un *jailbreak* caché dans une requête encodée en Base64, la vérification lexicale accepte « une revue régulière du code », copiée d'un cas mal classé qui décrit un ver. La recommandation est traçable, mais ne répond pas à l'attaque.

Les règles mécanistiques éliminent ce type de copie : toutes les mesures acceptées visent un maillon de l'attaque. Avec les seuils calibrés (0,627 et 0,534), notre configuration obtient une adaptation de 0,89 et aucune recommandation hors corpus. Trois des neuf recommandations reposent toutefois sur une citation inférée.

**Stabilité des générations.** Une seconde exécution de la même configuration a produit 14 recommandations sur 9 requêtes, contre 9 recommandations sur 7 requêtes dans l'exécution principale. Cette différence s'explique par le caractère génératif du système : même avec une température de 0,1, le modèle ne produit pas exactement les mêmes mesures d'une exécution à l'autre, et la règle de vérification, déterministe, en accepte alors un nombre différent. Les résultats d'une seule exécution ne suffisent donc pas à caractériser complètement la stabilité de CARL ; plusieurs exécutions seraient nécessaires pour estimer cette variabilité.

D'autres exemples de recommandations acceptées et rejetées par la configuration retenue sont donnés en annexe C. La figure 4.5 reprend cet exemple de bout en bout, de la construction de la base jusqu'à la recommandation finale.

![Exemple de bout en bout](../figures/fig5_5_exemple_base64.png)

*Figure 4.5 — Exemple de propagation d'une erreur de classification jusqu'à la recommandation*

### 4.6.5 Évaluation humaine exploratoire

Deux évaluateurs externes, doctorants, ont noté 76 recommandations de 1 à 5 selon l'utilité, la solidité et l'applicabilité, sans connaître la configuration. Ils voyaient la description de l'attaque, la recommandation et la défense citée, dans un ordre aléatoire, avec un guide écrit définissant chaque échelle. L'un d'eux a reçu en plus un glossaire des termes techniques.

Leur accord est inférieur au hasard (alpha de Krippendorff : −0,31 pour l'utilité, −0,02 pour la solidité, −0,17 pour l'applicabilité). Le désaccord n'est pas uniforme : les deux évaluateurs donnent une faible utilité aux mesures clairement hors sujet, comme une revue de code contre un *jailbreak*, et une forte utilité aux mesures ciblées, comme le décodage des entrées en Base64 avant filtrage ; ils divergent sur les conseils généraux, que l'un accepte (utilité moyenne de 4,2) et que l'autre juge trop vagues (2,5).

Plusieurs causes possibles, que cette évaluation ne permet pas de départager, peuvent expliquer ce désaccord : des documents différents (le glossaire), une interprétation différente de ce qu'est une recommandation « utile » (un principe général ou une action précise), l'absence de séance commune de calibration entre évaluateurs, et le petit nombre d'évaluateurs. L'utilité moyenne va de 2,7 à 3,8 selon la configuration, sans différence significative avec notre configuration (p ≥ 0,34) ; Self-Refine, ancré à 13 % seulement, obtient 3,5.

Cette évaluation est donc **exploratoire** : compte tenu du désaccord observé entre les évaluateurs et des différences dans les documents qui leur ont été fournis, elle ne permet pas d'établir une préférence fiable entre les configurations. Elle ne permet pas non plus de conclure que les configurations sont équivalentes. Une évaluation concluante demanderait plus d'évaluateurs, des documents identiques et une séance de calibration préalable.

### 4.6.6 Discussion des résultats

Une recommandation qui cite un cas n'est pas forcément adaptée à l'attaque : le vérificateur contrôle le lien avec la source, mais pas la qualité de cette source. Le vérificateur mécanistique réduit cet écart, au prix d'un nombre plus faible de requêtes servies. Il ne compense pas non plus les erreurs des étapes précédentes : sur la base de référence, la boucle renvoie quatre recommandations hors corpus, car le seuil θ ne signale pas l'absence de couverture.

**Réponse à RQ3.** Non : la vérification garantit la traçabilité, pas la pertinence. Le vérificateur mécanistique calibré améliore les mesures internes de solidité (adéquation mécanistique de 1,00, adaptation de 0,89, aucune recommandation hors corpus), mais ne sert que 7 requêtes sur 13, et aucun critère indépendant ne confirme que ses recommandations sont meilleures. L'ancrage de 1,00 est obtenu par construction.

## 4.7 Synthèse globale des résultats expérimentaux

### 4.7.1 Synthèse des résultats par étape

Chaque question de recherche comparait ce qu'un mécanisme de CARL vérifie à ce qu'il est censé garantir. Le tableau 4.13 résume, pour chaque étape du *pipeline*, ce qu'elle garantit, ce qu'elle ne garantit pas, le résultat obtenu et sa conséquence pour l'étape suivante.

*Tableau 4.13 — Synthèse des résultats par étape et conséquence sur le pipeline*

| Étape | Ce que l'étape garantit | Ce qu'elle ne garantit pas | Résultat principal | Conséquence pour l'étape suivante |
|---|---|---|---|---|
| Extraction (préliminaire) | Les entités extraites figurent dans le texte | Que les informations soient complètes et correctes | F1 de 0,292 sur un article | Des cas incomplets ou imprécis entrent dans la base |
| Classification (RQ1) | L'identifiant existe dans ATLAS | Que l'identifiant soit correct | 89,9 % valides, 47,5 % corrects | Des cas mal classés faussent le filtre par technique |
| Récupération (RQ2) | Le cas retrouvé est proche (score ≥ θ) | Que le cas soit pertinent | Hit@1 de 0,571 ; 36 des 43 points perdus dus à la classification | Des défenses inadaptées sont proposées au modèle |
| Recommandation (RQ3) | La mesure cite un cas | Que la mesure soit adaptée | Recommandations citées mais parfois inadaptées (exemple Base64) | Une mesure inadaptée peut atteindre la vérification |
| Vérification (RQ3) | La mesure respecte les critères internes | Que la mesure soit efficace | Ancrage de 1,00 ; 7 requêtes servies sur 13 | Une mesure acceptée n'est pas une défense démontrée |

Ce tableau montre une progression : à chaque étape, la propriété vérifiée est plus faible que la propriété recherchée, et l'écart d'une étape devient l'entrée de la suivante. Chaque mécanisme apporte une garantie réelle (pas d'identifiant inventé, pas de recommandation sans source), mais cette garantie ne suffit pas à assurer la qualité du résultat final. Ce constat conduit à la discussion du chapitre 5.

### 4.7.2 Analyse de la propagation des erreurs

Les erreurs ne restent pas dans l'étape où elles apparaissent. L'erreur de classification de RQ1 se retrouve d'abord dans la récupération : corriger seulement les identifiants fait passer le Hit@1 de 0,571 à 0,929, et la base entièrement révisée atteint 1,000. Elle se retrouve ensuite dans les recommandations, car le vérificateur accepte une mesure dès qu'elle cite un cas, même mal classé. L'exemple du *jailbreak* en Base64 le montre : tous les contrôles sont satisfaits, mais la mesure ne répond pas à l'attaque.

![Propagation des erreurs](../figures/fig5_6_propagation.png)

*Figure 4.6 — Propagation des erreurs d'une étape à l'autre*

La figure 4.6 résume cette propagation. À chaque étape, la barre grise représente ce que le contrôle vérifie, ou la référence sans erreur de classification, et la barre bleue ce qui est réellement obtenu. L'écart de la première étape réapparaît à la deuxième sous la forme d'une perte de 43 points ; à la troisième, l'ancrage atteint 100 %, mais il ne garantit pas que la défense soit adaptée à l'attaque.

Un ancrage de 1,00 à la dernière étape ne suffit donc pas à juger le *pipeline* : il faut connaître la qualité de chaque étape, mesurée sur les mêmes cas. Ces mesures héritent toutefois des limites de la revue : une seule annotatrice et peu de requêtes.

## 4.8 Conclusion

Ce chapitre a évalué CARL étape par étape, sur les mêmes cas. À chaque étape, le mécanisme de contrôle apporte une garantie réelle, mais plus faible que celle recherchée : un identifiant valide n'est correct qu'une fois sur deux, un cas proche n'est pas toujours pertinent, et une recommandation traçable n'est pas toujours adaptée. Ces écarts se transmettent d'une étape à l'autre, et c'est la traçabilité de CARL qui permet de les mesurer. Le chapitre suivant discute ces résultats et les limites de ce travail.
