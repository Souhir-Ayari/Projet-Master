# Chapitre 3 — Approche proposée : CARL

## Introduction

La synthèse critique du chapitre 2 a montré que l'état de l'art fournit des composants solides, mais dispersés, et a fait apparaître cinq limites (L1 à L5). Ce chapitre présente l'approche proposée pour y répondre, CARL (*Case-based Attack Remediation for LLMs*). Il situe d'abord CARL par rapport aux travaux existants, puis présente ses objectifs et les deux contributions de ce travail. Il expose ensuite le principe du raisonnement à partir de cas sur lequel repose l'approche, son architecture globale, puis chacune de ses étapes : la construction de la base de cas, la recommandation et l'adaptation des défenses, et leur vérification. Il se termine par l'environnement de mise en œuvre.

## 3.1 Positionnement scientifique

Notre positionnement découle directement des cinq limites L1 à L5. L'état de l'art a construit des composants solides : extraire des connaissances, classer une attaque, constituer une base de vulnérabilités, produire une défense ou corriger une réponse. Notre objectif n'est pas de dépasser chacun de ces composants sur sa propre tâche, mais de les réunir dans une même approche de recommandation de défenses pour les attaques visant les LLM, puis de mesurer ce qui se passe de bout en bout lorsqu'ils sont enchaînés.

CARL aborde pour cela la recommandation de défense comme un problème de raisonnement à partir de cas. Plutôt que de laisser un modèle générer librement une défense, il lui fournit des cas d'attaques documentés, extraits de la littérature et ancrés dans MITRE ATLAS ; face à une nouvelle attaque, il retrouve les cas les plus proches, adapte leur défense, puis vérifie la recommandation avant de la proposer.

Le tableau 3.1 compare CARL aux six approches analysées au chapitre 2, selon les exigences de notre problème : la source et les attaques visées, le mode de construction, la granularité, la taxonomie, la défense produite et son contrôle, et la mesure de la propagation des erreurs. La dernière ligne indique la limite principale de chaque approche, y compris celle de CARL.

*Tableau 3.1 — Comparaison des approches de l'état de l'art avec CARL*

| Critère | CTINexus | LADDER | FALCON | TechniqueRAG | ATAG | Self-Refine | **CARL (notre approche)** |
|---|---|---|---|---|---|---|---|
| Source et attaques visées | Rapports CTI ; menaces classiques | Rapports CTI ; menaces classiques | CTI ; réseau et système | Textes CTI ; menaces classiques | Articles ; agents LLM | Non spécifique | **Articles scientifiques ; attaques contre les LLM** |
| Construction | Automatique (LLM) | Automatique (BERT) | Automatique (LLM) | Automatique (RAG) | Manuelle | — | **Automatique (GLiNER, Mistral-7B)** |
| Granularité | Entités et relations | Schémas d'attaque | Règle de détection | Technique | Vulnérabilité et procédure | — | **Mécanisme en trois maillons** |
| Taxonomie | Ontologie au choix | ATT&CK | Non précisée | ATT&CK | ATLAS | — | **ATLAS, identifiant validé** |
| Défense et contrôle | Aucune défense | Aucune défense | Règles Snort, YARA ; contrôle en partie par le modèle | Aucune défense | Aucune défense ; évaluation des risques | Révision par le même modèle | **Mesure adaptée ou « null » ; règle hors du LLM** |
| Propagation des erreurs | Non mesurée | Non mesurée | Non mesurée | Non mesurée | Non mesurée | Non mesurée | **Mesurée** |
| Limite principale | Aucune défense | ATT&CK hors LLM | Validée par le même modèle | Effet d'une erreur non mesuré | Construction manuelle | Biais d'auto-évaluation | **Classification encore faible (chapitre 4)** |

Ce tableau montre qu'aucune approche ne couvre à elle seule l'ensemble des exigences de notre problème. Les premières lignes, qui portent sur l'extraction et l'organisation des connaissances, sont relativement bien couvertes. Les dernières, qui portent sur la production d'une défense, son contrôle sans dépendre du modèle et la mesure des erreurs, le sont très peu. La colonne de CARL n'est pas présentée comme idéale : sa dernière ligne rappelle que la classification des attaques reste son étape la plus fragile, ce que le chapitre 4 mesure.

Ce positionnement place CARL au croisement des approches étudiées. Comme CTINexus et LADDER, il extrait automatiquement des connaissances structurées d'un texte ; comme TechniqueRAG, il restreint et vérifie la technique attribuée à chaque attaque ; comme ATAG, il s'appuie sur la littérature et sur MITRE ATLAS ; comme FALCON, il produit une défense ; et comme Self-Refine, il révise une réponse jugée insuffisante. Il s'en distingue toutefois sur deux points : la vérification n'est jamais confiée au modèle qui a produit la recommandation, et l'évaluation ne s'arrête pas à chaque étape prise isolément.

Par rapport à une combinaison classique de raisonnement à partir de cas, de génération augmentée par la recherche et de vérification des réponses, CARL repose sur quatre principes de conception qui lui sont propres :

- **P1 — Le cas comme unité de connaissance traçable.** La connaissance n'est pas un passage de texte quelconque, mais un cas structuré (attaque, technique ATLAS, défense, article source), construit automatiquement et cité par chaque recommandation.
- **P2 — L'abstention plutôt que l'invention.** À chaque étape, le système peut dire qu'il ne sait pas : abstention lorsque l'identifiant ATLAS n'est pas confirmé, « null » lorsque l'article ne propose aucune défense, absence de recommandation lorsque aucun cas n'est assez proche ou qu'aucune mesure ne passe la vérification.
- **P3 — La séparation entre génération et contrôle.** Le modèle propose ; une règle fixe, qui ne fait appel à aucun modèle génératif, décide.
- **P4 — L'évaluation de chaque contrôle sur les mêmes cas.** Chaque mécanisme de contrôle est évalué séparément, en comparant ce qu'il vérifie à ce qu'il est censé garantir, ce qui permet de suivre une erreur d'une étape à l'autre.

Il importe de distinguer clairement quatre niveaux dans cette approche. Les **composants réutilisés** existent déjà et ne sont pas revendiqués comme des innovations : l'extracteur GLiNER, le modèle Mistral-7B, le modèle de plongements `nomic-embed-text`, la taxonomie MITRE ATLAS et le cycle du raisonnement à partir de cas. Les **adaptations au domaine** consistent à appliquer ces composants aux attaques contre les LLM : extraction à partir d'articles scientifiques, liste restreinte de techniques ATLAS, valeur « null » explicite pour les défenses absentes. Les **mécanismes propres à CARL** tiennent à l'articulation de ces composants : chaîne mécanistique de l'attaque, adaptation guidée par le maillon visé, citation obligatoire et vérification par une règle extérieure au modèle. Enfin, les **contributions empiriques** proviennent de l'évaluation : la mesure, à chaque étape, de l'écart entre ce que vérifie un contrôle et ce qu'il est censé garantir, et la mesure de la propagation des erreurs. La nouveauté du travail se situe donc dans cette articulation méthodologique, dans la traçabilité qu'elle permet et surtout dans l'analyse de la propagation des erreurs.

