# Chapitre 2 — État de l'art

## Introduction

Le chapitre 1 a mis en évidence quatre difficultés : extraire des informations fiables des articles, classer correctement les attaques dans une taxonomie spécialisée, retrouver des cas réellement pertinents et générer des recommandations adaptées, vérifiables et traçables, ainsi qu'une difficulté transversale, la propagation des erreurs. Ce chapitre présente les travaux qui permettent de comprendre comment ces difficultés ont été abordées jusqu'ici.

Plutôt que de décrire les travaux les uns après les autres, nous les organisons selon six axes, qui correspondent aux étapes du problème posé : l'extraction et la structuration des connaissances en cybersécurité (2.1), la classification des attaques et leur ancrage dans une taxonomie (2.2), les bases de connaissances sur les vulnérabilités des LLM (2.3), le raisonnement à partir de cas et la recommandation de défenses (2.4), l'ancrage, la vérification et la révision des réponses générées (2.5), et enfin l'évaluation des systèmes multiétapes (2.6). Une synthèse critique (2.7) confronte ensuite ces travaux aux difficultés du chapitre 1.

Six approches récentes (2023 à 2025) sont analysées en détail, parce qu'elles exploitent des textes de sécurité à l'aide de modèles de langage ou qu'elles proposent un mécanisme que notre travail réutilise : CTINexus, LADDER, FALCON, TechniqueRAG, ATAG et Self-Refine. D'autres travaux, sur le raisonnement à partir de cas et sur l'évaluation de la fidélité des réponses, sont présentés plus brièvement là où ils éclairent un axe. Les nombreux articles qui proposent une attaque ou une défense particulière contre les LLM ne sont pas traités comme des approches concurrentes : ils ne cherchent pas à exploiter la littérature pour recommander des défenses, mais forment au contraire la matière première de notre travail. Les résultats chiffrés cités sont ceux rapportés par les auteurs.

## 2.1 Extraction et structuration des connaissances en cybersécurité

Le premier axe concerne la transformation de textes de sécurité, rédigés en langage naturel, en connaissances structurées et exploitables automatiquement. Il correspond à la première difficulté du chapitre 1.

### 2.1.1 CTINexus : graphes de connaissances par apprentissage en contexte

**Problème traité.** CTINexus [7] s'attaque à un problème bien connu du renseignement sur les menaces : les rapports CTI sont rédigés en langage naturel, ce qui rend difficile leur exploitation automatique, et les méthodes d'extraction classiques demandent de grandes quantités de données annotées. L'idée centrale est d'utiliser un LLM guidé par quelques exemples (apprentissage en contexte) pour extraire des connaissances d'un rapport et les organiser sous la forme d'un graphe de connaissances, sans réentraîner le modèle.

**Méthode.** L'approche enchaîne trois étapes. La première extrait des triplets de la forme entité–relation–entité à partir du texte du rapport ; les exemples fournis au LLM sont choisis de manière optimisée pour guider l'extraction. La deuxième réalise un alignement hiérarchique des entités, afin de fusionner les mentions qui désignent le même objet, par exemple un même logiciel malveillant cité sous plusieurs formes. La troisième prédit des relations à longue distance : elle identifie des nœuds centraux et infère des liens entre des sous-graphes qui restaient déconnectés, pour obtenir un graphe plus complet. 

**Résultats et apports.** La contribution principale est un cadre de construction automatique de graphes de connaissances CTI qui fonctionne avec très peu d'annotations et s'adapte à différentes ontologies. Les auteurs l'évaluent sur des rapports CTI collectés auprès de dix plateformes et rapportent qu'il dépasse les méthodes existantes pour l'extraction de triplets, l'alignement des entités et la prédiction de relations.

**Limite pour notre travail.** CTINexus produit une représentation structurée des menaces, mais ne va pas jusqu'à la défense : le graphe décrit les acteurs, les outils et les relations, sans proposer de contre-mesure à une attaque donnée. Il porte sur des rapports CTI consacrés aux menaces informatiques classiques, et non sur les attaques visant les LLM. Enfin, les entités et relations extraites ne sont pas rattachées à une taxonomie de référence des techniques d'attaque, ce qui limite la comparaison entre rapports au niveau des techniques.

### 2.1.2 LADDER : extraction de schémas d'attaque

