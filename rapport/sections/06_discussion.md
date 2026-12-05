# Chapitre 5 — Discussion et limites

## Introduction

Le chapitre précédent a présenté les résultats de CARL étape par étape. Ce chapitre ne reprend pas ces chiffres un à un : il en tire trois enseignements, distingue ce que les expériences démontrent de ce qu'elles suggèrent seulement, puis répond directement à la problématique. Il situe ensuite l'apport de CARL par rapport à l'état de l'art et se termine par les menaces à la validité de ce travail.

## 5.1 Discussion des résultats : trois enseignements

### 5.1.1 Enseignement 1 : les contrôles locaux peuvent donner une impression trompeuse de fiabilité

Chaque étape de CARL dispose d'un contrôle, et chacun de ces contrôles est presque toujours satisfait : les identifiants sont valides dans neuf cas sur dix, et les recommandations acceptées sont toutes rattachées à une source. Pris isolément, ces taux donnent l'image d'un système fiable. Pourtant, l'existence d'un identifiant dans ATLAS ne garantit pas qu'il soit correct : moins de la moitié des identifiants validés désignent la bonne technique. Un contrôle local vérifie une propriété facile à contrôler, que nous appelons un *proxy*, à la place de la propriété réellement recherchée. Le danger ne vient pas du contrôle lui-même, qui apporte une garantie réelle, mais de la confiance qu'on lui accorderait au-delà de ce qu'il vérifie.

### 5.1.2 Enseignement 2 : les erreurs initiales affectent les étapes suivantes

Les erreurs ne restent pas dans l'étape où elles apparaissent. L'expérience contrôlée de RQ2 le montre de façon quantitative : la correction des seuls identifiants améliore sensiblement la récupération, sans rien changer au mécanisme de recherche. Une erreur commise lors de la construction de la base, hors ligne, se transmet donc à la recherche des cas, en ligne, puis aux recommandations, qui s'appuient sur les cas retrouvés. Évaluer chaque étape séparément ne suffit pas : il faut suivre une erreur d'une étape à l'autre, sur les mêmes cas.

### 5.1.3 Enseignement 3 : la traçabilité ne suffit pas à garantir la qualité de la recommandation

Une recommandation peut être associée à une source, satisfaire tous les critères internes du vérificateur et rester inadaptée à l'attaque, comme l'exemple du *jailbreak* encodé en Base64 l'a montré. La traçabilité permet de contrôler l'origine d'une recommandation et de remonter jusqu'à l'étape qui a produit une erreur ; elle ne démontre ni l'adéquation de la mesure, ni son efficacité contre l'attaque.

Le tableau 5.1 rassemble, pour chaque étape, la propriété vérifiée, la propriété visée et l'écart mesuré, et relie ces écarts à la littérature.

*Tableau 5.1 — Propriété vérifiée, propriété visée et écart mesuré à chaque étape*

| Étape | Propriété vérifiée (*proxy*) | Propriété visée | Écart mesuré | Lien avec la littérature |
|---|---|---|---|---|
| Classification | L'identifiant existe dans ATLAS et concerne les LLM | L'identifiant désigne la bonne technique | 89,9 % valides, 47,5 % corrects | Restreindre les candidats (TechniqueRAG [14]) empêche les identifiants inventés, pas les confusions entre techniques voisines |
| Récupération | Le cas est proche (similarité ≥ θ) | Le cas est pertinent et la base couvre l'attaque | Hit@1 de 0,571 ; 36 des 43 points perdus dus aux erreurs de classification ; 3 requêtes hors corpus sur 4 au-dessus de θ | La pertinence du contexte retrouvé est une dimension distincte de la qualité de la réponse (RAGAS [8]) |
| Vérification | La mesure cite un cas | La mesure est fidèle à la défense citée | Ancrage de 1,00 par construction ; similarité médiane de 0,58 avec la défense adaptée contre 0,54 avec une défense sans rapport | Une réponse citée peut rester non fidèle à sa source (RAGTruth [20], MiniCheck [26]) |
| Adaptation | Le maillon visé existe et la mesure lui est proche | La mesure vise le mécanisme de l'attaque | Adéquation mécanistique de 1,00, mais exemple du Base64 et évaluation humaine non concluante | Un critère interne au système ne remplace pas un jugement indépendant ; l'auto-évaluation par un modèle est elle-même biaisée [13, 31] |
| Protection | Aucun contrôle | La mesure empêche l'attaque | Non évaluée | — |