## 3.2 Objectifs et contributions

### 3.2.1 Objectif général

L'objectif général de ce travail est de **concevoir et d'évaluer CARL, une approche qui transforme la littérature scientifique sur les attaques contre les LLM en recommandations de défense contextualisées et traçables, acceptées ou rejetées par un contrôle extérieur au modèle**.

Une recommandation est *contextualisée* lorsqu'elle est adaptée à l'attaque étudiée, et non une défense générique valable pour toutes les attaques. Elle est *traçable* lorsqu'elle indique le cas, la technique MITRE ATLAS et l'article sur lesquels elle repose. Le contrôle extérieur au modèle décide si elle est acceptée ; il ne prouve pas qu'elle est correcte. La section 3.2.4 précise ce que ces termes garantissent et ce qu'ils ne garantissent pas. L'objectif comporte deux volets indissociables : concevoir l'approche, mais aussi évaluer chacune de ses étapes, afin de savoir ce que ces garanties valent réellement.

### 3.2.2 Objectifs spécifiques

L'objectif général se décompose en cinq objectifs spécifiques (OS). Chacun répond à l'une des limites de l'état de l'art identifiées à la fin du chapitre 2.

**OS1 — Extraire des articles l'attaque, son mécanisme et sa défense.** Les approches comme CTINexus, LADDER ou TechniqueRAG partent de rapports CTI, qui décrivent surtout des menaces informatiques classiques. Or les attaques contre les LLM sont aujourd'hui documentées principalement dans des articles scientifiques. Le premier objectif est donc d'extraire automatiquement de ces articles une description structurée de chaque attaque, de son mécanisme et, lorsqu'elle existe, de la défense proposée par les auteurs.

**OS2 — Ancrer chaque cas dans MITRE ATLAS, et enregistrer un « null » si aucune défense n'est documentée.** MITRE ATT&CK, utilisé par LADDER et TechniqueRAG, ne couvre pas les attaques propres aux LLM comme l'injection de *prompt* ou le *jailbreak*. Le deuxième objectif est de rattacher chaque attaque extraite à une technique de MITRE ATLAS dont l'identifiant a été vérifié. Il s'agit aussi de ne pas combler artificiellement une absence d'information : si un article ne propose aucune défense, le cas l'indique explicitement par une valeur « null » plutôt que par une défense inventée par le modèle.

**OS3 — Représenter le mécanisme de l'attaque de façon structurée.** Les approches étudiées décrivent les attaques par des entités isolées ou par une technique. Ce niveau de détail ne permet pas de dire où une défense doit agir. Le troisième objectif est de décrire chaque nouvelle attaque par une chaîne de trois maillons : le **vecteur d'entrée** (par où le contenu malveillant atteint le modèle), le **contournement** (comment il franchit les protections) et l'**impact** (ce que l'attaquant obtient). Nous appelons cette représentation la *chaîne mécanistique* de l'attaque. Il s'agit d'une description structurée du mécanisme de l'attaque, produite par le modèle, et non d'une inférence causale au sens statistique : aucune relation de cause à effet n'est démontrée ni testée.

**OS4 — Recommander une défense à partir de cas similaires et l'adapter.** CTINexus, LADDER et TechniqueRAG ne produisent aucune défense. Le quatrième objectif est de recommander une mesure en retrouvant, dans la base, les cas les plus proches de la nouvelle attaque, puis en adaptant leur défense à cette attaque, en précisant quel maillon de la chaîne la mesure vient casser.

**OS5 — Contrôler hors du LLM, citer la source et évaluer chaque étape.** Dans FALCON et Self-Refine, c'est le modèle qui a produit la réponse qui juge, au moins en partie, si elle est bonne. Or un modèle qui relit sa propre réponse a tendance à l'approuver [31, 13]. Le cinquième objectif répond à cette limite par trois exigences complémentaires :

- **vérifier hors du LLM** : la décision d'accepter ou de rejeter une recommandation est prise par une règle fixe, fondée sur des calculs de similarité et des seuils, et non par un modèle. Pour une même recommandation et les mêmes cas, le verdict est toujours le même, et il ne dépend pas de l'avis du modèle qui l'a écrite. Un verdict déterministe n'est cependant pas un verdict correct : la règle peut se tromper de façon systématique ;
- **citer la source** : chaque mesure recommandée doit indiquer le cas dont elle s'inspire, donc la technique ATLAS et l'article d'origine. Un analyste peut ainsi remonter à la source et contrôler la recommandation avant de l'appliquer ;
- **évaluer chaque étape** : au lieu de juger seulement la recommandation finale, on mesure séparément, sur les mêmes cas, la qualité de l'extraction, de la classification, de la recherche et de la recommandation. On peut alors savoir à quelle étape une erreur est apparue et comment elle s'est transmise aux étapes suivantes.

Le tableau 3.2 relie chaque objectif spécifique à l'étape du *pipeline* qui le réalise, au mécanisme de contrôle associé, à l'expérience qui l'évalue et au résultat obtenu. Le lien entre les limites de l'état de l'art et les choix de CARL est donné au tableau 2.2.

*Tableau 3.2 — Des objectifs spécifiques aux expériences*

| Objectif | Étape du *pipeline* | Mécanisme de contrôle | Expérience | Résultat qui permet de l'évaluer |
|---|---|---|---|---|
| OS1 — Extraire l'attaque, son mécanisme et sa défense | Extraction (GLiNER, puis Mistral-7B) ; hors ligne | Sélection de segments du texte (GLiNER) ; « null » explicite | Évaluation préliminaire de l'extraction (4.3) | F1 de 0,292 sur un article ; fiabilité des « null » (21 sur 22) |
| OS2 — Ancrer chaque cas dans MITRE ATLAS | Validation de la technique ; hors ligne | Identifiant existant et lié aux LLM ; abstention sinon | RQ1 (4.4) | 89,9 % d'identifiants valides, 47,5 % de corrects |
| OS3 — Représenter le mécanisme de l'attaque | Chaîne mécanistique ; en ligne | Maillon visé présent dans la chaîne (condition 5) | RQ3 (4.6) | Adéquation mécanistique (mesure interne) |
| OS4 — Recommander à partir de cas similaires | Recherche et adaptation ; en ligne | Filtre par technique et seuil θ | RQ2 (4.5) | Hit@1 de 0,571 ; 36 des 43 points perdus dus aux erreurs de classification |
| OS5 — Contrôler hors du LLM et citer la source | Vérification et révision ; en ligne | Règle de vérification (équation 3.10) | RQ3 (4.6) | Ancrage de 1,00 ; 7 requêtes servies sur 13 |

### 3.2.3 Contributions

Ce travail apporte deux contributions, de nature différente.