**Problème traité.** Là où CTINexus extrait des entités et des relations, LADDER [2] cherche à décrire le comportement de l'attaque. Il part d'un constat : le renseignement sur les menaces s'appuie souvent sur des indicateurs de compromission (IoC), comme des adresses IP ou des noms de domaine, qui perdent rapidement leur valeur car un attaquant peut les changer facilement. Les auteurs proposent de s'intéresser plutôt aux schémas d'attaque, c'est-à-dire à la manière dont l'attaque se déroule, qui sont plus stables dans le temps. LADDER extrait ces schémas à partir de rapports CTI et les relie aux techniques de MITRE ATT&CK.

**Méthode.** LADDER est un cadre d'extraction de connaissances fondé sur des modèles de type *transformer* de la famille BERT, appliqués à la reconnaissance d'entités et à l'identification des phrases qui décrivent un comportement d'attaque. Les schémas extraits sont ensuite classés vers les techniques de MITRE ATT&CK, puis organisés dans un graphe de connaissances qui décrit les différentes phases de l'attaque.

**Résultats et apports.** LADDER apporte une méthode d'extraction à grande échelle des schémas d'attaque, au-delà des simples indicateurs, ainsi qu'un rattachement systématique à une taxonomie reconnue. Les auteurs publient également un jeu de données de référence, en accès libre, destiné à l'entraînement et à l'évaluation de futurs modèles CTI.

**Limite pour notre travail.** Comme CTINexus, LADDER décrit les attaques sans proposer de défense. Son rattachement taxonomique se fait vers MITRE ATT&CK, qui couvre les menaces informatiques classiques mais pas nativement les techniques propres aux LLM, comme l'injection de *prompt* ou le *jailbreak*. Cette limite relève d'un transfert de domaine, discuté en 2.2.2. Enfin, l'approche repose sur des modèles entraînés sur des données annotées, ce qui suppose de disposer de telles données pour un nouveau domaine.

![Approches fondées sur la CTI](../figures/fig2_1_approches_cti.png)

*Figure 2.1 — Étapes de CTINexus, LADDER et FALCON*

La figure 2.1 résume les étapes de ces deux approches et de FALCON, présenté en 2.4. Elles partent toutes de textes CTI, mais n'aboutissent pas au même résultat : un graphe de connaissances pour CTINexus et LADDER, des règles de détection pour FALCON.

Cet axe montre qu'il est possible d'extraire automatiquement des connaissances structurées d'un texte de sécurité, avec peu d'annotations pour CTINexus et au-delà des simples indicateurs pour LADDER. Il laisse cependant deux questions ouvertes pour notre problème : ces méthodes portent sur des rapports CTI et des menaces informatiques classiques, et elles s'arrêtent à la description de l'attaque, sans aller jusqu'à la défense.

## 2.2 Classification des attaques et ancrage taxonomique

Le deuxième axe concerne le rattachement d'une attaque décrite dans un texte à une technique d'un référentiel commun. Il correspond à la deuxième difficulté du chapitre 1.

### 2.2.1 TechniqueRAG : classification par génération augmentée

**Problème traité.** TechniqueRAG [14] traite une étape précise de l'analyse des menaces : associer un passage de texte CTI à la technique d'attaque correspondante dans MITRE ATT&CK. La tâche est difficile en raison de la proximité de certaines techniques. L'idée centrale est de ne pas demander au modèle de choisir librement parmi toutes les techniques, mais de lui fournir des candidats retrouvés dans une base de connaissances.

**Méthode.** L'approche repose sur une génération augmentée par la recherche (RAG) spécialisée pour le domaine. Un module de recherche retrouve, pour un passage donné, des techniques et des exemples pertinents ; un LLM réordonne ensuite ces candidats (*re-ranking*) avant de produire l'annotation finale. Cette combinaison permet de restreindre l'espace de décision du modèle tout en exploitant sa capacité de compréhension du texte.

**Résultats et apports.** TechniqueRAG obtient de meilleurs résultats qu'une classification directe sans recherche. Les auteurs rapportent notamment un F1 de 91,1 % sur le jeu de données *Procedures* et de 50,2 % sur le jeu *Expert*, plus complexe. L'écart entre ces deux résultats montre que la tâche reste difficile lorsque les descriptions sont moins standardisées.