## 5.2 Ce que les expériences démontrent, suggèrent ou laissent ouvert

Les résultats n'ont pas tous le même statut. Nous distinguons trois niveaux.

**Ce que les expériences démontrent**, dans les conditions de ce travail (corpus de 14 articles, revue par une seule annotatrice, 18 requêtes) :

- un identifiant ATLAS valide n'est pas nécessairement correct : 107 identifiants sur 119 sont valides, mais 47 sur 99 seulement sont corrects ;
- dans cette base, les erreurs de classification expliquent l'essentiel de la dégradation de la récupération (36 des 43 points de Hit@1) ;
- une recommandation acceptée par la règle peut citer un cas sans être adaptée à l'attaque ;
- le vérificateur retenu ne fournit une recommandation que pour 7 des 13 requêtes couvertes.

**Ce que les résultats suggèrent**, sans le démontrer :

- la confusion entre *jailbreak* et injection de *prompt* viendrait de la proximité de ces deux familles, qui consistent toutes deux à faire suivre au modèle des instructions malveillantes ; cette explication est cohérente avec la matrice de confusion, mais n'a pas été testée par une expérience dédiée ;
- la référence manuelle de l'extraction serait incomplète, comme le suggère l'audit exploratoire de 30 faux positifs ;
- la règle mécanistique produirait des recommandations mieux ciblées que la génération libre, d'après les mesures internes, sans que l'évaluation humaine ne le confirme.

**Ce qui reste une hypothèse** à vérifier sur un corpus plus large :

- un modèle plus grand réduirait l'écart entre validité et exactitude de la classification ;
- le même phénomène de propagation se retrouverait dans d'autres *pipelines* qui enchaînent extraction, classification, recherche et génération ; nos résultats ne permettent pas de le généraliser à tous les systèmes RAG ou CBR ;
- une recommandation traçable serait plus utile à un analyste qu'une recommandation générée librement.

## 5.3 Réponse à la problématique

La problématique demandait comment exploiter automatiquement la littérature scientifique pour recommander des défenses contextualisées et traçables contre les attaques visant les LLM, tout en évaluant les garanties apportées par les mécanismes de contrôle et l'impact de la propagation des erreurs.

**Ce que CARL apporte.** CARL construit automatiquement une base de cas à partir d'articles, enregistre de manière fiable l'absence de défense (« null » justifié 21 fois sur 22), et produit des recommandations traçables : chacune cite son cas, sa technique et son article, et son acceptation est décidée par une règle extérieure au modèle. Surtout, cette traçabilité permet de mesurer ce que chaque contrôle garantit et de suivre la propagation des erreurs.

**Ce que CARL ne garantit pas.** CARL ne garantit ni l'exactitude de la classification, ni la pertinence des cas retrouvés, ni l'adéquation ou l'efficacité des recommandations acceptées. Il s'abstient en outre pour près de la moitié des requêtes couvertes.

**Conclusion scientifique.** La traçabilité et les contrôles déterministes permettent de mieux observer et diagnostiquer les erreurs d'un *pipeline* de recommandation, mais ils ne suffisent pas à garantir une recommandation correcte.

## 5.4 Apports par rapport à l'état de l'art

Les résultats permettent de revenir sur les approches étudiées au chapitre 2.

Par rapport à **ATAG**, qui construit à la main sa base de vulnérabilités, CARL construit sa base automatiquement et mesure ce que cette automatisation coûte : 43 points de Hit@1 entre la base automatique et la base vérifiée manuellement, dont 36 sont dus à la seule correction des identifiants. Cette différence correspond à ce que l'effort manuel apporte, une quantité que les bases construites à la main ne rapportent pas.