**C1 — Contribution méthodologique : une approche de recommandation de défenses traçables.** Il s'agit de CARL lui-même. Sa base de cas est construite automatiquement à partir d'articles scientifiques ; chaque cas est rattaché à une technique MITRE ATLAS contrôlée ou porte une abstention ; l'absence de défense est enregistrée explicitement ; l'adaptation de la défense s'appuie sur la représentation structurée de la nouvelle attaque ; et l'acceptation d'une recommandation est décidée par une règle séparée de la génération. Chaque recommandation est accompagnée du cas sur lequel elle repose, de la technique ATLAS de ce cas, de l'article source et du verdict du vérificateur, ce qui permet à un analyste de la contrôler avant de l'appliquer.

**C2 — Contribution empirique et analytique : une mesure de la propagation des erreurs d'une étape à l'autre.** Chaque mécanisme de contrôle de CARL vérifie une propriété facile à contrôler, que nous appelons un *proxy*, à la place de la propriété réellement recherchée : un identifiant valide plutôt que correct, un cas proche plutôt que pertinent, une recommandation citée plutôt qu'adaptée. Nous mesurons, étape par étape et sur les mêmes cas, l'écart entre ces deux propriétés, puis la part d'une erreur qui se transmet à l'étape suivante. Cette mesure n'est possible que parce que chaque recommandation est traçable : C1 rend C2 possible.

Le tableau 3.3 distingue, pour chaque contribution, ce qui est repris de travaux existants, ce qui est adapté au domaine, ce qui relève d'un choix propre à ce travail et le résultat expérimental qui l'appuie.

*Tableau 3.3 — Nature des deux contributions*

| | C1 — Approche CARL | C2 — Mesure de la propagation des erreurs |
|---|---|---|
| Méthode réutilisée | Cycle du raisonnement à partir de cas [1] ; génération augmentée par la recherche ; restriction des techniques candidates (TechniqueRAG [14]) ; boucle proposer–réviser (Self-Refine [16]) | Évaluation séparée des composants d'un système de génération augmentée (RAGAS [8]) ; intervalles de confiance et accord inter-annotateurs |
| Adaptation au domaine | Cas extraits d'articles scientifiques sur les attaques contre les LLM ; ancrage dans MITRE ATLAS ; « null » explicite pour les défenses absentes | Critères propres aux attaques contre les LLM : exactitude de la technique ATLAS, pertinence d'un cas pour une attaque, adéquation au mécanisme de l'attaque |
| Choix original | Vérification par une règle déterministe extérieure au modèle ; adaptation guidée par le maillon que la mesure doit casser ; citation obligatoire, inférée et signalée si le modèle l'omet | Comparaison systématique de la propriété vérifiée et de la propriété visée à chaque étape, sur les mêmes cas ; expérience contrôlée isolant l'effet des erreurs de classification sur la récupération |
| Résultat expérimental (chapitre 4) | Ancrage de 1,00 et adéquation mécanistique de 1,00 pour la configuration retenue, mais 7 requêtes servies sur 13 | 89,9 % d'identifiants valides mais 47,5 % de corrects ; 36 des 43 points de Hit@1 perdus sont dus aux seules erreurs de classification |

### 3.2.4 Propriétés visées et propriétés démontrées

Quatre propriétés sont utilisées dans la suite du mémoire. Elles sont distinguées avec soin, car CARL n'en garantit qu'une partie.

*Tableau 3.4 — Propriétés d'une recommandation et ce que CARL en garantit*

| Propriété | Définition | Ce que fait CARL | Statut |
|---|---|---|---|
| Traçabilité | La recommandation indique le cas, la technique et l'article dont elle provient | Citation obligatoire, contrôlée par la règle | Garantie par construction |
| Fidélité | La recommandation reste fidèle à la défense du cas cité | Similarité entre la mesure et la défense citée supérieure à un seuil | Approchée par un *proxy* faible (section 4.6) |
| Adéquation | La recommandation vise le mécanisme de la nouvelle attaque | Maillon visé présent dans la chaîne et proche de la mesure | Approchée par un *proxy* ; non confirmée par l'évaluation humaine |
| Efficacité | La recommandation empêche réellement l'attaque | Aucun contrôle | Non évaluée, non démontrée |

Dans ce mémoire, une recommandation est dite *vérifiée* lorsqu'elle a été acceptée par la règle de contrôle ; cela signifie qu'elle est traçable et qu'elle satisfait les *proxies* de fidélité et d'adéquation, et non qu'elle est correcte ou efficace.

## 3.3 Fondements : le raisonnement à partir de cas

CARL repose sur le raisonnement à partir de cas (*Case-Based Reasoning*, CBR). Ce principe consiste à résoudre un nouveau problème en s'appuyant sur des problèmes déjà résolus, plutôt qu'en partant de zéro. Il est classiquement décrit comme un cycle en quatre étapes : retrouver les cas passés les plus semblables au nouveau problème (*Retrieve*), réutiliser leur solution (*Reuse*), la réviser pour l'adapter et la contrôler (*Revise*), puis conserver le nouveau cas pour les problèmes futurs (*Retain*) [1].

Ce choix répond directement à la question de recherche. Un analyste qui doit protéger un système fondé sur un LLM ne cherche pas une défense générée librement par un modèle, mais une défense dont il puisse retrouver l'origine. Dans le raisonnement à partir de cas, toute solution proposée est rattachée à des cas existants, eux-mêmes tirés d'articles identifiés. La traçabilité n'est donc pas ajoutée après coup : elle découle du principe même de l'approche.

### 3.3.1 Formalisation

Dans CARL, un problème est une attaque contre un LLM, et sa solution est la défense documentée dans la littérature pour cette attaque. Nous utilisons les notations suivantes.

**Corpus et base de cas.** Le corpus est un ensemble de n articles scientifiques :

> D = {d_1, d_2, …, d_n} (3.1)

où d_i désigne le i-ème article. La phase hors ligne transforme D en une base de m cas :

> B = {c_1, c_2, …, c_m} (3.2)

où c_j désigne le j-ème cas extrait des articles. Dans nos expériences, n = 14 et m = 119. Chaque cas est un enregistrement :

> c = (id, a, t, μ, y, g, src, κ) (3.3)

où id est un identifiant unique, a le résumé de l'attaque, t la technique ATLAS, μ le résumé de la défense, y le type de défense, g l'indicateur de dépendance à des produits nommés (section 3.5.5), src l'article source et κ le niveau de confiance donné par le modèle. La technique t appartient à la liste des techniques ATLAS liées aux LLM, ou vaut ⊥ (abstention) si aucun identifiant n'a été confirmé. La défense μ vaut « null » si l'article n'en propose aucune ; y et g ne sont alors pas renseignés. Chaque cas est associé à deux vecteurs, e(a) et e(μ), calculés par le modèle de plongements.

**Entrée.** Une requête est une nouvelle attaque q = (a_q, t_q), où a_q est une description en texte libre et t_q la technique ATLAS de l'attaque, si elle est connue. Dans nos expériences, t_q est fournie avec la requête : elle a été attribuée à la main lors de la rédaction des requêtes (section 4.1.3).

**Sortie.** CARL renvoie soit un plan P(q) = {r1, …, rp} de mesures, soit une abstention. Chaque mesure r comprend le texte de l'action, le cas cité c(r), le maillon ℓ(r) qu'elle prétend casser, le verdict du vérificateur et l'indication que la citation a été produite par le modèle ou inférée par le système (section 3.6.2).