**Limite pour notre travail.** TechniqueRAG évalue si l'étiquette produite pour un passage est correcte ; il ne mesure pas ce que devient une erreur de classification lorsqu'elle est utilisée par les étapes suivantes d'un système, par exemple pour retrouver des cas similaires ou proposer une défense. L'approche cible par ailleurs MITRE ATT&CK, et non les techniques propres aux attaques contre les LLM.

### 2.2.2 ATT&CK et ATLAS : un enjeu de domaine

LADDER et TechniqueRAG rattachent les attaques à MITRE ATT&CK [19], le référentiel utilisé par les analystes pour les menaces informatiques classiques. Pour leur domaine, ce choix est cohérent. Il devient en revanche une limite dès que l'on veut transférer ces méthodes aux attaques contre les LLM, car ATT&CK ne couvre pas nativement l'injection de *prompt* ou le *jailbreak*. MITRE ATLAS [18], dédié aux systèmes d'intelligence artificielle, comble ce manque, mais il est encore peu utilisé dans les travaux de renseignement sur les menaces.

Une taxonomie généraliste ne suffit pas pour deux raisons. D'abord, les attaques contre les LLM n'exploitent pas une faille logicielle au sens classique, mais la manière dont le modèle interprète le texte qu'il reçoit : elles n'ont pas d'équivalent direct dans les techniques d'ATT&CK, qui décrivent l'accès à un système, l'exécution de code ou l'exfiltration de données. Ensuite, la défense dépend de distinctions fines que seule une taxonomie spécialisée exprime. Par exemple, ATLAS distingue l'injection de *prompt* (AML.T0051), qui détourne les instructions d'une application intégrant un LLM, et le *jailbreak* (AML.T0054), qui contourne les protections du modèle lui-même. Dans les deux cas, l'attaquant fait suivre au modèle des instructions malveillantes, et les descriptions textuelles se ressemblent ; pourtant, la première appelle une séparation entre instructions et données, alors que la seconde appelle un renforcement de l'alignement ou un filtrage des requêtes. Cette proximité rend la classification difficile, même avec une taxonomie adaptée : c'est précisément la confusion que l'évaluation de RQ1 met en évidence (section 4.4).

Cet axe apporte une idée que notre travail reprend : restreindre les techniques proposées au modèle à une liste de candidats, plutôt que de le laisser choisir librement. Il laisse ouverte une question importante : les évaluations portent sur l'exactitude de l'étiquette produite, mais pas sur ce que devient une erreur de classification lorsqu'elle est utilisée par les étapes suivantes d'un système.

## 2.3 Bases de connaissances sur les vulnérabilités des LLM

Le troisième axe concerne la constitution de bases de connaissances propres aux attaques contre les LLM, qui peuvent servir de mémoire à un système de recommandation.

### 2.3.1 ATAG : graphes d'attaque et base de vulnérabilités des LLM

**Problème traité.** ATAG [9] s'intéresse à l'évaluation des risques dans les applications fondées sur plusieurs agents LLM. Ces systèmes sont difficiles à analyser, car leurs composants interagissent et les vulnérabilités des LLM évoluent rapidement. Les auteurs proposent de représenter ces risques sous la forme de graphes d'attaque, qui montrent comment un attaquant peut enchaîner plusieurs étapes, par exemple une injection de *prompt* qui se propage d'un agent à l'autre.

**Méthode.** ATAG étend l'outil MulVAL, qui génère des graphes d'attaque par raisonnement logique, en lui ajoutant des faits et des règles d'interaction propres aux applications à agents IA. Le raisonnement est déductif : il repose sur des règles logiques plutôt que sur la réutilisation de cas. Pour alimenter ce raisonnement, les auteurs constituent une base de connaissances, la *LLM Vulnerability Database* (LVD), qui associe des vulnérabilités des LLM, des techniques MITRE et des procédures d'attaque décrites dans des articles de recherche, chaque enregistrement étant rattaché à MITRE ATLAS.

**Résultats et apports.** ATAG propose un cadre de modélisation des menaces adapté aux applications à agents LLM, appliqué à deux applications multi-agents. La LVD constitue une contribution importante pour notre sujet, car elle repose sur la même idée que la nôtre : la littérature sur les attaques contre les LLM peut être transformée en une base de connaissances structurée et ancrée dans une taxonomie. Elle compte 44 enregistrements, issus de trois articles et d'implémentations d'attaques réalisées par les auteurs.

