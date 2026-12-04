# Chapitre 5 — Discussion et limites

Le chapitre précédent a présenté les résultats de CARL étape par étape. Ce chapitre les interprète. Il distingue d'abord ce qui a été observé de ce qui reste une hypothèse, puis relie les écarts mesurés à la littérature sur l'évaluation des systèmes de génération augmentée. Il répond ensuite à la problématique, situe l'apport de CARL par rapport à l'état de l'art, discute le compromis entre couverture et solidité, et termine par les menaces à la validité de ce travail.

## 5.1 Interprétation des résultats : la substitution de *proxies*

### 5.1.1 Ce qui a été observé

Les trois questions de recherche aboutissent au même constat. À chaque étape, CARL contrôle une propriété facile à vérifier, que nous appelons un *proxy*, à la place de la propriété réellement recherchée. Le tableau 5.1 rassemble ces *proxies*, l'écart mesuré entre la propriété vérifiée et la propriété visée, et le lien avec la littérature.

*Tableau 5.1 — Propriété vérifiée, propriété visée et écart mesuré à chaque étape*

| Étape | Propriété vérifiée (*proxy*) | Propriété visée | Écart mesuré | Lien avec la littérature |
|---|---|---|---|---|
| Classification | L'identifiant existe dans ATLAS et concerne les LLM | L'identifiant désigne la bonne technique | 89,9 % valides, 47,5 % corrects | Restreindre les candidats (TechniqueRAG [14]) empêche les identifiants inventés, pas les confusions entre techniques voisines |
| Récupération | Le cas est proche (similarité ≥ θ) | Le cas est pertinent et la base couvre l'attaque | Hit@1 de 0,571 ; 36 des 43 points perdus dus aux erreurs de classification ; 3 requêtes hors corpus sur 4 au-dessus de θ | La pertinence du contexte retrouvé est une dimension distincte de la qualité de la réponse (RAGAS [8]) |
| Vérification | La mesure cite un cas | La mesure est fidèle à la défense citée | Ancrage de 1,00 par construction ; similarité médiane de 0,58 avec la défense adaptée contre 0,54 avec une défense sans rapport | Une réponse citée peut rester non fidèle à sa source (RAGTruth [20], MiniCheck [26]) |
| Adaptation | Le maillon visé existe et la mesure lui est proche | La mesure vise le mécanisme de l'attaque | Adéquation mécanistique de 1,00, mais exemple du Base64 et évaluation humaine non concluante | Un critère interne au système ne remplace pas un jugement indépendant ; l'auto-évaluation par un modèle est elle-même biaisée [13, 31] |
| Protection | Aucun contrôle | La mesure empêche l'attaque | Non évaluée | — |

Chaque *proxy* apporte une garantie réelle. La validation empêche les identifiants inventés, le seuil écarte les requêtes clairement hors domaine, et la vérification empêche les recommandations sans source. Mais aucun ne garantit la propriété visée, et l'erreur qui reste à une étape devient l'entrée de l'étape suivante. L'expérience contrôlée de RQ2 le montre directement : corriger les seuls identifiants de la base fait gagner 36 points de Hit@1, sans rien changer au mécanisme de recherche. Une recommandation peut ainsi passer tous les contrôles et rester inadaptée, comme dans l'exemple du *jailbreak* encodé en Base64 : chaque contrôle est satisfait, mais l'erreur se trouve dans l'enchaînement des étapes.

### 5.1.2 Ce qui reste une hypothèse

Plusieurs interprétations dépassent ce que nos résultats démontrent ; nous les présentons comme des hypothèses.

- **Généralité du phénomène.** Tout *pipeline* qui enchaîne extraction, classification, recherche et génération pourrait afficher un bon résultat à la dernière étape tout en ayant hérité d'erreurs importantes au début. Nos résultats le montrent pour CARL, sur un corpus et un modèle ; ils ne le démontrent pas en général.
- **Rôle de la taille du modèle.** La confusion entre *jailbreak* et injection de *prompt* pourrait diminuer avec un modèle plus grand. Nous ne l'avons pas testé.
- **Cause de la confusion.** Nous supposons que la confusion vient de la proximité des deux familles, qui consistent toutes deux à faire suivre au modèle des instructions malveillantes. Cette explication est cohérente avec la matrice de confusion, mais n'a pas été vérifiée par une expérience dédiée.
- **Utilité pour un analyste.** Nous supposons qu'une recommandation traçable est plus utile qu'une recommandation générée librement, parce qu'elle peut être contrôlée. L'évaluation humaine n'a pas permis de le confirmer.

## 5.2 Réponse à la problématique