**Conditions d'abstention.** Le système s'abstient à quatre niveaux : (1) l'identifiant ATLAS proposé ne passe pas la validation, et le cas reçoit t = ⊥ ; (2) le passage ne propose aucune défense, et le cas reçoit μ = « null » ; (3) aucun cas retrouvé n'atteint le seuil de similarité θ, et aucune recommandation ancrée n'est produite ; (4) aucune mesure n'est acceptée après N révisions, et la requête n'est pas servie.

### 3.3.2 Correspondance avec le cycle du raisonnement à partir de cas

Le tableau 3.5 met en correspondance les quatre étapes du cycle et les composants de CARL, et indique ce qui est évalué dans ce mémoire.

*Tableau 3.5 — Cycle du raisonnement à partir de cas et composants de CARL*

| Étape du cycle | Composant de CARL | Section | Évaluation |
|---|---|---|---|
| Mémoire de cas | Construction hors ligne de la base B | 3.5 | Évaluée (extraction, RQ1) |
| *Retrieve* | Recherche des cas similaires, seuil θ | 3.6.1 | Évaluée (RQ2) |
| *Reuse* | Proposition et adaptation de la défense | 3.6.2 | Évaluée (RQ3) |
| *Revise* | Vérification par une règle et révision | 3.7 | Évaluée (RQ3) |
| *Retain* | Ajout de cas lors de la construction hors ligne | 3.5.6 | Évaluée indirectement (base construite) |
| *Retain* dynamique | Recherche secondaire d'articles et ajout des nouveaux cas | 3.6.1 | Implémentée, non évaluée |

## 3.4 Architecture globale

Le *pipeline* de CARL se déroule en deux phases, présentées à la figure 3.1. Chaque colonne de la figure se lit de haut en bas : la limite de l'état de l'art, l'objectif spécifique qui y répond, puis l'étape qui le réalise.

![Pipeline global de CARL](../figures/fig4_1_pipeline.png)

*Figure 3.1 — Pipeline global de CARL : de chaque limite de l'état de l'art à l'étape qui y répond*

**La phase hors ligne construit la base de cas.** Elle est exécutée une seule fois pour un corpus donné, puis à nouveau lorsque de nouveaux articles sont ajoutés. Elle réalise OS1 et OS2.

- *Extraction (OS1).* Chaque article est découpé en passages. Un premier modèle, GLiNER, repère dans chaque passage les entités utiles : le vecteur d'entrée, le mécanisme de contournement, le modèle visé, l'impact, ou encore la défense citée. Un second modèle, Mistral-7B, s'appuie sur ces entités pour décider si le passage décrit une attaque concrète et, si c'est le cas, pour résumer l'attaque et la défense proposée.
- *Ancrage (OS2).* La technique attribuée à l'attaque est vérifiée dans MITRE ATLAS. Si l'article ne propose aucune défense, le cas reçoit la valeur « null » au lieu d'une défense inventée. Les cas validés forment la base de cas, dont la composition est présentée au chapitre 4.

**La phase en ligne répond à une nouvelle attaque.** Elle est exécutée pour chaque attaque soumise par un analyste, sous la forme d'une description en texte libre. Elle réalise OS3, OS4 et OS5.

- *Chaîne mécanistique (OS3).* La nouvelle attaque est décrite par ses trois maillons : vecteur d'entrée, contournement et impact.
- *Recherche de cas similaires (OS4).* CARL retrouve dans la base les trois cas les plus proches de la nouvelle attaque, à condition que le plus proche dépasse un seuil de similarité. Le modèle propose alors une ou plusieurs mesures, chacune adaptée de la défense d'un cas retrouvé et associée au maillon qu'elle casse.
- *Vérification (OS5).* Une règle déterministe, qui ne fait appel à aucun modèle génératif, vérifie chaque mesure. Si elle est acceptée, elle est renvoyée avec le cas cité. Si elle est rejetée, le modèle reçoit les raisons du rejet et propose une version révisée, elle-même vérifiée par la même règle.

Les deux phases correspondent au cycle du raisonnement à partir de cas : la phase hors ligne prépare la mémoire de cas ; la phase en ligne en réalise les étapes *Retrieve* (recherche), *Reuse* (adaptation de la défense) et *Revise* (vérification et révision). L'étape *Retain* est prévue dans l'architecture, mais elle n'est exercée dans ce travail que pour la construction hors ligne de la base, puisque la recherche complémentaire qui ajouterait de nouveaux cas est désactivée (section 3.6.1).

La figure 3.2 présente l'architecture de CARL. Elle reprend les deux phases du *pipeline* et fait apparaître les services partagés qu'elles utilisent.

![Architecture de CARL](../figures/fig4_2_architecture.png)

*Figure 3.2 — Architecture de CARL : construction hors ligne, recommandation en ligne et services partagés*

Le premier bloc, en haut, est la **construction hors ligne** (OS1 et OS2). Les articles au format PDF passent par la couche 1 (GLiNER), qui extrait les entités, puis par la couche 2 (Mistral-7B), qui résume l'attaque et la défense. L'étape de validation vérifie la technique dans MITRE ATLAS et enregistre un « null » lorsqu'aucune défense n'est proposée. Les cas extraits sont écrits dans un fichier, puis indexés avec leurs vecteurs dans la base de cas.

Le second bloc, en bas, est la **recommandation en ligne** (OS3 à OS5). Une nouvelle attaque, décrite en texte libre, est représentée par sa chaîne mécanistique. La recherche interroge la base de cas et retrouve les cas les plus proches. Le LLM local propose une mesure qui nomme le maillon qu'elle casse. La règle de vérification l'accepte ou la renvoie en révision. La réponse finale comprend la mesure et le cas cité.

À droite, les **services partagés** sont utilisés par les deux blocs : la taxonomie MITRE ATLAS, le fichier des cas extraits, la base de cas indexée, le modèle de plongements lexicaux (*embeddings*) `nomic-embed-text` et le LLM local Mistral-7B, servi par Ollama. Tous les modèles sont exécutés localement : aucune donnée n'est envoyée à un service externe.

La figure fait aussi apparaître les points où le système s'abstient (identifiant non confirmé, aucun cas au-dessus du seuil, aucune mesure acceptée) et, en pointillés, la recherche secondaire d'articles, implémentée mais non évaluée dans ce mémoire.

Les sections suivantes décrivent chaque composant, dans l'ordre du traitement.

## 3.5 Construction automatique de la base de cas

### 3.5.1 Prétraitement des articles

Le texte de chaque article est extrait du PDF, puis nettoyé : les mots collés par l'extraction sont repérés et la bibliographie est retirée. Ce dernier point est important, car une bibliographie contient de nombreux noms d'auteurs et de systèmes qui seraient sinon pris pour des entités.

Le texte est ensuite découpé en passages (*chunks*) d'environ 3 000 caractères, avec un chevauchement de 200 caractères entre deux passages consécutifs. Le découpage permet de respecter la taille d'entrée des modèles, et le chevauchement évite qu'une entité soit coupée en deux à la frontière entre deux passages. La position de départ de chaque passage dans le texte original est conservée, ce qui permet de retrouver à tout moment l'endroit exact de l'article d'où provient une information.

