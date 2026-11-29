# Conclusion générale et perspectives

Ce mémoire est parti de la problématique suivante : comment exploiter automatiquement les connaissances issues de la littérature scientifique pour recommander des défenses contextualisées et traçables contre les attaques visant les LLM, tout en évaluant les garanties apportées par les mécanismes de contrôle et l'impact de la propagation des erreurs sur la qualité des recommandations ?

Pour y répondre, nous avons proposé CARL (*Case-based Attack Remediation for LLMs*), une approche fondée sur le raisonnement à partir de cas. CARL construit automatiquement une base de cas à partir d'articles scientifiques : GLiNER extrait les entités, Mistral-7B résume l'attaque et la défense, et chaque cas est rattaché à une technique MITRE ATLAS contrôlée, ou porte une abstention, avec une valeur « null » explicite lorsque l'article ne propose aucune défense. Face à une nouvelle attaque, CARL la décrit en trois maillons, retrouve les cas les plus proches, adapte leur défense au maillon qu'elle doit casser, puis soumet la recommandation à une règle déterministe extérieure au modèle.

**Réponses aux questions de recherche.** L'évaluation a porté sur chaque étape séparément, sur une base de 119 cas extraits de 14 articles et sur 18 requêtes de test.

- **RQ1 — Classification.** Un identifiant validé ne désigne pas toujours la bonne technique : 89,9 % des identifiants sont valides (107 sur 119), mais seulement 47,5 % des identifiants validés sont corrects (47 sur 99). Le modèle confond surtout le *jailbreak* et l'injection de *prompt*.
- **RQ2 — Récupération.** Le cas le plus proche n'est pertinent que pour 8 requêtes couvertes sur 14 (Hit@1 = 0,571), contre 14 sur 14 sur la base révisée. L'expérience contrôlée montre que la correction des seuls identifiants explique 36 de ces 43 points : les erreurs de classification sont la principale cause de l'échec de la récupération. Le seuil de similarité ne signale pas de manière fiable les attaques non couvertes.
- **RQ3 — Recommandation.** Toutes les recommandations retenues sont ancrées dans un cas, par construction, mais une recommandation peut citer un cas et rester inadaptée à l'attaque. La règle de contrôle calibrée améliore les mesures internes d'adaptation et d'adéquation, au prix de 7 requêtes servies sur 13 ; l'évaluation humaine, exploratoire, ne permet pas de trancher.

**Contributions.** La première contribution, méthodologique, est CARL lui-même : une approche dont chaque recommandation est **traçable**, puisqu'elle est accompagnée du cas cité, de sa technique ATLAS, de son article d'origine et du verdict du vérificateur. La seconde, empirique et analytique, est la mesure de la propagation des erreurs : à chaque étape, le contrôle vérifie une propriété plus faible que celle recherchée, et l'erreur d'une étape devient l'entrée de la suivante. C'est la traçabilité de CARL qui rend cette mesure possible.

CARL est donc traçable, mais pas sûr par nature. Ce résultat rappelle qu'un bon score à la dernière étape d'un *pipeline* ne suffit pas, et qu'il faut mesurer séparément, à chaque étape, ce que le système vérifie et ce qu'il est censé garantir.

**Limites.** Ces conclusions restent exploratoires. Elles reposent sur un corpus de 14 articles dominé par le *jailbreak* et l'injection de *prompt*, sur une revue des cas faite par une seule personne, sur un seul modèle de 7 milliards de paramètres et sur peu de requêtes, dont la technique a été fournie à la main. L'efficacité réelle des défenses recommandées n'a pas été évaluée.

**Perspectives.** Les limites mises en évidence ouvrent plusieurs pistes de travail.

**Améliorer la classification.** La classification est le point faible du *pipeline*, et son erreur se propage aux étapes suivantes. Une première piste consiste à tester des modèles plus grands, ou à mieux séparer les techniques voisines comme le *jailbreak* et l'injection de *prompt*, puis à vérifier, avec l'expérience contrôlée de RQ2, si le gain se transmet à la récupération.

**Classer automatiquement les requêtes.** Dans nos expériences, la technique de chaque requête était fournie à la main. La produire avec le *pipeline* permettrait de mesurer la propagation des erreurs en conditions réelles.

**Trouver un meilleur signal de couverture.** La similarité seule ne permet pas de savoir quand la base ne couvre pas une attaque. Un autre critère devra être étudié, afin que CARL sache dire de façon fiable qu'il ne connaît pas une attaque.

**Activer la recherche secondaire d'articles.** Ce composant, implémenté mais désactivé dans ce travail, permettrait d'enrichir la base lorsqu'une attaque n'est pas couverte, et de valider l'étape de conservation des nouveaux cas. Il dépend toutefois d'un signal de couverture fiable.

**Tester l'efficacité des défenses.** La règle actuelle contrôle le lien entre une mesure et sa source, mais pas son efficacité. La génération de variantes adverses de l'attaque, conçues pour contourner la défense proposée, permettrait de vérifier si la mesure résiste réellement.

**Renforcer l'évaluation.** Les conclusions de ce travail devront être confirmées sur un corpus plus large et plus varié, couvrant d'autres tactiques ATLAS. La revue des cas devra être reprise par un annotateur indépendant, et l'évaluation humaine menée avec davantage d'évaluateurs, de préférence des spécialistes de la sécurité, qui reçoivent exactement les mêmes documents et suivent une séance de calibration commune.