**Limite pour notre travail.** La LVD est constituée manuellement : ses enregistrements sont extraits et croisés à la main, et les auteurs citent eux-mêmes la dérivation automatique de stratégies de mitigation comme une perspective de travail. Le coût de cette construction manuelle n'est pas mesuré, et la base reste de petite taille. Par ailleurs, ATAG sert à évaluer les risques d'une application déjà déployée, et non à recommander une défense face à une attaque nouvellement signalée.

ATAG est le travail le plus proche du nôtre par la nature de ses données : il montre l'intérêt d'une base ancrée dans MITRE ATLAS et issue de la littérature. Il laisse ouverte la question de la construction automatique d'une telle base, et du coût, en erreurs, de cette automatisation.

## 2.4 Raisonnement à partir de cas et recommandation de défenses

Le quatrième axe concerne la recherche de cas pertinents et la production d'une défense à partir de connaissances existantes. Il correspond à la troisième difficulté du chapitre 1 et, en partie, à la quatrième. Il regroupe deux familles de travaux : le raisonnement à partir de cas, qui constitue le fondement méthodologique de notre approche, et les approches qui génèrent directement des défenses ou des recommandations.

### 2.4.1 Le raisonnement à partir de cas

Le raisonnement à partir de cas (*Case-Based Reasoning*, CBR) repose sur un principe simple : un problème nouveau peut être résolu en s'appuyant sur des problèmes semblables déjà résolus. Aamodt et Plaza [1] l'ont formalisé sous la forme d'un cycle en quatre étapes : retrouver les cas les plus proches du nouveau problème (*Retrieve*), réutiliser leur solution (*Reuse*), la réviser pour l'adapter et la contrôler (*Revise*), puis conserver le nouveau cas pour un usage futur (*Retain*). Dans ce cadre, la qualité d'une réponse dépend directement de la qualité de la base de cas et de la mesure de similarité utilisée pour retrouver les cas.

Ce principe a récemment été associé aux grands modèles de langage. CBR-RAG [29] combine le raisonnement à partir de cas et la génération augmentée par la recherche : la recherche d'informations est structurée autour de cas similaires, qui servent ensuite de contexte au modèle. Les auteurs montrent, dans le domaine juridique, que cette organisation améliore la qualité des réponses générées. Ce travail établit l'intérêt d'organiser la mémoire d'un système génératif sous forme de cas, mais il ne porte ni sur la sécurité, ni sur la vérification de la réponse produite par le modèle.

CARL reprend ce cycle et l'adapte aux attaques contre les LLM : l'étape *Retrieve* retrouve, dans la base, les cas d'attaque les plus proches d'une nouvelle attaque ; l'étape *Reuse* réutilise la défense de ces cas en l'adaptant à la nouvelle attaque ; l'étape *Revise* vérifie la recommandation par une règle extérieure au modèle, puis la fait réviser en cas de rejet ; l'étape *Retain* conserve les cas dans la base, construite à partir des articles. Deux éléments de ce cycle sont implémentés mais ne sont pas évalués dans ce mémoire : la recherche secondaire d'articles, lorsque la base ne contient aucun cas assez proche, et l'ajout dynamique des nouveaux cas qui en résulterait. Ils ne sont donc pas présentés comme une contribution validée expérimentalement. La correspondance détaillée est donnée au chapitre 3 (tableau 3.5).

### 2.4.2 Génération de défenses et de recommandations

**Problème traité.** FALCON [17] ne se limite pas à extraire des connaissances : il produit directement des défenses. Son objectif est de transformer le renseignement sur les menaces en règles de détection déployables dans des systèmes de détection d'intrusion (IDS), afin de réduire le travail manuel des analystes chargés d'écrire ces règles.

**Méthode.** FALCON est un cadre agentique fondé sur un LLM. À partir d'un contenu CTI, il retrouve des règles existantes, génère de nouvelles règles au format Snort, pour la détection réseau, et YARA, pour la détection de fichiers malveillants, puis les fait passer par plusieurs phases de validation. Ces phases combinent des vérifications automatiques et une boucle d'auto-réflexion, dans laquelle le modèle examine et améliore les règles qu'il a produites.

**Résultats et apports.** FALCON est l'une des premières approches à produire, à partir de la CTI, des artefacts de défense directement utilisables plutôt que du texte libre. Les auteurs rapportent une exactitude moyenne de 95 % pour la génération de règles, ainsi qu'un accord inter-évaluateurs de 84 % entre plusieurs analystes en cybersécurité lors d'une évaluation qualitative.