### 3.5.2 Couche 1 : extraction des entités

La couche 1 extrait les entités de chaque passage avec GLiNER [33], dans sa version `urchade/gliner_multi-v2.1`. GLiNER est un extracteur d'entités nommées (*Named Entity Recognition*, NER) dit *zero-shot* : on lui fournit la liste des catégories recherchées, sans entraînement spécifique, et il renvoie les segments du texte qui correspondent à ces catégories. Une entité n'est retenue que si son score de confiance atteint 0,4.

Les catégories recherchées forment une taxonomie de sept étiquettes propres aux attaques contre les LLM :

- le vecteur d'entrée ;
- le mécanisme de contournement ;
- le modèle LLM ciblé ;
- l'impact sur le modèle ;
- l'application ou le service intégrant un LLM ;
- la défense ou le garde-fou cité ;
- le nom du système ou de l'attaque proposé par les auteurs.

Les quatre premières étiquettes correspondent aux axes d'analyse d'une attaque, qui structurent aussi la chaîne mécanistique. Les trois dernières désignent des éléments concrets, souvent des noms propres, qui rendent un cas identifiable et qui servent ensuite au calcul de l'indicateur de dépendance à des produits nommés (section 3.5.5).

**Choix des paramètres.** Les sept étiquettes résultent du développement : avec les seuls axes d'analyse, GLiNER ne retenait presque aucune entité, car ces notions sont rarement exprimées par un segment court du texte. Les trois étiquettes concrètes (application, défense, nom de système ou d'attaque) désignent au contraire des noms propres réellement présents dans les articles, comme Bing Chat ou GitHub Copilot, qui rendent un cas identifiable. Le seuil de confiance de 0,4 a été fixé a priori et n'a pas été optimisé : un seuil plus bas retient davantage d'entités au prix de plus de faux positifs, un seuil plus haut produit l'effet inverse ; son influence n'a pas été mesurée dans ce travail.

Une difficulté pratique est apparue lors du développement : GLiNER ne lit qu'un nombre limité de jetons, et tronque sans avertissement la suite d'une entrée trop longue. Avec des passages de 3 000 caractères, environ un tiers de chaque passage n'était jamais lu. Chaque passage est donc lui-même parcouru par fenêtres de 200 mots, avec un chevauchement de 30 mots, afin qu'aucune partie du texte ne soit ignorée.

Une alternative a été étudiée : demander directement à Mistral-7B, par un *prompt*, d'extraire les entités. Cette approche est exposée à des erreurs qu'un extracteur comme GLiNER ne commet pas, car le modèle génère du texte au lieu de sélectionner un segment existant. Nous avons donc développé quatre filtres de validation, chacun visant une erreur observée pendant le développement :

1. une **liste blanche d'étiquettes**, qui rejette toute catégorie absente de la taxonomie ;
2. une **longueur maximale**, car les entités de ce domaine sont courtes et un segment très long indique que le modèle a recopié une phrase descriptive ;
3. un **filtre de fuite de l'exemple**, qui supprime toute entité reprenant littéralement une valeur de l'exemple donné dans le *prompt* ;
4. un **filtre des valeurs de remplissage**, qui rejette les textes du type « non spécifié » utilisés à la place d'une véritable absence.

Le choix final de GLiNER pour la couche 1 repose sur la comparaison des deux méthodes et sur la mesure de la contribution de chaque filtre, présentées à la section 4.3. Les entités extraites ne sont pas abandonnées après cette étape : elles sont transmises à la couche 2 comme contexte.

### 3.5.3 Couche 2 : résumé de l'attaque et de la défense

Pour chaque passage, accompagné de ses entités, un second appel à Mistral-7B [12], dans sa version `Mistral-7B-Instruct-v0.3`, produit un enregistrement structuré qui indique :

- si le passage décrit une attaque concrète ;
- un résumé de l'attaque en une ou deux phrases ;
- un résumé de la défense, ou une valeur « null » explicite si le passage n'en propose aucune ;
- un niveau de confiance.

Le *prompt* impose que ces résumés reposent sur le texte du passage et sur ses entités, et non sur les connaissances générales du modèle. Les mêmes règles que pour la couche 1 s'appliquent : aucune étiquette inventée et aucune valeur de remplissage à la place de « null ». Le modèle est utilisé avec une température de 0,1, ce qui limite la variabilité des réponses.

**Choix du modèle.** Mistral-7B-Instruct-v0.3 a été retenu parce qu'il s'agit d'un modèle à poids ouverts, adapté au suivi d'instructions, qui s'exécute localement sur un ordinateur personnel via Ollama : aucun article ni aucune donnée n'est envoyé à un service externe. Il est utilisé avec une température de 0,1, un délai maximal de 15 minutes par appel et une nouvelle tentative en cas d'échec.

**Sorties invalides et informations manquantes.** Lorsque la réponse du modèle n'est pas un JSON valide, une correction limitée est tentée (suppression de commentaires et de virgules superflues) ; si elle échoue, le passage est enregistré comme un échec et ne produit aucun cas. Les informations manquantes ne sont jamais complétées : une défense absente reçoit la valeur « null », et un identifiant non confirmé une abstention. La construction de la base n'est pas pour autant entièrement fiable : le chapitre 4 montre précisément que cette étape comporte des erreurs, notamment de classification.

Les sorties brutes de chaque passage sont enregistrées avant toute agrégation. Il est ainsi possible d'examiner la qualité de l'extraction indépendamment des étapes qui l'utilisent ensuite, ce qui est indispensable pour mesurer la propagation des erreurs.

### 3.5.4 Validation de la technique MITRE ATLAS

Dans sa version 5.6.0, utilisée dans ce travail, MITRE ATLAS compte 101 techniques et 69 sous-techniques, réparties en 16 tactiques [18]. Plutôt que de laisser le modèle choisir librement parmi toutes ces techniques, CARL lui présente une liste restreinte de candidats liés aux LLM : injection de *prompt* directe, indirecte et déclenchée, *jailbreak*, obfuscation de *prompt*, extraction du *prompt* système, fuite de données, empoisonnement d'un système RAG ou du contexte d'un agent, entre autres. Ce principe reprend l'idée de TechniqueRAG, appliquée ici à MITRE ATLAS. Le *prompt* rappelle aussi la différence entre des techniques voisines, par exemple entre un *jailbreak*, qui vise le modèle lui-même, et une injection de *prompt*, qui détourne une application intégrant un LLM.

L'identifiant proposé par le modèle est ensuite contrôlé en deux temps :

1. il doit être bien formé et correspondre à une technique qui existe réellement dans MITRE ATLAS, ce qui écarte les identifiants inventés ;
2. il doit appartenir à la liste des techniques liées aux LLM, ce qui écarte les identifiants réels mais sans rapport avec le cas.

