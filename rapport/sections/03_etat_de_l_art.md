# Chapitre 2 — État de l'art

Le chapitre précédent a mis en évidence quatre difficultés : extraire des connaissances fiables d'articles hétérogènes, les ancrer dans une taxonomie adaptée, décrire les attaques avec une granularité suffisante et vérifier les recommandations produites. Ce chapitre présente les travaux qui se rapprochent le plus de notre problème. Nous avons retenu six approches, publiées entre 2023 et 2025, qui exploitent des textes de cybersécurité à l'aide de modèles de langage ou qui traitent d'un mécanisme que notre travail réutilise.

Ces six approches se répartissent en deux groupes. Les trois premières, CTINexus, LADDER et FALCON, partent de rapports de renseignement sur les menaces (CTI) et les transforment en connaissances structurées, voire en défenses : elles représentent la chaîne qui va du texte brut à la protection. Les trois suivantes, TechniqueRAG, ATAG et Self-Refine, ne couvrent pas toute cette chaîne, mais chacune traite une étape précise que notre approche doit également réaliser : classer une attaque dans une taxonomie, constituer une base de connaissances sur les vulnérabilités des LLM, et corriger les réponses d'un modèle. Chaque approche est analysée selon la même grille : son principe, sa méthodologie, ses contributions et résultats, et ses limites. Une synthèse critique, en fin de chapitre, confronte ensuite ces approches aux difficultés du chapitre 1 et à ce que vise notre travail. Les résultats chiffrés sont ceux rapportés par les auteurs.

Le choix de ces six approches repose sur trois critères. Elles sont récentes (2023 à 2025) ; elles exploitent des textes de sécurité à l'aide de modèles de langage, ou proposent un mécanisme que notre travail réutilise ; et, ensemble, elles couvrent chacune des étapes que CARL doit réaliser : extraire des connaissances (CTINexus, LADDER), les classer dans une taxonomie (TechniqueRAG), constituer une base sur les attaques contre les LLM (ATAG), produire une défense (FALCON) et vérifier une réponse (Self-Refine). Les nombreux travaux qui proposent une attaque ou une défense particulière contre les LLM, comme le *jailbreak* ou l'injection de *prompt*, ne sont pas retenus ici comme des approches concurrentes : ils ne cherchent pas à exploiter la littérature pour recommander des défenses, mais constituent au contraire la matière première de CARL, puisque ce sont eux qui forment son corpus (chapitre 5).

## 2.1 CTINexus : construction de graphes de connaissances CTI par apprentissage en contexte

### 2.1.1 Principe

La première approche porte sur l'étape d'extraction. CTINexus (Cheng et al., 2025) s'attaque à un problème bien connu du renseignement sur les menaces : les rapports CTI sont rédigés en langage naturel, ce qui rend difficile leur exploitation automatique, et les méthodes d'extraction classiques demandent de grandes quantités de données annotées. L'idée centrale est d'utiliser un LLM guidé par quelques exemples (apprentissage en contexte) pour extraire des connaissances d'un rapport et les organiser sous la forme d'un graphe de connaissances, sans réentraîner le modèle.

### 2.1.2 Méthodologie et techniques utilisées

L'approche enchaîne trois étapes. La première extrait des triplets de la forme entité–relation–entité à partir du texte du rapport ; les exemples fournis au LLM sont choisis de manière optimisée pour guider l'extraction. La deuxième réalise un alignement hiérarchique des entités, afin de fusionner les mentions qui désignent le même objet, par exemple un même logiciel malveillant cité sous plusieurs formes. La troisième prédit des relations à longue distance : elle identifie des nœuds centraux et infère des liens entre des sous-graphes qui restaient déconnectés, pour obtenir un graphe plus complet. L'ontologie utilisée peut être modifiée en fournissant de nouveaux exemples annotés.

### 2.1.3 Contributions et résultats