Par rapport à **FALCON** et **Self-Refine**, qui confient le contrôle au modèle générateur, nos résultats confirment le risque d'auto-approbation dans notre domaine : la critique de Self-Refine a approuvé tous ses plans initiaux, et seulement 13 % de ses recommandations sont ancrées. Le juge LLM accepte également plus de recommandations, avec une adéquation mécanistique plus faible. La séparation entre génération et vérification est donc justifiée.

Par rapport à **TechniqueRAG**, qui restreint les techniques proposées au modèle, nos résultats montrent la limite de ce principe avec un petit modèle : la restriction empêche les identifiants inventés, mais ne suffit pas à séparer des techniques voisines comme le *jailbreak* et l'injection de *prompt*, même avec les définitions officielles.

Enfin, dans le périmètre des travaux étudiés, aucune approche ne mesure la propagation des erreurs entre étapes. C'est l'apport empirique et analytique de ce travail (C2).

## 5.5 Compromis entre couverture et sélectivité

Les résultats de RQ3 font apparaître un compromis. Un vérificateur strict, comme la règle mécanistique avec étiquettes aux seuils fixés a priori, ne retient que des mesures adéquates sur le plan mécanistique, mais ne sert que 3 requêtes sur 13. À l'inverse, une critique par le même modèle sert toutes les requêtes, parce qu'elle ne rejette rien. Les seuils calibrés se situent entre les deux, avec 7 requêtes servies.

Il n'existe donc pas de « meilleur » vérificateur dans l'absolu : chaque configuration est un point entre couverture et solidité. Dans un contexte de sécurité, nous considérons qu'il est préférable de ne pas répondre plutôt que de proposer une défense inadaptée. Ce choix doit toutefois être annoncé avec le nombre de requêtes laissées sans réponse, et non caché derrière un ancrage de 1,00.

## 5.6 Menaces à la validité

Le tableau 5.2 relie chacune des principales menaces à sa conséquence concrète sur les résultats. Ces limites ne remettent pas en cause les observations faites ; elles en précisent la portée.

*Tableau 5.2 — Menaces à la validité et conséquences sur les résultats*

| Menace | Conséquence sur les résultats |
|---|---|
| Corpus de 14 articles, dominé par le *jailbreak* et l'injection de *prompt* | Généralisation limitée à d'autres attaques et à d'autres corpus |
| Annotation de référence réalisée par une seule personne, avec une pré-annotation par un LLM | Référence potentiellement subjective ; accord intra-annotateur seulement |
| Évaluation de l'extraction sur un seul article | Conclusion limitée sur GLiNER |
| Techniques ATLAS des requêtes fournies manuellement | Évaluation partielle du *pipeline* de bout en bout |
| Faible nombre de requêtes (14 couvertes, 4 hors corpus) | Incertitude sur les résultats de récupération et de recommandation |
| Faible accord entre évaluateurs humains | Conclusions limitées sur la qualité perçue des recommandations |
| Non-déterminisme du modèle de langage | Variabilité possible des résultats d'une exécution à l'autre |

Les menaces à la validité sont présentées selon quatre catégories classiques : validité interne, externe, de construit et des conclusions.

### 5.6.1 Validité interne

La validité interne porte sur la question suivante : les écarts observés sont-ils bien dus aux facteurs étudiés ?

- **Annotation unique et non indépendante.** La revue des cas, qui sert de référence pour RQ1 et RQ2, a été pré-annotée avec un assistant LLM puis vérifiée par une seule personne, qui est aussi l'auteure du système. L'accord mesuré est intra-annotateur (kappa de 0,62 pour la technique) : il indique la cohérence de la revue, mais pas son absence de biais.
- **Techniques des requêtes attribuées à la main.** La technique de chaque requête est fournie au système au lieu d'être produite par le *pipeline*. Les résultats de RQ2 et RQ3 sont donc optimistes : en usage réel, la classification de la requête ajouterait ses propres erreurs. De plus, les techniques des requêtes et celles de la base de référence ont été attribuées par la même personne, ce qui favorise la base D.
- **Calibration dépendante de la revue.** Les paires de calibration sont tirées de la base révisée : les seuils calibrés dépendent donc en partie de la revue manuelle.
- **Non-déterminisme.** La génération de Mistral-7B varie d'une exécution à l'autre, même avec une température de 0,1 : une seconde exécution de notre configuration a donné 14 recommandations sur 9 requêtes au lieu de 9 sur 7. Les résultats de RQ3 portent sur une seule exécution principale.