Seul un identifiant qui passe ces deux contrôles est conservé. Sinon, le cas reçoit une abstention. Un point est essentiel : un échec de validation ne supprime pas le cas. Le résumé de l'attaque et celui de la défense sont conservés, car une erreur de classification ne prouve pas que le contenu extrait soit lui-même faux.

Passer ces deux contrôles montre qu'un identifiant est *valide*, c'est-à-dire bien formé et plausible pour le domaine ; cela ne montre pas qu'il est *correct* pour le cas considéré. La section 4.4 mesure l'écart entre les deux.

### 3.5.5 Indicateur de dépendance à des produits nommés

Chaque cas qui possède une défense reçoit un indicateur g, appelé *score de généralisabilité* dans le code. Il mesure en réalité une **dépendance apparente à des produits nommés** : on compte le nombre de noms distincts de fournisseurs, de produits ou d'écosystèmes propriétaires, repérés par la couche 1, qui apparaissent dans le texte de la défense, et :

> g(c) = 1 / (1 + n_c) (3.4)

où n_c est le nombre de produits ou de fournisseurs distincts nommés dans la défense μ du cas c. La formule vaut 1 lorsque la défense ne nomme aucun produit, et devient d'autant plus petite que la défense en nomme.

Une défense formulée uniquement en termes de mécanismes généraux obtient g = 1 ; une défense qui nomme un outil propriétaire obtient un score plus faible. Un cas dont la défense est « null » ne reçoit pas de score.

Cet indicateur est seulement descriptif. Il ne mesure pas si la défense s'applique réellement à d'autres systèmes, et il n'intervient ni dans la recherche des cas, ni dans l'adaptation, ni dans la vérification : il est conservé dans la base comme information pour l'analyste.

### 3.5.6 Déduplication et indexation

Un article de recherche reformule souvent son sujet à plusieurs endroits : introduction, état de l'art, discussion et conclusion. Sans précaution, chacune de ces reformulations deviendrait un cas distinct. Lors du développement, sur l'article de Greshake et al. [10], la plupart des passages étaient ainsi marqués comme décrivant une attaque, avec la même technique et des résumés qui étaient des paraphrases les uns des autres : il s'agissait d'une seule attaque, décrite plusieurs fois.

Pour éviter cette redondance, CARL conserve au plus trois cas par couple (article source, technique ATLAS), en gardant les plus spécifiques, c'est-à-dire ceux dont le résumé contient le plus d'entités concrètes. Cette déduplication est appliquée avant le calcul des vecteurs, ce qui évite aussi des appels inutiles au modèle de plongements.

Chaque cas retenu est ensuite enregistré dans la base avec un identifiant unique, sa source, le résumé de l'attaque, la technique ATLAS et son nom, le résumé et le type de la défense, l'indicateur de dépendance à des produits nommés et le niveau de confiance. La base est stockée dans un fichier au format JSONL (une ligne par cas), ce qui permet de la relire, de la corriger ou de la compléter facilement.

Le résumé de l'attaque et celui de la défense sont transformés séparément en vecteurs avec le modèle `nomic-embed-text` [21]. Ils sont séparés parce qu'ils ne servent pas au même moment : la recherche compare les attaques entre elles, tandis que la vérification compare une mesure proposée à la défense d'un cas. La base grandit de manière incrémentale : lorsqu'un nouvel article est traité, ses cas sont ajoutés sans reconstruire les autres.

## 3.6 Recommandation et adaptation

### 3.6.1 Recherche des cas similaires

Lorsqu'une nouvelle attaque q = (a_q, t_q) est soumise, CARL calcule le vecteur e(a_q) avec le même modèle de plongements que pour les cas. La proximité entre deux textes est mesurée par la similarité cosinus de leurs vecteurs u et v :

> cos(u, v) = (u · v) / (||u|| × ||v||) (3.5)

où u et v sont les vecteurs de deux textes, u · v leur produit scalaire et ||u|| la norme de u. Cette formule mesure la proximité de sens entre deux textes : plus la valeur est proche de 1, plus les textes sont proches. Dans l'architecture complète, la technique t_q est produite par les mêmes couches 1 et 2 que pour les articles ; dans nos expériences, elle est fournie avec la requête. La recherche se déroule ensuite en trois temps.

**1. Filtre par technique.** Si t_q est connue et que la base contient au moins un cas de cette technique, seuls ces cas sont candidats ; sinon, toute la base est utilisée :

> B_q = { c ∈ B : t_c = t_q } si cet ensemble n'est pas vide, et B_q = B sinon (3.6)

où t_c est la technique du cas c et t_q celle de la requête. Cette formule ne garde que les cas de la même technique que la requête, sauf si la base n'en contient aucun.

**2. Score de similarité.** Chaque cas candidat reçoit un score égal à la similarité cosinus entre son résumé d'attaque et celui de la requête, augmentée d'un bonus α lorsque les deux techniques coïncident, et plafonnée à 1 :

> s(q, c) = min(1, cos(e(a_q), e(a_c)) + α · 1[t_c = t_q]) (3.7)

où a_c est le résumé d'attaque du cas c, e(·) le vecteur d'un texte, α = 0,05 le bonus de technique et 1[t_c = t_q] vaut 1 si les deux techniques sont identiques et 0 sinon. Cette formule donne à chaque cas une note qui combine la proximité des deux attaques et l'accord de leurs techniques.

**3. Sélection et seuil.** Les k = 3 cas de B_q de score le plus élevé sont retenus, puis seuls ceux dont le score atteint le seuil θ = 0,6 sont transmis à l'étape de proposition :

> R_q = {c ∈ top_k(B_q, s) : s(q, c) ≥ θ} (3.8)

où top_k(B_q, s) désigne les k cas de B_q qui ont le score s le plus élevé, et θ le seuil de similarité. Cette formule garde au plus k cas, et seulement ceux dont le score atteint θ.

Si R_q est vide, CARL s'abstient (condition 3 de la section 3.3.1). Les trois configurations comparées à la section 4.5 se distinguent par l'usage de la technique : la *similarité seule* utilise B_q = B et α = 0 ; le *bonus de technique* utilise B_q = B et α = 0,05 ; le *filtre par technique*, retenu, utilise l'équation (3.6) et α = 0,05.

**Rôle exact du bonus.** Lorsque le filtre s'applique, tous les candidats ont la technique t_q : le bonus est le même pour tous et ne modifie pas leur classement. Lorsque le filtre ne s'applique pas, c'est qu'aucun cas n'a la technique t_q, et le bonus ne s'applique à aucun cas. Dans la configuration retenue, le bonus ne change donc jamais l'ordre des cas ; son seul effet est d'abaisser le seuil effectif sur la similarité cosinus de θ à θ − α (0,55) pour les cas de la bonne technique. Le bonus ne joue un rôle dans le classement que dans les variantes sans filtre, évaluées à la section 4.5.