La problématique de ce mémoire demandait comment exploiter automatiquement les connaissances issues de la littérature scientifique pour recommander des défenses contextualisées et traçables contre les attaques visant les LLM, tout en évaluant les garanties apportées par les mécanismes de contrôle et l'impact de la propagation des erreurs sur la qualité des recommandations.

**Sur le premier volet, la recommandation, la réponse est en partie positive.** CARL construit automatiquement une base de cas à partir d'articles et enregistre de manière fiable l'absence de défense (« null » justifié 21 fois sur 22). Ses recommandations sont **traçables** : chacune cite son cas, sa technique et son article. Avec vérification, aucune recommandation n'est produite sans appui sur un cas, alors que le modèle seul en propose sans aucun ancrage. La représentation de l'attaque en trois maillons permet de cibler une partie précise de l'attaque, et l'acceptation est confiée à une règle extérieure au modèle. Cette réponse a un coût : la configuration retenue ne sert que 7 requêtes sur 13.

**Sur le second volet, l'évaluation des garanties, la réponse est plus nuancée.** Chaque mécanisme de contrôle apporte une garantie plus faible que celle qu'il semble offrir : un identifiant valide n'est correct qu'environ une fois sur deux, un cas proche n'est pas toujours pertinent, et une recommandation traçable n'est pas forcément adaptée ni efficace. L'efficacité réelle des défenses n'a pas été évaluée.

**Sur la propagation des erreurs, la réponse est mesurée.** Les erreurs de classification se transmettent à la récupération, dont elles expliquent l'essentiel de l'échec (36 des 43 points de Hit@1), puis aux recommandations, que le vérificateur accepte dès qu'elles citent un cas, même mal classé. L'apport principal de CARL n'est donc pas d'éliminer les erreurs, mais de les rendre **mesurables** : comme chaque recommandation est traçable, il est possible de remonter jusqu'à l'étape qui a produit une erreur.

## 5.3 Apports par rapport à l'état de l'art

Les résultats permettent de revenir sur les approches étudiées au chapitre 2.

Par rapport à **ATAG**, qui construit à la main sa base de vulnérabilités, CARL construit sa base automatiquement et mesure ce que cette automatisation coûte : 43 points de Hit@1 entre la base automatique et la base vérifiée manuellement, dont 36 sont dus à la seule correction des identifiants. Cette différence correspond à ce que l'effort manuel apporte, une quantité que les bases construites à la main ne rapportent pas.

Par rapport à **FALCON** et **Self-Refine**, qui confient le contrôle au modèle générateur, nos résultats confirment le risque d'auto-approbation dans notre domaine : la critique de Self-Refine a approuvé tous ses plans initiaux, et seulement 13 % de ses recommandations sont ancrées. Le juge LLM accepte également plus de recommandations, avec une adéquation mécanistique plus faible. La séparation entre génération et vérification est donc justifiée.

Par rapport à **TechniqueRAG**, qui restreint les techniques proposées au modèle, nos résultats montrent la limite de ce principe avec un petit modèle : la restriction empêche les identifiants inventés, mais ne suffit pas à séparer des techniques voisines comme le *jailbreak* et l'injection de *prompt*, même avec les définitions officielles.

Enfin, dans le périmètre des travaux étudiés, aucune approche ne mesure la propagation des erreurs entre étapes. C'est l'apport empirique et analytique de ce travail (C2).

## 5.4 Compromis entre couverture et solidité

Les résultats de RQ3 font apparaître un compromis. Un vérificateur strict, comme la règle mécanistique avec étiquettes aux seuils fixés a priori, ne retient que des mesures adéquates sur le plan mécanistique, mais ne sert que 3 requêtes sur 13. À l'inverse, une critique par le même modèle sert toutes les requêtes, parce qu'elle ne rejette rien. Les seuils calibrés se situent entre les deux, avec 7 requêtes servies.

Il n'existe donc pas de « meilleur » vérificateur dans l'absolu : chaque configuration est un point entre couverture et solidité. Dans un contexte de sécurité, nous considérons qu'il est préférable de ne pas répondre plutôt que de proposer une défense inadaptée. Ce choix doit toutefois être annoncé avec le nombre de requêtes laissées sans réponse, et non caché derrière un ancrage de 1,00.

## 5.5 Menaces à la validité

Les menaces à la validité sont présentées selon quatre catégories classiques : validité interne, externe, de construit et des conclusions.

### 5.5.1 Validité interne

La validité interne porte sur la question suivante : les écarts observés sont-ils bien dus aux facteurs étudiés ?