La contribution principale est un cadre de construction automatique de graphes de connaissances CTI qui fonctionne avec très peu d'annotations et s'adapte à différentes ontologies. Les auteurs l'évaluent sur des rapports CTI collectés auprès de dix plateformes et rapportent qu'il dépasse les méthodes existantes pour l'extraction de triplets, l'alignement des entités et la prédiction de relations.

### 2.1.4 Limites

CTINexus produit une représentation structurée des menaces, mais ne va pas jusqu'à la défense : le graphe décrit les acteurs, les outils et les relations, sans proposer de contre-mesure à une attaque donnée. Il porte sur des rapports CTI consacrés aux menaces informatiques classiques, et non sur les attaques visant les LLM. Enfin, les entités et relations extraites ne sont pas rattachées à une taxonomie de référence des techniques d'attaque, ce qui limite la comparaison entre rapports au niveau des techniques.

## 2.2 LADDER : extraction de schémas d'attaque reliés à MITRE ATT&CK

### 2.2.1 Principe

Là où CTINexus extrait des entités et des relations, LADDER (Alam et al., 2023) cherche à décrire le comportement de l'attaque. Il part d'un constat : le renseignement sur les menaces s'appuie souvent sur des indicateurs de compromission (IoC), comme des adresses IP ou des noms de domaine, qui perdent rapidement leur valeur car un attaquant peut les changer facilement. Les auteurs proposent de s'intéresser plutôt aux schémas d'attaque, c'est-à-dire à la manière dont l'attaque se déroule, qui sont plus stables dans le temps. LADDER extrait ces schémas à partir de rapports CTI et les relie aux techniques de MITRE ATT&CK.

### 2.2.2 Méthodologie et techniques utilisées

LADDER est un cadre d'extraction de connaissances fondé sur des modèles de type *transformer* de la famille BERT, appliqués à la reconnaissance d'entités et à l'identification des phrases qui décrivent un comportement d'attaque. Les schémas extraits sont ensuite classés vers les techniques de MITRE ATT&CK, puis organisés dans un graphe de connaissances qui décrit les différentes phases de l'attaque. Les auteurs appliquent le cadre à des rapports portant sur les environnements Android et les réseaux d'entreprise.

### 2.2.3 Contributions et résultats

LADDER apporte une méthode d'extraction à grande échelle des schémas d'attaque, au-delà des simples indicateurs, ainsi qu'un rattachement systématique à une taxonomie reconnue. Les auteurs publient également un jeu de données de référence, en accès libre, destiné à l'entraînement et à l'évaluation de futurs modèles CTI.

### 2.2.4 Limites

Comme CTINexus, LADDER décrit les attaques sans proposer de défense. Son rattachement taxonomique se fait vers MITRE ATT&CK, qui couvre les menaces informatiques classiques mais pas nativement les techniques propres aux LLM, comme l'injection de *prompt* ou le *jailbreak*. Ce choix n'est pas une erreur de conception : LADDER vise des rapports sur Android et les réseaux d'entreprise, pour lesquels ATT&CK est le référentiel utilisé par les analystes, alors que MITRE ATLAS, plus récent et dédié aux systèmes d'IA, reste peu utilisé dans les travaux CTI. Il s'agit donc d'une limite de périmètre : la méthode de LADDER ne peut pas être appliquée telle quelle aux attaques contre les LLM sans changer de taxonomie. Enfin, l'approche repose sur des modèles entraînés sur des données annotées, ce qui suppose de disposer de telles données pour un nouveau domaine.

## 2.3 FALCON : génération de règles de détection à partir de la CTI

### 2.3.1 Principe

FALCON (Mitra et al., 2025) va plus loin que les deux approches précédentes, puisqu'il ne se limite pas à extraire des connaissances : il produit directement des défenses. Son objectif est de transformer le renseignement sur les menaces en règles de détection déployables dans des systèmes de détection d'intrusion (IDS), afin de réduire le travail manuel des analystes chargés d'écrire ces règles.

### 2.3.2 Méthodologie et techniques utilisées