**Choix des paramètres.** La valeur k = 3 est un compromis fixé a priori : elle offre au modèle plusieurs défenses entre lesquelles choisir, tout en gardant un contexte court pour un modèle de 7 milliards de paramètres. Le seuil θ = 0,6 a lui aussi été fixé avant l'évaluation, et n'a pas été ajusté sur les requêtes de test ; l'analyse de la section 4.5.4 montre qu'aucune valeur ne sépare parfaitement les attaques couvertes des attaques absentes de la base. Le filtre par technique est un choix de conception, et non un paramètre ajusté : il exploite la taxonomie pour ne comparer une attaque qu'aux cas de la même technique. Ce choix rend la recherche dépendante de la qualité de la classification, ce que RQ2 mesure.

Une similarité élevée ne suffit pas à démontrer qu'un cas est pertinent. Deux descriptions peuvent partager le même vocabulaire (modèle de langage, instructions, contournement) tout en décrivant des attaques différentes, et une attaque absente de la base trouve toujours un cas qui lui ressemble dans un corpus consacré aux attaques contre les LLM. Un score au-dessus de θ est donc seulement un indice de couverture, que l'évaluation met à l'épreuve.

Dans nos expériences, la technique ATLAS associée à chaque requête de test est une information de référence attribuée à la main, et non une prédiction produite automatiquement par CARL. Les résultats de RQ2 et de RQ3 évaluent donc la recherche et la recommandation à partir d'une technique correcte pour la requête.

L'architecture prévoit aussi un niveau de recherche secondaire, utilisé lorsque aucun cas n'atteint le seuil : une requête est construite à partir des éléments de l'attaque (famille de modèle visée, mécanisme de contournement, technique), des articles sont recherchés dans des bases académiques (Semantic Scholar, arXiv), traités par la phase hors ligne et ajoutés à la base avant une nouvelle recherche. Ce niveau est implémenté et paramétrable, mais il est **désactivé dans toutes les expériences de ce travail** : les cas où le seuil n'est pas atteint sont seulement enregistrés. Ce choix permet d'évaluer le *pipeline* principal indépendamment de toute recherche en ligne.

### 3.6.2 Représentation structurée, proposition et adaptation

À partir des cas retrouvés, la recommandation est produite par une boucle « proposer, vérifier, réviser ».

Avant de proposer, le modèle décrit la nouvelle attaque par ses trois maillons : vecteur d'entrée, contournement et impact (OS3). Cette description h = (h_entrée, h_contournement, h_impact), appelée chaîne mécanistique, est un simple texte structuré produit par le modèle ; un maillon peut être vide si le modèle ne l'identifie pas. Cette description sert ensuite à deux choses : orienter l'adaptation de la défense et permettre de vérifier que la mesure agit bien sur l'attaque.

L'étape *proposer* demande au modèle une ou plusieurs mesures, fondées uniquement sur les défenses des cas retrouvés. Chaque mesure doit :

- citer le cas dont elle s'inspire ;
- adapter la défense de ce cas à la nouvelle attaque, au lieu de la recopier ;
- indiquer le maillon de la chaîne mécanistique qu'elle casse.

En pratique, l'adaptation consiste à demander au modèle de reformuler la défense d'un cas retrouvé pour la nouvelle attaque, en nommant l'élément de cette attaque qu'elle vise et le maillon de la chaîne mécanistique qu'elle casse ; la défense d'origine n'est pas recopiée telle quelle.

Citer un cas est obligatoire. Lorsque le modèle omet la citation alors qu'il a vu les cas, CARL attribue la mesure au cas de R_q dont la défense est la plus proche, c' = argmax cos(e(r), e(μ_c)) parmi les cas dont la défense n'est pas « null », et la signale comme *citation inférée*. Elle est alors soumise aux mêmes contrôles qu'une mesure citée par le modèle. Les deux types de citation sont distingués dans la sortie et dans l'évaluation : une citation inférée montre d'où la mesure pourrait provenir, mais pas que le modèle s'est réellement appuyé sur ce cas.

Deux propriétés supplémentaires sont relevées pour chaque mesure r citant le cas c. Elles servent à l'évaluation et n'interviennent pas dans la décision :

- l'*adaptation* : r contient au moins un mot de la nouvelle attaque (description ou maillons) qui n'apparaît pas dans la défense μ_c, ce qui indique que la mesure a été reformulée pour cette attaque plutôt que recopiée ;
- l'*adéquation mécanistique* : le maillon ℓ(r) existe dans h et cos(e(r), e(h_ℓ(r))) ≥ τ_ℓ.

## 3.7 Vérification et révision

La vérification est le point central de l'approche. Elle n'est pas confiée à un modèle, mais à une règle déterministe qui s'applique aux cas retrouvés : pour une même mesure, les mêmes cas et la même chaîne, elle rend toujours le même verdict. La séparation entre génération et vérification est donc structurelle : contrairement à un modèle qui relirait sa propre réponse, une règle ne peut pas présenter le biais d'auto-évaluation observé dans les approches de type Self-Refine [31, 13]. Deux formes de vérification ont été mises en œuvre.

**La vérification lexicale.** C'est la première forme développée. Une mesure est acceptée si elle cite un cas retrouvé et si au moins 60 % de ses mots de contenu figurent dans la défense de ce cas. Cette règle garantit l'ancrage de la mesure dans un cas, mais elle a un défaut : elle récompense la recopie d'une défense existante plutôt que son adaptation à la nouvelle attaque. C'est ce défaut qui a conduit à la seconde forme.

**La vérification mécanistique.** Elle reste une règle déterministe et ne fait aucun appel à un modèle génératif. Elle compare des vecteurs obtenus avec `nomic-embed-text`. Soit r une mesure, R_q les cas retrouvés et h la chaîne de la requête. On note C(r) les cas de R_q cités par r (ou le cas inféré) dont la défense n'est pas « null », et :

> sim_déf(r) = max { cos(e(r), e(μ_c)) : c ∈ C(r) } (3.9)

où μ_c est la défense du cas c. Cette formule mesure à quel point la mesure r reste proche de la défense dont elle s'inspire ; si plusieurs cas sont cités, le plus proche est retenu.

La règle de vérification s'écrit :

> V(r, R_q, h) = 1 si les conditions 1 à 6 ci-dessous sont toutes vraies, 0 sinon (3.10)

où r est la mesure, ℓ(r) le maillon qu'elle prétend casser, h_ℓ(r) le texte de ce maillon dans la chaîne h, et τ_s et τ_ℓ les seuils de fidélité et de maillon. La règle accepte la mesure (V = 1) seulement si les six conditions suivantes sont toutes vraies ; une seule condition fausse suffit à la rejeter (V = 0) :

