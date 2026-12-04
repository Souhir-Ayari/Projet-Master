# Fiche de défense orale — trois questions sensibles

## 1. « Avec 47,5 % d'identifiants corrects, l'approche CARL n'est-elle pas invalide ? »

- Le chiffre de 47,5 % mesure l'exactitude de **la classification automatique par un modèle de 7 milliards de paramètres**, et non la validité de toute l'approche.
- C'est précisément ce que l'évaluation cherchait à mesurer : l'écart entre un identifiant **valide** (89,9 %) et un identifiant **correct** (47,5 %). Mettre cet écart en évidence est un résultat de la contribution C2, pas un échec caché.
- Les autres mécanismes fonctionnent comme prévu : les identifiants inventés sont écartés, les « null » sont justifiés 21 fois sur 22, et la base révisée atteint un Hit@1 de 1,000.
- L'expérience contrôlée montre que l'essentiel de la perte vient de la classification (36 des 43 points) : on sait donc quelle étape améliorer en priorité.

## 2. « Un ancrage de 100 % ne signifie-t-il pas que les recommandations sont efficaces ? »

- Non. L'ancrage de 1,00 est obtenu **par construction** : les mesures rejetées sont supprimées, donc toutes les mesures restantes citent une source.
- Il signifie seulement que chaque recommandation est **rattachée à un cas** (traçabilité). Il ne dit rien de son **adéquation** à l'attaque, ni de son **efficacité**.
- L'exemple du *jailbreak* en Base64 le montre : une mesure peut citer un cas, passer tous les contrôles et ne pas répondre à l'attaque.
- L'efficacité réelle n'a pas été testée : c'est une perspective (tester les défenses sur des variantes de l'attaque).

## 3. « Avec 14 articles et une évaluation humaine non concluante, que valent les résultats sur la propagation des erreurs ? »

- Les limites sont reconnues dans le mémoire (corpus, annotation par une seule personne, 18 requêtes, faible accord entre évaluateurs).
- Mais le résultat sur la propagation ne dépend pas de l'évaluation humaine : il repose sur une **expérience contrôlée** qui ne change qu'un facteur à la fois (bases A, B, C, D), sur les mêmes cas et les mêmes requêtes.
- Le résultat est reproductible : l'expérience redonne exactement les valeurs publiées (0,571 et 1,000).
- Il est présenté comme exploratoire : il montre que le phénomène existe dans ce cadre, et il fournit une méthode pour le mesurer sur un corpus plus large.