FALCON est un cadre agentique fondé sur un LLM. À partir d'un contenu CTI, il retrouve des règles existantes, génère de nouvelles règles au format Snort, pour la détection réseau, et YARA, pour la détection de fichiers malveillants, puis les fait passer par plusieurs phases de validation. Ces phases combinent des vérifications automatiques et une boucle d'auto-réflexion, dans laquelle le modèle examine et améliore les règles qu'il a produites.

### 2.3.3 Contributions et résultats

FALCON est l'une des premières approches à produire, à partir de la CTI, des artefacts de défense directement utilisables plutôt que du texte libre. Les auteurs rapportent une exactitude moyenne de 95 % pour la génération de règles, ainsi qu'un accord inter-évaluateurs de 84 % entre plusieurs analystes en cybersécurité lors d'une évaluation qualitative.

### 2.3.4 Limites

La qualité des règles est contrôlée en partie par le modèle qui les a générées. Or, plusieurs travaux montrent qu'un LLM a tendance à juger favorablement ses propres productions (Xu et al., 2024 ; Kamoi et al., 2024), ce qui fragilise ce type de validation. Par ailleurs, FALCON porte sur des attaques réseau et système, et non sur les attaques visant les LLM. Enfin, les règles produites ne sont pas présentées comme rattachées à un cas documenté ou à un article source qui permettrait à un analyste de retracer d'où vient chaque défense.

La figure 2.1 résume les étapes des trois approches de ce premier groupe. Elles partent toutes de textes CTI, mais n'aboutissent pas au même résultat : un graphe de connaissances pour CTINexus et LADDER, des règles de détection pour FALCON.

![Approches fondées sur la CTI](../figures/fig2_1_approches_cti.png)