**Limite pour notre travail.** La qualité des règles est contrôlée en partie par le modèle qui les a générées. Or, plusieurs travaux montrent qu'un LLM a tendance à juger favorablement ses propres productions [31, 13], ce qui fragilise ce type de validation. Par ailleurs, FALCON porte sur des attaques réseau et système, et non sur les attaques visant les LLM. Enfin, les règles produites ne sont pas présentées comme rattachées à un cas documenté ou à un article source qui permettrait à un analyste de retracer d'où vient chaque défense.

Dans le domaine de la réponse aux incidents, CyberRAG [3] classe une attaque à partir d'alertes de détection d'intrusion, retrouve un contexte pertinent et génère un rapport accompagné de recommandations. Il montre l'intérêt de la génération augmentée par la recherche pour produire des recommandations de sécurité, mais il s'appuie sur le trafic réseau et sur une base interne à l'organisation plutôt que sur la littérature scientifique.

Cet axe fournit le cadre de notre approche, le raisonnement à partir de cas, et montre qu'il est possible de produire des défenses à partir de connaissances existantes. Il laisse cependant ouverte la question du contrôle de ces défenses : les approches génératives s'appuient sur le modèle lui-même, au moins en partie, pour juger de la qualité de ce qu'il produit.

## 2.5 Ancrage, vérification et révision des réponses générées

Le cinquième axe concerne la maîtrise des hallucinations : comment vérifier qu'une réponse générée est justifiée, et comment la corriger lorsqu'elle ne l'est pas. Il correspond à la quatrième difficulté du chapitre 1.

### 2.5.1 Auto-correction par le modèle : Self-Refine

**Problème traité.** Self-Refine [16] n'est pas une approche de cybersécurité : c'est une méthode générale d'auto-correction des LLM. Nous l'étudions parce qu'elle représente la manière la plus répandue de « vérifier » une réponse générée, et donc l'alternative directe au choix fait par CARL. Self-Refine propose d'améliorer la réponse d'un LLM sans entraînement supplémentaire, en s'inspirant de la manière dont un humain relit et corrige son propre travail : le modèle produit une première réponse, la critique, puis la révise en tenant compte de sa critique.

**Méthode.** Un seul et même LLM joue trois rôles : il génère la réponse initiale, fournit un retour sur cette réponse, puis produit une version améliorée. Ce cycle peut être répété plusieurs fois. L'approche ne nécessite ni données supervisées, ni entraînement supplémentaire, ni apprentissage par renforcement. Une approche voisine, Reflexion [25], utilise également un retour verbal produit par le modèle pour améliorer ses tentatives successives.

**Résultats et apports.** Les auteurs évaluent Self-Refine sur sept tâches variées, de la génération de réponses de dialogue au raisonnement mathématique, avec des modèles de la famille GPT, dont GPT-4. Ils rapportent une amélioration moyenne d'environ 20 points (en absolu) par rapport à une génération en une seule étape, selon des évaluations humaines et automatiques.

**Limite pour notre travail.** L'efficacité de Self-Refine dépend de la capacité du modèle à juger correctement sa propre réponse. Or, des travaux ultérieurs montrent que les LLM ont tendance à surévaluer leurs propres productions, un biais qui s'amplifie au fil des itérations d'auto-raffinement [31]. Une revue critique conclut par ailleurs que les gains d'auto-correction annoncés résistent rarement à une évaluation équitable face à des références contrôlées [13]. Self-Refine n'a pas non plus été conçu pour vérifier qu'une réponse s'appuie sur une source. Ce sont ces limites qui expliquent le choix de CARL : reprendre l'idée d'un cycle « proposer, vérifier, réviser », mais confier la vérification à une règle extérieure au modèle. Self-Refine sert d'ailleurs de point de comparaison dans notre évaluation (chapitre 4).

![Approches centrées sur une étape](../figures/fig2_2_approches_etapes.png)

*Figure 2.2 — Étapes de TechniqueRAG, ATAG et Self-Refine*

La figure 2.2 résume les étapes de TechniqueRAG, d'ATAG et de Self-Refine. Chacune ne traite qu'une partie du problème : la classification, la constitution d'une base ou la révision d'une réponse, où le même modèle produit, critique et révise.

### 2.5.2 Mesurer la fidélité d'une réponse à ses sources