1. r n'est pas vide et cite au moins un cas de R_q, directement ou par citation inférée ;
2. au moins un cas cité a une défense non « null » (C(r) n'est pas vide) ;
3. sim_déf(r) ≥ τ_s, avec sim_déf défini par l'équation (3.9) : la mesure reste proche de la défense qu'elle adapte ;
4. le maillon ℓ(r) indiqué par le modèle est une étiquette reconnue (vecteur d'entrée, contournement ou impact), et non « aucun » ;
5. ce maillon existe dans la chaîne h de la requête ;
6. cos(e(r), e(h_ℓ(r))) ≥ τ_ℓ : la mesure parle bien de ce maillon.

Les seuils τ_s = 0,70 et τ_ℓ = 0,50 ont d'abord été fixés a priori, puis calibrés sur la base de cas (τ_s = 0,627, τ_ℓ = 0,534) ; la procédure de calibration et ses limites sont présentées à la section 4.6. Dans la variante « règle seule », le maillon n'est pas fourni par le modèle mais déduit par la règle : c'est le maillon le plus proche de la mesure, s'il dépasse τ_ℓ.

**La boucle proposer–vérifier–réviser.** Si une mesure est rejetée, les raisons du rejet sont transmises au modèle, qui propose une version révisée ; celle-ci est vérifiée par la même règle. L'algorithme 3.1 résume la boucle.

*Algorithme 3.1 — Boucle proposer–vérifier–réviser pour une requête q*

1. R_q ← recherche(q) ; si R_q est vide : s'abstenir et arrêter.
2. h ← chaîne(a_q) ; P ← proposer(a_q, R_q, h).
3. Pour chaque mesure r de P : inférer la citation si elle manque ; calculer V(r, R_q, h).
4. A ← mesures acceptées ; E ← mesures rejetées, avec la raison du rejet.
5. Tant que E n'est pas vide et que le nombre de révisions est inférieur à N : P' ← réviser(a_q, R_q, h, E) ; vérifier chaque mesure de P' ; ajouter les mesures acceptées à A ; E ← mesures de P' rejetées.
6. Écarter les mesures encore rejetées et les quasi-doublons ; renvoyer A, ou une abstention si A est vide.

Dans nos expériences, le nombre maximal de révisions est fixé à N = 1. Ce choix repose sur un compromis entre couverture et coût : une première révision augmente nettement la part des requêtes servies, alors que les révisions suivantes apportent un gain plus faible pour un nombre d'appels au modèle beaucoup plus élevé (section 4.6.2). Lorsque aucune mesure n'est acceptée après la révision, la requête n'est pas servie : CARL ne renvoie aucune recommandation, plutôt qu'une mesure non vérifiée. Le nombre d'itérations et le verdict accompagnent chaque recommandation.

Le tableau 3.6 précise ce que chaque vérification permet d'affirmer, et ce qu'elle ne permet pas d'affirmer.

*Tableau 3.6 — Ce que chaque vérification permet et ne permet pas d'affirmer*

| Vérification | Ce qu'elle permet d'affirmer | Ce qu'elle ne permet pas d'affirmer |
|---|---|---|
| Présence d'une citation | La mesure est rattachée à un cas, donc à une technique et à un article (traçabilité) | Que la source citée est pertinente pour l'attaque |
| Similarité lexicale (vérificateur lexical) | La mesure reprend les mots de la défense citée (proximité textuelle) | Que la mesure est fidèle au sens de la défense, ni qu'elle est adaptée |
| Similarité mécanistique (vérificateur retenu) | La mesure est proche de la défense citée et du maillon visé (compatibilité approximative) | Que la mesure interrompt réellement ce maillon (efficacité réelle) |
| Acceptation par le vérificateur | La mesure respecte les critères internes de CARL | Que la mesure est correcte ou efficace |

Un verdict déterministe n'est pas un verdict correct. La règle contrôle des similarités entre textes, qui ne sont que des indices de fidélité et d'adéquation : elle peut accepter une mesure inadaptée si celle-ci ressemble à la défense citée, et rejeter une bonne mesure formulée autrement. L'évaluation du chapitre 4 mesure cet écart.

Pour mesurer ce qu'apporte ce choix, l'évaluation compare la vérification mécanistique à plusieurs variantes : la même règle sans l'étiquette de maillon donnée par le modèle, un juge LLM utilisant le même modèle Mistral-7B, et une boucle de type Self-Refine où le modèle critique et révise sa propre réponse. Ces comparaisons sont présentées à la section 4.6.

## 3.8 Mise en œuvre

CARL est implémenté en Python. Le tableau 3.7 récapitule les composants, les outils utilisés et leurs principaux paramètres.

*Tableau 3.7 — Composants, outils et paramètres de CARL*

| Composant | Outil ou modèle | Paramètres principaux |
|---|---|---|
| Extraction du texte | Extraction PDF et nettoyage | Bibliographie retirée ; passages de 3 000 caractères, chevauchement de 200 |
| Couche 1 : entités | GLiNER (`urchade/gliner_multi-v2.1`) | 7 étiquettes ; seuil de confiance 0,4 ; fenêtres de 200 mots, chevauchement de 30 |
| Couche 2 : résumés | Mistral-7B-Instruct-v0.3 via Ollama | Température 0,1 ; « null » explicite |
| Validation ATLAS | Taxonomie MITRE ATLAS | Liste restreinte aux techniques liées aux LLM ; double contrôle ; abstention sinon |
| Base de cas | Fichier JSONL et vecteurs | Au plus 3 cas par (article, technique) ; vecteurs séparés attaque et défense |
| Plongements | `nomic-embed-text` via Ollama | Similarité cosinus |
| Recherche | Règle de classement | Filtre par technique ; α = 0,05 ; k = 3 ; θ = 0,6 ; niveau secondaire désactivé |
| Proposition et révision | Mistral-7B-Instruct-v0.3 via Ollama | Chaîne mécanistique à 3 maillons ; citation obligatoire ; N = 1 révision |
| Vérification | Règle déterministe, sans modèle génératif | Lexicale : 60 % ; mécanistique : 0,70 (défense) et 0,50 (maillon), puis calibrées |

Le même modèle, Mistral-7B, réalise donc l'extraction guidée par *prompt*, les résumés de la couche 2 et les étapes *proposer* et *réviser*. Ce choix est volontaire : il permet de comparer, à modèle constant, une vérification par une règle et une vérification par le modèle lui-même. Le seul cas où Mistral-7B joue le rôle de vérificateur est la variante « juge LLM », utilisée comme point de comparaison.

## 3.9 Conclusion

Ce chapitre a présenté CARL, l'approche proposée dans ce mémoire. Il l'a d'abord située par rapport aux travaux existants : CARL réunit extraction, ancrage dans MITRE ATLAS, adaptation et vérification hors du modèle, et mesure la propagation des erreurs entre ces étapes. Il a ensuite traduit ce positionnement en un objectif général, cinq objectifs spécifiques et deux contributions, puis décrit le *pipeline* en deux phases : une construction hors ligne, qui extrait des articles une base de cas ancrée dans MITRE ATLAS, et une recommandation en ligne, qui décrit une nouvelle attaque par sa chaîne mécanistique, retrouve les cas les plus proches, adapte leur défense et la vérifie par une règle extérieure au modèle.

Chacun des trois mécanismes de contrôle du *pipeline* vérifie une propriété plus facile que celle qui est réellement recherchée : un identifiant valide plutôt que correct, un cas proche plutôt que pertinent, une mesure traçable plutôt qu'efficace. Le chapitre suivant évalue CARL étape par étape, en mesurant pour chacun de ces mécanismes l'écart entre ce qu'il vérifie et ce qu'il est censé garantir, puis la manière dont les erreurs se propagent d'une étape à l'autre.