*Figure 2.1 — Étapes de CTINexus, LADDER et FALCON (schéma simplifié, d'après Cheng et al., 2025 ; Alam et al., 2023 ; Mitra et al., 2025)*

## 2.4 TechniqueRAG : classification des techniques d'attaque par génération augmentée

### 2.4.1 Principe

Les trois approches suivantes ne couvrent pas toute la chaîne, mais chacune éclaire une étape de CARL. La première est la classification : TechniqueRAG (Lekssays et al., 2025) traite une étape précise de l'analyse des menaces : associer un passage de texte CTI à la technique d'attaque correspondante dans MITRE ATT&CK. Cette tâche est difficile en raison du nombre élevé de techniques et de la proximité de certaines d'entre elles. L'idée centrale est de ne pas demander au modèle de choisir librement parmi toutes les techniques, mais de lui fournir des candidats retrouvés dans une base de connaissances.

### 2.4.2 Méthodologie et techniques utilisées

L'approche repose sur une génération augmentée par la recherche (RAG) spécialisée pour le domaine. Un module de recherche retrouve, pour un passage donné, des techniques et des exemples pertinents ; un LLM réordonne ensuite ces candidats (*re-ranking*) avant de produire l'annotation finale. Cette combinaison permet de restreindre l'espace de décision du modèle tout en exploitant sa capacité de compréhension du texte.

### 2.4.3 Contributions et résultats

TechniqueRAG obtient de meilleurs résultats qu'une classification directe sans recherche. Les auteurs rapportent notamment un F1 de 91,1 % sur le jeu de données *Procedures* et de 50,2 % sur le jeu *Expert*, plus complexe. L'écart entre ces deux résultats montre que la tâche reste difficile lorsque les descriptions sont moins standardisées.

### 2.4.4 Limites

TechniqueRAG évalue si l'étiquette produite pour un passage est correcte ; il ne mesure pas ce que devient une erreur de classification lorsqu'elle est utilisée par les étapes suivantes d'un système, par exemple pour retrouver des cas similaires ou proposer une défense. L'approche cible par ailleurs MITRE ATT&CK, et non les techniques propres aux attaques contre les LLM.

## 2.5 ATAG : graphes d'attaque et base de vulnérabilités des LLM

### 2.5.1 Principe

Une fois les attaques classées, encore faut-il disposer d'une base de connaissances propre aux LLM. C'est ce que construit, à la main, ATAG (Gandhi et al., 2025), qui s'intéresse à l'évaluation des risques dans les applications fondées sur plusieurs agents LLM. Ces systèmes sont difficiles à analyser, car leurs composants interagissent et les vulnérabilités des LLM évoluent rapidement. Les auteurs proposent de représenter ces risques sous la forme de graphes d'attaque, qui montrent comment un attaquant peut enchaîner plusieurs étapes, par exemple une injection de *prompt* qui se propage d'un agent à l'autre.

### 2.5.2 Méthodologie et techniques utilisées

ATAG étend l'outil MulVAL, qui génère des graphes d'attaque par raisonnement logique, en lui ajoutant des faits et des règles d'interaction propres aux applications à agents IA. Le raisonnement est déductif : il repose sur des règles logiques plutôt que sur la réutilisation de cas. Pour alimenter ce raisonnement, les auteurs constituent une base de connaissances, la *LLM Vulnerability Database* (LVD), qui associe des vulnérabilités des LLM, des techniques MITRE et des procédures d'attaque décrites dans des articles de recherche, chaque enregistrement étant rattaché à MITRE ATLAS.

### 2.5.3 Contributions et résultats

ATAG propose un cadre de modélisation des menaces adapté aux applications à agents LLM, appliqué à deux applications multi-agents. La LVD constitue une contribution importante pour notre sujet, car elle repose sur la même idée que la nôtre : la littérature sur les attaques contre les LLM peut être transformée en une base de connaissances structurée et ancrée dans une taxonomie. Elle compte 44 enregistrements, issus de trois articles et d'implémentations d'attaques réalisées par les auteurs.

### 2.5.4 Limites

La LVD est constituée manuellement : ses enregistrements sont extraits et croisés à la main, et les auteurs citent eux-mêmes la dérivation automatique de stratégies de mitigation comme une perspective de travail. Le coût de cette construction manuelle n'est pas mesuré, et la base reste de petite taille. Par ailleurs, ATAG sert à évaluer les risques d'une application déjà déployée, et non à recommander une défense face à une attaque nouvellement signalée.

## 2.6 Self-Refine : amélioration itérative par auto-évaluation

### 2.6.1 Principe

La dernière étape est la vérification de la réponse produite. Self-Refine (Madaan et al., 2023) n'est pas une approche de cybersécurité : c'est une méthode générale d'auto-correction des LLM. Nous l'étudions parce qu'elle représente la manière la plus répandue de « vérifier » une réponse générée, et donc l'alternative directe au choix fait par CARL. Self-Refine propose d'améliorer la réponse d'un LLM sans entraînement supplémentaire, en s'inspirant de la manière dont un humain relit et corrige son propre travail : le modèle produit une première réponse, la critique, puis la révise en tenant compte de sa critique.

### 2.6.2 Méthodologie et techniques utilisées

Un seul et même LLM joue trois rôles : il génère la réponse initiale, fournit un retour sur cette réponse, puis produit une version améliorée. Ce cycle peut être répété plusieurs fois. L'approche ne nécessite ni données supervisées, ni entraînement supplémentaire, ni apprentissage par renforcement. Une approche voisine, Reflexion (Shinn et al., 2023), utilise également un retour verbal produit par le modèle pour améliorer ses tentatives successives.

### 2.6.3 Contributions et résultats

Les auteurs évaluent Self-Refine sur sept tâches variées, de la génération de réponses de dialogue au raisonnement mathématique, avec des modèles de la famille GPT, dont GPT-4. Ils rapportent une amélioration moyenne d'environ 20 points (en absolu) par rapport à une génération en une seule étape, selon des évaluations humaines et automatiques.

### 2.6.4 Limites

L'efficacité de Self-Refine dépend de la capacité du modèle à juger correctement sa propre réponse. Or, des travaux ultérieurs montrent que les LLM ont tendance à surévaluer leurs propres productions, un biais qui s'amplifie au fil des itérations d'auto-raffinement (Xu et al., 2024). Une revue critique conclut par ailleurs que les gains d'auto-correction annoncés résistent rarement à une évaluation équitable face à des références contrôlées (Kamoi et al., 2024). Self-Refine n'a pas non plus été conçu pour vérifier qu'une réponse s'appuie sur une source. Ce sont ces limites qui expliquent le choix de CARL : reprendre l'idée d'un cycle « proposer, vérifier, réviser », mais confier la vérification à une règle extérieure au modèle. Self-Refine sert d'ailleurs de point de comparaison dans notre évaluation (chapitre 5).

La figure 2.2 résume les étapes des trois approches de ce second groupe. Chacune ne traite qu'une partie du problème : la classification pour TechniqueRAG, la constitution d'une base pour ATAG, la révision d'une réponse pour Self-Refine, où le même modèle produit, critique et révise.

![Approches centrées sur une étape](../figures/fig2_2_approches_etapes.png)

*Figure 2.2 — Étapes de TechniqueRAG, ATAG et Self-Refine (schéma simplifié, d'après Lekssays et al., 2025 ; Gandhi et al., 2025 ; Madaan et al., 2023)*

## 2.7 Autres travaux connexes

D'autres travaux complètent ce panorama sans être analysés en détail ici. Le raisonnement à partir de cas, formalisé par le cycle « retrouver, réutiliser, réviser, retenir » (Aamodt et Plaza, 1994), a récemment été combiné à la génération augmentée par la recherche : CBR-RAG (Wiratunga et al., 2024) structure la recherche autour de cas similaires et montre que cette organisation améliore la qualité des réponses dans le domaine juridique. Dans le domaine de la réponse aux incidents, CyberRAG (Blefari et al., 2026) classe une attaque à partir d'alertes de détection d'intrusion, retrouve un contexte pertinent et génère un rapport accompagné de recommandations, mais s'appuie sur le trafic réseau et sur une base interne à l'organisation plutôt que sur la littérature scientifique. Enfin, des outils comme RAGAS (Es et al., 2024) ou MiniCheck (Tang et al., 2024) mesurent si une réponse est fidèle au contexte retrouvé, une propriété proche de celle que contrôle notre vérificateur et dont nous discuterons les limites dans l'évaluation.

## 2.8 Synthèse critique de l'état de l'art

Les sections précédentes ont présenté chaque approche séparément. Cette synthèse les examine ensemble, de deux points de vue : celui des quatre difficultés posées au chapitre 1, puis celui de ce que notre approche, CARL (*Case-based Attack Remediation for LLMs*), cherche à réaliser. Les jugements portés relèvent de notre analyse des articles.

### 2.8.1 Couverture des difficultés du chapitre 1

Le tableau 2.1 indique, pour chaque approche, si elle traite chacune des quatre difficultés identifiées au chapitre 1, ainsi que la propagation des erreurs entre étapes, qui relie ces difficultés entre elles.

*Tableau 2.1 — Difficultés du chapitre 1 traitées par les approches étudiées (notre analyse ; ● traitée, ◐ partiellement traitée, ○ non traitée)*

| Approche | D1 — Extraire des connaissances fiables | D2 — Ancrer dans une taxonomie adaptée | D3 — Granularité suffisante | D4 — Hallucinations et vérification | Propagation des erreurs |
|---|---|---|---|---|---|
| CTINexus | ◐ | ○ | ◐ | ○ | ○ |
| LADDER | ◐ | ◐ | ◐ | ○ | ○ |
| FALCON | ◐ | ○ | ◐ | ◐ | ○ |
| TechniqueRAG | ○ | ◐ | ○ | ◐ | ○ |
| ATAG | ◐ | ● | ◐ | ○ | ○ |
| Self-Refine | ○ | ○ | ○ | ◐ | ○ |

Pour **D1**, CTINexus, LADDER et FALCON extraient automatiquement des connaissances, mais à partir de rapports CTI et non d'articles scientifiques ; ATAG part bien d'articles, mais construit sa base à la main. Pour **D2**, seul ATAG utilise MITRE ATLAS ; LADDER et TechniqueRAG s'appuient sur ATT&CK, qui ne couvre pas les attaques propres aux LLM. Pour **D3**, les approches décrivent des entités, des schémas, des règles ou des vulnérabilités, mais aucune ne décrit le déroulement de l'attaque étape par étape. Pour **D4**, les vérifications existantes portent sur la validité d'un identifiant (TechniqueRAG) ou sont confiées, au moins en partie, au modèle qui a produit la réponse (FALCON, Self-Refine). Enfin, aucune approche ne mesure la propagation des erreurs.

Deux constats se dégagent. D'une part, aucune difficulté n'est entièrement traitée par plus d'une approche, et aucune approche ne traite plus d'une difficulté entièrement. D'autre part, la dernière colonne est vide : les travaux existants évaluent leurs étapes séparément, sans mesurer comment une erreur se transmet de l'une à l'autre.

### 2.8.2 Comparaison des approches avec CARL

Pour aller au-delà de ces quatre difficultés, le tableau 2.2 compare les six approches à CARL selon les exigences de notre approche : la source et les attaques visées, le mode de construction, la granularité, la taxonomie, la défense produite et son contrôle, et la mesure de la propagation des erreurs. La dernière ligne indique la limite principale de chaque approche, y compris celle de CARL.

*Tableau 2.2 — Comparaison des approches de l'état de l'art avec CARL (notre analyse ; « non précisée » : propriété non décrite dans l'article)*

| Critère | CTINexus | LADDER | FALCON | TechniqueRAG | ATAG | Self-Refine | **CARL (notre approche)** |
|---|---|---|---|---|---|---|---|
| Source et attaques visées | Rapports CTI ; menaces classiques | Rapports CTI ; menaces classiques | CTI ; réseau et système | Textes CTI ; menaces classiques | Articles ; agents LLM | Non spécifique | **Articles scientifiques ; attaques contre les LLM** |
| Construction | Automatique (LLM) | Automatique (BERT) | Automatique (LLM) | Automatique (RAG) | Manuelle | — | **Automatique (GLiNER, Mistral-7B)** |
| Granularité | Entités et relations | Schémas d'attaque | Règle de détection | Technique | Vulnérabilité et procédure | — | **Chaîne causale** |
| Taxonomie | Ontologie au choix | ATT&CK | Non précisée | ATT&CK | ATLAS | — | **ATLAS, identifiant validé** |
| Défense et contrôle | Aucune défense | Aucune défense | Règles Snort, YARA ; contrôle en partie par le modèle | Aucune défense | Aucune défense ; évaluation des risques | Révision par le même modèle | **Mesure adaptée ou « null » ; règle hors du LLM** |
| Propagation des erreurs | Non mesurée | Non mesurée | Non mesurée | Non mesurée | Non mesurée | Non mesurée | **Mesurée** |
| Limite principale | Aucune défense | ATT&CK hors LLM | Validée par le même modèle | Effet d'une erreur non mesuré | Construction manuelle | Biais d'auto-évaluation | **Classification encore faible (chapitre 5)** |

Ce tableau montre qu'aucune approche ne couvre à elle seule l'ensemble des exigences de CARL. Les premières lignes, qui portent sur l'extraction et l'organisation des connaissances, sont relativement bien couvertes. Les dernières, qui portent sur la production d'une défense, son contrôle sans dépendre du modèle et la mesure des erreurs, le sont très peu : plus on avance vers la recommandation finale, moins les approches existantes apportent de garanties. La colonne de CARL n'est pas présentée comme idéale : sa dernière ligne rappelle que la classification des attaques reste son étape la plus fragile, ce que le chapitre 5 mesure.

### 2.8.3 Limites de l'état de l'art

Cette analyse fait apparaître cinq limites, qui serviront de point de départ au positionnement présenté au chapitre 3.

**L1 — Des connaissances tirées de rapports CTI plutôt que de la littérature scientifique.** Quatre des six approches exploitent des rapports CTI, qui décrivent des incidents ou des campagnes observés. Ces rapports sont précieux pour les menaces informatiques classiques, mais les attaques contre les LLM sont aujourd'hui surtout décrites dans des articles de recherche, qui présentent à la fois le mécanisme de l'attaque et, souvent, une défense évaluée. Seul ATAG s'appuie sur des articles, et il le fait manuellement.

**L2 — Une taxonomie inadaptée aux attaques contre les LLM.** LADDER et TechniqueRAG rattachent les attaques à MITRE ATT&CK, qui ne couvre pas nativement l'injection de *prompt* ou le *jailbreak*. Ce choix correspond à leur domaine, celui des menaces informatiques classiques, où ATT&CK est le référentiel de fait ; il devient une limite dès que l'on s'intéresse aux attaques contre les LLM. Seul ATAG utilise MITRE ATLAS, le référentiel dédié aux systèmes d'IA. Par ailleurs, les approches qui valident un identifiant vérifient qu'il appartient à la taxonomie, ce qui n'établit pas qu'il s'agit de la bonne technique ; TechniqueRAG obtient d'ailleurs des résultats nettement plus faibles sur les descriptions les moins standardisées.

**L3 — Une granularité limitée aux entités ou aux techniques.** Les approches décrivent les attaques sous la forme d'entités et de relations (CTINexus), de schémas rattachés à une technique (LADDER, TechniqueRAG) ou de règles de détection (FALCON). Aucune ne décrit explicitement le déroulement de l'attaque en étapes successives, depuis le canal d'entrée jusqu'à son effet. Or c'est ce niveau de détail qui permet de choisir une défense agissant sur un point précis de l'attaque.

**L4 — Peu de défenses, et une vérification confiée au modèle.** Une seule approche produit une défense, et sa qualité est contrôlée en partie par le modèle qui l'a générée. Les travaux sur l'auto-correction montrent que ce type de vérification est fragile, car un LLM tend à valider ses propres productions (Xu et al., 2024 ; Kamoi et al., 2024). Par ailleurs, aucune approche ne prévoit explicitement le cas où la littérature ne propose pas de défense : rien n'empêche alors le modèle d'en inventer une.

**L5 — Une traçabilité rarement assurée et des erreurs évaluées étape par étape.** Hormis ATAG, dont les enregistrements proviennent d'articles identifiés, les approches ne permettent pas de retrouver la source précise sur laquelle repose chaque résultat. Surtout, toutes évaluent leurs étapes isolément : la qualité d'une classification, d'une extraction ou d'une règle. Aucune ne mesure ce que devient une erreur lorsqu'elle est réutilisée par l'étape suivante, alors que, dans un système qui enchaîne extraction, classification, recherche et génération, c'est cette propagation qui détermine la qualité de la recommandation finale. ATAG, en construisant sa base à la main, évite le coût de l'automatisation sans le mesurer.

## 2.9 Conclusion

Ce chapitre a présenté six approches qui exploitent des textes de sécurité ou des modèles de langage, puis les a examinées ensemble. Collectivement, elles couvrent une grande partie du chemin qui mène d'un texte à une défense : CTINexus et LADDER extraient et structurent des connaissances, TechniqueRAG classe une attaque dans une taxonomie, ATAG constitue une base de vulnérabilités des LLM, FALCON produit des défenses et Self-Refine révise les réponses d'un modèle. Chacune apporte ainsi un mécanisme que notre approche réutilise.

Ces apports restent pourtant dispersés. La plupart des approches partent de rapports CTI et visent des menaces informatiques classiques ; seule ATAG s'intéresse aux attaques contre les LLM et utilise MITRE ATLAS, mais à partir d'une base construite à la main. Une seule approche produit une défense, et sa vérification dépend en partie du modèle qui l'a générée. Aucune ne décrit l'attaque par son déroulement, et aucune ne mesure comment une erreur commise à une étape se transmet aux suivantes.

Ces constats, résumés par les cinq limites L1 à L5, délimitent l'espace dans lequel se situe notre travail. Le chapitre suivant en déduit le positionnement de CARL et ses contributions.