Une autre famille de travaux cherche à mesurer, de l'extérieur, si une réponse est justifiée par les documents fournis au modèle. RAGTruth [20] fournit un corpus de réponses produites par des systèmes de génération augmentée par la recherche, dans lequel les passages non justifiés par les documents sont annotés à la main ; il permet d'étudier et d'évaluer la détection des hallucinations. RAGAS [8] propose une évaluation automatique des systèmes de génération augmentée, qui considère séparément la fidélité de la réponse au contexte retrouvé, sa pertinence par rapport à la question et la pertinence du contexte lui-même. MiniCheck [26] vérifie, à l'aide de modèles de petite taille, si les affirmations d'une réponse sont soutenues par les documents de référence.

Ces travaux montrent que la fidélité à la source peut être contrôlée par un mécanisme distinct du modèle générateur. Ils mesurent toutefois si une réponse est justifiée par un document, et non si ce document est lui-même pertinent pour la question posée : une réponse parfaitement fidèle à une source inadaptée reste une mauvaise réponse.

## 2.6 Évaluation des systèmes multiétapes et propagation des erreurs

Le dernier axe concerne la manière dont les systèmes qui enchaînent plusieurs traitements sont évalués. Parmi les travaux étudiés, les évaluations portent le plus souvent sur une étape à la fois : CTINexus évalue séparément l'extraction des triplets, l'alignement des entités et la prédiction des relations ; TechniqueRAG évalue l'exactitude de l'étiquette produite ; FALCON évalue la qualité des règles générées. RAGAS va plus loin en distinguant plusieurs composantes d'un système de génération augmentée, mais il les évalue sur une même réponse, sans suivre une erreur d'une étape à la suivante.

Dans le périmètre des travaux étudiés, aucun ne mesure explicitement ce que devient une erreur commise à une étape lorsqu'elle est réutilisée par l'étape suivante. Cette question est pourtant centrale pour une chaîne qui va de l'extraction à la recommandation : une classification erronée peut fausser la recherche des cas, et une recherche faussée peut conduire à une recommandation correctement citée mais inadaptée. Nous ne prétendons pas que cette question n'a jamais été étudiée ailleurs ; nous constatons qu'elle n'est pas traitée par les travaux les plus proches de notre problème.

## 2.7 Synthèse critique de l'état de l'art

Cette synthèse examine les travaux ensemble, du point de vue des difficultés posées au chapitre 1, puis en dégage les limites et les besoins qui restent à satisfaire.

### 2.7.1 Couverture des difficultés du chapitre 1

Le tableau 2.1 indique, pour chacune des six approches analysées en détail, si elle traite chacune des quatre difficultés du chapitre 1, ainsi que la propagation des erreurs. Une difficulté est dite **traitée** (●) lorsque l'approche propose un mécanisme dédié et l'évalue dans le cadre visé par notre problème ; **partiellement traitée** (◐) lorsqu'elle propose un mécanisme, mais dans un autre domaine (par exemple, les menaces informatiques classiques) ou sans l'automatiser ; **non traitée** (○) lorsque l'article ne décrit aucun mécanisme correspondant. Ce dernier cas signifie que la fonctionnalité n'est pas décrite dans l'article, et non qu'elle est nécessairement absente du système.

*Tableau 2.1 — Difficultés du chapitre 1 traitées par les approches étudiées*

| Approche | D1 — Extraction fiable | D2 — Classification dans une taxonomie spécialisée | D3 — Recherche de cas pertinents | D4 — Recommandations adaptées et vérifiées | Propagation des erreurs |
|---|---|---|---|---|---|
| CTINexus | ◐ | ○ | ○ | ○ | ○ |
| LADDER | ◐ | ◐ | ○ | ○ | ○ |
| FALCON | ◐ | ○ | ◐ | ◐ | ○ |
| TechniqueRAG | ○ | ◐ | ◐ | ○ | ○ |
| ATAG | ◐ | ● | ○ | ○ | ○ |
| Self-Refine | ○ | ○ | ○ | ◐ | ○ |

