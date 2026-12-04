# Conclusion générale

**Le problème.** Les attaques contre les grands modèles de langage, comme l'injection de *prompt*, le *jailbreak* ou l'empoisonnement des données, sont décrites dans une littérature scientifique abondante, qu'un analyste ne peut pas transformer à la main en mesures de défense. Automatiser ce passage de la publication à la protection suppose d'enchaîner plusieurs étapes, chacune contrôlée localement ; or la validité locale de chaque décision ne garantit pas la qualité de la recommandation finale.

**Les deux contributions.** Ce mémoire a proposé CARL (*Case-based Attack Remediation for LLMs*). La première contribution est une approche traçable de construction d'une base de cas et de recommandation de défenses : la base est construite automatiquement à partir d'articles et ancrée dans MITRE ATLAS, et chaque recommandation cite le cas, la technique et l'article sur lesquels elle repose, avant d'être acceptée ou rejetée par une règle extérieure au modèle. La seconde contribution est une analyse empirique des écarts entre les propriétés vérifiées par les mécanismes de contrôle et les propriétés réellement recherchées, ainsi que de la propagation des erreurs d'une étape à l'autre.

**Les résultats essentiels.** Sur une base de 119 cas extraits de 14 articles et 18 requêtes de test :

- **RQ1 — Classification** : 89,9 % des identifiants ATLAS sont valides (107 sur 119), mais seuls 47,5 % des identifiants validés sont corrects (47 sur 99), principalement à cause de la confusion entre *jailbreak* et injection de *prompt* ;
- **RQ2 — Récupération** : le premier cas retrouvé n'est pertinent que pour 8 requêtes couvertes sur 14, et la correction des seuls identifiants permet de récupérer 36 des 43 points de Hit@1 perdus ;
- **RQ3 — Recommandation** : toutes les recommandations acceptées sont rattachées à une source, mais certaines restent inadaptées, et le vérificateur retenu ne sert que 7 requêtes sur 13 ; l'évaluation humaine, exploratoire, ne permet pas de trancher.

**Ce que les expériences ont démontré.** À chaque étape, le contrôle vérifie une propriété plus faible que celle qui est recherchée : un identifiant valide n'est pas forcément correct, un cas proche n'est pas forcément pertinent, et une recommandation traçable n'est pas forcément adaptée. Ces écarts se transmettent d'une étape à l'autre. La traçabilité et les contrôles déterministes permettent donc de mieux observer et diagnostiquer les erreurs, mais ils ne suffisent pas à garantir une recommandation correcte.

**Les limites.** Ces conclusions restent exploratoires. Elles reposent sur un corpus de 14 articles, sur une revue des cas réalisée par une seule personne, sur un seul modèle de 7 milliards de paramètres et sur peu de requêtes, dont la technique a été fournie à la main. L'efficacité réelle des défenses recommandées n'a pas été évaluée.

**Perspectives.** Trois perspectives nous paraissent prioritaires :

1. **élargir le corpus et améliorer la validation des annotations**, avec des articles couvrant d'autres tactiques ATLAS et une revue des cas reprise par un annotateur indépendant ;
2. **améliorer la classification et la récupération des cas**, par exemple avec des modèles plus grands ou des règles de distinction entre techniques voisines, en vérifiant grâce à l'expérience contrôlée de RQ2 si le gain se transmet à la récupération ;
3. **évaluer les défenses recommandées dans des scénarios d'attaque réels**, par exemple en générant des variantes de l'attaque conçues pour contourner la mesure proposée.

La recherche secondaire d'articles, implémentée mais non évaluée dans ce travail, pourrait ensuite enrichir la base lorsqu'une attaque n'est pas couverte, à condition de disposer d'un signal de couverture plus fiable que la seule similarité.