### 5.6.2 Validité externe

La validité externe porte sur la généralisation des résultats.

- **Corpus.** La base contient 119 cas extraits de 14 articles, sélectionnés de manière raisonnée et non systématique. Le corpus est dominé par le *jailbreak* et l'injection de *prompt*, et plusieurs techniques ATLAS n'ont qu'un seul cas. La structure des confusions observées peut être propre à cette répartition.
- **Modèle.** Un seul modèle de langage, de 7 milliards de paramètres, a été utilisé. Nous ne savons pas si un modèle plus grand réduirait l'écart entre validité et exactitude.
- **Requêtes.** Les 18 requêtes ont été rédigées à la main par l'auteure ; elles sont courtes et en anglais, et ne représentent pas nécessairement les descriptions d'attaques qu'un analyste soumettrait réellement.
- **Composants non évalués.** La recherche secondaire d'articles, qui devait enrichir la base lorsque aucun cas n'est assez proche, est restée désactivée ; l'étape de conservation de nouveaux cas n'est donc validée que pour la construction hors ligne. La génération de variantes adverses, qui testerait si une défense résiste réellement à l'attaque, est seulement décrite.

### 5.6.3 Validité de construit

La validité de construit porte sur la question suivante : les mesures utilisées mesurent-elles bien les propriétés visées ?

- **Pertinence d'un cas.** Dans RQ2, un cas est jugé pertinent si sa technique correcte figure parmi les techniques attendues pour la requête. Un cas de la bonne technique peut pourtant décrire une attaque différente : Hit@k mesure une pertinence par technique, non une pertinence fine.
- **Mesures internes de RQ3.** L'ancrage, l'adaptation et l'adéquation mécanistique sont calculés avec les mêmes outils que le système (similarités entre plongements, recouvrement de mots). La calibration a montré que la similarité sépare mal une défense adaptée d'une défense sans rapport.
- **Hallucination.** La mesure d'hallucination de l'extraction est une mesure légère, propre au domaine, et non un instrument validé.
- **Efficacité.** Aucune mesure ne porte sur l'efficacité réelle d'une défense contre l'attaque.

### 5.6.4 Validité des conclusions

La validité des conclusions porte sur la solidité statistique des résultats.

- **Petits effectifs.** L'évaluation repose sur 14 requêtes couvertes pour RQ2, 13 pour RQ3 et 4 requêtes hors corpus ; l'extraction a été évaluée sur un seul article annoté, dont l'annotation s'est révélée incomplète. Les intervalles de confiance sont larges, et seul l'écart de 43 points de Hit@1 entre les bases A et D est clairement soutenu par les intervalles.
- **Observations corrélées.** Les cas d'un même article ne sont pas indépendants ; les intervalles calculés sur les 119 cas sont donc trop étroits.
- **Comparaisons multiples et absence de différence.** Plusieurs configurations sont comparées sur les mêmes requêtes, sans correction pour comparaisons multiples. À l'inverse, l'absence de différence significative dans l'évaluation humaine (p ≥ 0,34) ne démontre pas que les configurations se valent : l'accord entre évaluateurs est inférieur au hasard et la puissance des tests est faible.

## 5.7 Conclusion

Ce chapitre a dégagé trois enseignements : les contrôles locaux peuvent donner une impression trompeuse de fiabilité, les erreurs initiales affectent les étapes suivantes, et la traçabilité ne suffit pas à garantir la qualité d'une recommandation. CARL répond en partie à la problématique : ses recommandations sont traçables et ses erreurs deviennent mesurables, mais leur qualité reste limitée par la classification, et leur efficacité n'est pas démontrée. Ces conclusions doivent être lues à la lumière des menaces à la validité, en particulier l'annotation par une seule personne, les techniques des requêtes fournies à la main et la taille du corpus. La conclusion générale reprend ces apports et propose des perspectives.