Pour **D1**, CTINexus, LADDER et FALCON extraient automatiquement des connaissances, mais à partir de rapports CTI et non d'articles scientifiques ; ATAG part bien d'articles, mais construit sa base à la main. Pour **D2**, seul ATAG utilise MITRE ATLAS ; LADDER et TechniqueRAG s'appuient sur ATT&CK, adapté à leur domaine mais pas aux attaques contre les LLM. Pour **D3**, TechniqueRAG et FALCON retrouvent des exemples ou des règles existants, mais pour classer un texte ou générer une règle, et la pertinence de ce qu'ils retrouvent n'est pas évaluée en tant que telle ; aucune approche ne retrouve des cas d'attaque pour une nouvelle attaque contre un LLM. Pour **D4**, seuls FALCON et Self-Refine produisent ou révisent une réponse, et leur contrôle est confié, au moins en partie, au modèle qui l'a produite ; TechniqueRAG ne contrôle que la validité d'un identifiant. Enfin, aucune des approches étudiées ne mesure la propagation des erreurs.

### 2.7.2 Limites de l'état de l'art

L'analyse fait apparaître cinq limites. Pour chacune, nous précisons sa nature : une limite **reconnue par les auteurs**, une limite issue de **notre analyse**, une limite liée à un **transfert de domaine** (la méthode est adaptée à son domaine d'origine, mais pas aux attaques contre les LLM), ou une **question ouverte**, que les travaux étudiés ne traitent pas.

**L1 — Des connaissances tirées de rapports CTI plutôt que de la littérature scientifique** (transfert de domaine). Quatre des six approches exploitent des rapports CTI, qui décrivent des incidents ou des campagnes observés. Ces rapports sont précieux pour les menaces informatiques classiques, mais les attaques contre les LLM sont aujourd'hui surtout décrites dans des articles de recherche, qui présentent à la fois le mécanisme de l'attaque et, souvent, une défense évaluée. Seul ATAG s'appuie sur des articles, et il le fait manuellement, ce que ses auteurs reconnaissent en citant la dérivation automatique de mesures de mitigation comme une perspective.

**L2 — Une taxonomie inadaptée aux attaques contre les LLM** (transfert de domaine et notre analyse). LADDER et TechniqueRAG rattachent les attaques à MITRE ATT&CK, qui ne couvre pas nativement l'injection de *prompt* ou le *jailbreak*. Ce choix correspond à leur domaine, celui des menaces informatiques classiques, où ATT&CK est le référentiel de fait ; il devient une limite dès que l'on s'intéresse aux attaques contre les LLM. Seul ATAG utilise MITRE ATLAS, le référentiel dédié aux systèmes d'IA. Par ailleurs, les approches qui valident un identifiant vérifient qu'il appartient à la taxonomie, ce qui n'établit pas qu'il s'agit de la bonne technique ; TechniqueRAG obtient d'ailleurs des résultats nettement plus faibles sur les descriptions les moins standardisées.

**L3 — Une granularité limitée aux entités ou aux techniques** (notre analyse). Les approches décrivent les attaques sous la forme d'entités et de relations (CTINexus), de schémas rattachés à une technique (LADDER, TechniqueRAG) ou de règles de détection (FALCON). Aucune ne décrit explicitement le déroulement de l'attaque en étapes successives, depuis le canal d'entrée jusqu'à son effet. Or c'est ce niveau de détail qui permet de choisir une défense agissant sur un point précis de l'attaque.

**L4 — Peu de défenses, et une vérification confiée au modèle** (notre analyse). Une seule approche produit une défense, et sa qualité est contrôlée en partie par le modèle qui l'a générée. Les travaux sur l'auto-correction montrent que ce type de vérification est fragile, car un LLM tend à valider ses propres productions [31, 13]. Par ailleurs, aucune des approches étudiées ne décrit explicitement le cas où la littérature ne propose pas de défense : rien n'empêche alors le modèle d'en inventer une.

**L5 — Une traçabilité rarement assurée et des erreurs évaluées étape par étape** (question ouverte). Hormis ATAG, dont les enregistrements proviennent d'articles identifiés, les approches ne permettent pas de retrouver la source précise sur laquelle repose chaque résultat. Surtout, toutes évaluent leurs étapes isolément : la qualité d'une classification, d'une extraction ou d'une règle. Dans le périmètre étudié, aucune ne mesure ce que devient une erreur lorsqu'elle est réutilisée par l'étape suivante, alors que, dans un système qui enchaîne extraction, classification, recherche et génération, c'est cette propagation qui détermine la qualité de la recommandation finale. ATAG, en construisant sa base à la main, évite le coût de l'automatisation sans le mesurer.