- **Annotation unique et non indépendante.** La revue des cas, qui sert de référence pour RQ1 et RQ2, a été pré-annotée avec un assistant LLM puis vérifiée par une seule personne, qui est aussi l'auteure du système. L'accord mesuré est intra-annotateur (kappa de 0,62 pour la technique) : il indique la cohérence de la revue, mais pas son absence de biais.
- **Techniques des requêtes attribuées à la main.** La technique de chaque requête est fournie au système au lieu d'être produite par le *pipeline*. Les résultats de RQ2 et RQ3 sont donc optimistes : en usage réel, la classification de la requête ajouterait ses propres erreurs. De plus, les techniques des requêtes et celles de la base de référence ont été attribuées par la même personne, ce qui favorise la base D.
- **Calibration dépendante de la revue.** Les paires de calibration sont tirées de la base révisée : les seuils calibrés dépendent donc en partie de la revue manuelle.
- **Non-déterminisme.** La génération de Mistral-7B varie d'une exécution à l'autre, même avec une température de 0,1 : une seconde exécution de notre configuration a donné 14 recommandations sur 9 requêtes au lieu de 9 sur 7. Les résultats de RQ3 portent sur une seule exécution principale.

### 5.5.2 Validité externe

La validité externe porte sur la généralisation des résultats.

- **Corpus.** La base contient 119 cas extraits de 14 articles, sélectionnés de manière raisonnée et non systématique. Le corpus est dominé par le *jailbreak* et l'injection de *prompt*, et plusieurs techniques ATLAS n'ont qu'un seul cas. La structure des confusions observées peut être propre à cette répartition.
- **Modèle.** Un seul modèle de langage, de 7 milliards de paramètres, a été utilisé. Nous ne savons pas si un modèle plus grand réduirait l'écart entre validité et exactitude.
- **Requêtes.** Les 18 requêtes ont été rédigées à la main par l'auteure ; elles sont courtes et en anglais, et ne représentent pas nécessairement les descriptions d'attaques qu'un analyste soumettrait réellement.
- **Composants non évalués.** La recherche secondaire d'articles, qui devait enrichir la base lorsque aucun cas n'est assez proche, est restée désactivée ; l'étape de conservation de nouveaux cas n'est donc validée que pour la construction hors ligne. La génération de variantes adverses, qui testerait si une défense résiste réellement à l'attaque, est seulement décrite.

### 5.5.3 Validité de construit

La validité de construit porte sur la question suivante : les mesures utilisées mesurent-elles bien les propriétés visées ?

- **Pertinence d'un cas.** Dans RQ2, un cas est jugé pertinent si sa technique correcte figure parmi les techniques attendues pour la requête. Un cas de la bonne technique peut pourtant décrire une attaque différente : Hit@k mesure une pertinence par technique, non une pertinence fine.
- **Mesures internes de RQ3.** L'ancrage, l'adaptation et l'adéquation mécanistique sont calculés avec les mêmes outils que le système (similarités entre plongements, recouvrement de mots). La calibration a montré que la similarité sépare mal une défense adaptée d'une défense sans rapport.
- **Hallucination.** La mesure d'hallucination de l'extraction est une mesure légère, propre au domaine, et non un instrument validé.
- **Efficacité.** Aucune mesure ne porte sur l'efficacité réelle d'une défense contre l'attaque.

### 5.5.4 Validité des conclusions

La validité des conclusions porte sur la solidité statistique des résultats.

- **Petits effectifs.** L'évaluation repose sur 14 requêtes couvertes pour RQ2, 13 pour RQ3 et 4 requêtes hors corpus ; l'extraction a été évaluée sur un seul article annoté, dont l'annotation s'est révélée incomplète. Les intervalles de confiance sont larges, et seul l'écart de 43 points de Hit@1 entre les bases A et D est clairement soutenu par les intervalles.
- **Observations corrélées.** Les cas d'un même article ne sont pas indépendants ; les intervalles calculés sur les 119 cas sont donc trop étroits.
- **Comparaisons multiples et absence de différence.** Plusieurs configurations sont comparées sur les mêmes requêtes, sans correction pour comparaisons multiples. À l'inverse, l'absence de différence significative dans l'évaluation humaine (p ≥ 0,34) ne démontre pas que les configurations se valent : l'accord entre évaluateurs est inférieur au hasard et la puissance des tests est faible.

## 5.6 Conclusion

Les résultats de CARL s'expliquent par une même substitution de *proxies*, répétée à chaque étape et propagée d'une étape à l'autre ; l'expérience contrôlée de RQ2 montre que les erreurs de classification expliquent l'essentiel de l'échec de la récupération. CARL répond en partie à la problématique : ses recommandations sont traçables et mieux ciblées, mais leur qualité reste limitée par la classification, et leur efficacité n'est pas démontrée. Son apport principal est de rendre ces erreurs mesurables. Ces conclusions doivent être lues à la lumière des menaces à la validité présentées, en particulier l'annotation unique, les techniques des requêtes fournies à la main et la taille du corpus. La conclusion générale reprend ces apports et propose des perspectives.