Le tableau 2.2 résume, pour chacune de ces limites, sa conséquence pour notre problème, la réponse qu'y apporte CARL et l'expérience du chapitre 4 qui évalue cette réponse.

*Tableau 2.2 — Limites de l'état de l'art, réponses de CARL et évaluation correspondante*

| Limite | Conséquence pour notre problème | Réponse de CARL | Évaluation (chapitre 4) |
|---|---|---|---|
| L1 — Connaissances tirées de rapports CTI | Les attaques contre les LLM, décrites dans des articles, ne sont pas exploitées | Base de cas construite automatiquement à partir d'articles scientifiques | Constitution de la base (4.1) et extraction (4.3) |
| L2 — Taxonomie inadaptée aux LLM ; identifiant valide confondu avec identifiant correct | Une attaque mal classée fausse la recherche des cas | Ancrage dans MITRE ATLAS, validation de l'identifiant, abstention possible | RQ1 : écart entre validité et exactitude (4.4) |
| L3 — Granularité limitée aux entités ou aux techniques | La défense ne vise pas un point précis de l'attaque | Description de l'attaque en trois maillons (chaîne mécanistique) | RQ3 : adéquation au maillon visé (4.6) |
| L4 — Peu de défenses, vérification confiée au modèle | Risque de défense inventée ou auto-approuvée | Recommandation à partir de cas, « null » explicite, vérification par une règle extérieure | RQ3 : comparaison avec le juge LLM et Self-Refine (4.6) |
| L5 — Traçabilité rare, erreurs évaluées étape par étape | Une erreur initiale peut passer inaperçue jusqu'à la recommandation | Citation du cas, de la technique et de l'article ; évaluation sur les mêmes cas | RQ2 : expérience contrôlée (4.5) et synthèse de la propagation (4.7) |

### 2.7.3 Besoins non satisfaits

Ces limites conduisent à la question qui guide le positionnement de notre approche : qu'apporte-t-on par rapport à une approche classique qui combinerait raisonnement à partir de cas, génération augmentée par la recherche et vérification des réponses ? Les travaux étudiés fournissent chacun de ces éléments séparément. Trois besoins restent cependant non satisfaits : construire automatiquement une base de cas d'attaques contre les LLM à partir de la littérature, ancrée dans MITRE ATLAS ; contrôler les recommandations sans dépendre du modèle qui les produit, en tenant compte du mécanisme de l'attaque ; et mesurer, sur les mêmes cas, ce que chaque mécanisme de contrôle garantit réellement et comment les erreurs se propagent d'une étape à l'autre. Le chapitre 3 explique comment CARL entend répondre à ces besoins.

La contribution principale de CARL ne réside donc pas dans la simple combinaison du raisonnement à partir de cas, de la génération augmentée par la recherche et d'un modèle de langage, dont chaque élément existe déjà. Elle réside dans la mesure, à chaque étape et sur les mêmes cas, de l'écart entre la garantie locale apportée par un contrôle et la qualité réellement recherchée : un identifiant valide n'est pas forcément correct, un cas proche n'est pas forcément pertinent, et une recommandation traçable n'est pas forcément adaptée.

## 2.8 Conclusion

Ce chapitre a organisé l'état de l'art selon six axes, qui correspondent aux étapes du problème posé. Collectivement, les travaux étudiés couvrent une grande partie du chemin qui mène d'un texte à une défense : l'extraction et la structuration des connaissances, la classification des attaques, la constitution d'une base de vulnérabilités, le raisonnement à partir de cas, la production de défenses et la vérification des réponses.

Ces apports restent pourtant dispersés. La plupart des approches partent de rapports CTI et visent des menaces informatiques classiques ; seule ATAG s'intéresse aux attaques contre les LLM et utilise MITRE ATLAS, mais à partir d'une base construite à la main. Les vérifications existantes reposent souvent sur le modèle lui-même ou contrôlent la fidélité à une source sans contrôler sa pertinence. Enfin, dans le périmètre étudié, aucun travail ne mesure comment une erreur commise à une étape se transmet aux suivantes. Le message de ce chapitre est donc le suivant : l'enjeu n'est pas seulement de combiner des composants existants, mais de mesurer l'écart entre les garanties locales de chaque étape et la qualité réellement recherchée. Le chapitre 3 présente l'approche proposée, CARL, en partant de ces besoins non satisfaits.
