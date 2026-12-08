---
title: "Speech de soutenance — CARL (15 minutes)"
subtitle: "Souhir Ayari · 10 décembre 2026"
---

*Parler lentement. Faire une petite pause après chaque mot en gras.*

# Diapo 1 — Titre

Bonjour à toutes et à tous.

Madame la Présidente, Madame la Rapportrice, je vous remercie d'avoir accepté d'évaluer ce travail. Je remercie aussi mon encadrante, Madame Amal Tarifa, pour son aide et ses conseils tout au long de ce mémoire.

Je souhaite aussi la bienvenue à tous les invités présents aujourd'hui.

Je m'appelle Souhir Ayari et je vous présente CARL : une approche qui recommande des défenses contre les attaques sur les grands modèles de langage, les LLM.

# Diapo 2 — Sommaire

Ma présentation suit ce plan : **d'abord** le contexte et la problématique, **puis** l'état de l'art, **ensuite** l'approche CARL et son évaluation, **et enfin** la discussion et la conclusion.

# Diapo 3 — Introduction

**Aujourd'hui**, les LLM sont partout, et de nouvelles attaques apparaissent : l'injection de *prompt*, le *jailbreak* ou l'empoisonnement des données.

Des défenses existent, **mais** elles sont dispersées dans beaucoup d'articles. **Et** un LLM seul peut inventer une réponse et l'approuver lui-même.

**C'est pourquoi** je propose CARL, avec deux contributions : des recommandations traçables, **et** la mesure de la propagation des erreurs.

# Diapo 4 — Contexte

**Plus précisément**, les LLM sont dans les assistants, les messageries, la recherche et les agents.

**Le problème**, c'est que le modèle prend le texte qu'il reçoit pour des instructions. Un attaquant peut donc le manipuler.

**Pour se protéger**, une recommandation doit être précise, adaptée à l'attaque et traçable, c'est-à-dire liée à sa source.

# Diapo 5 — Question de recherche

**D'où notre question de recherche** : comment utiliser automatiquement la littérature scientifique pour recommander des défenses traçables, **tout en** mesurant ce que garantissent vraiment les contrôles et comment les erreurs se propagent ?

# Diapo 6 — Difficultés

**Pour y répondre**, il y a quatre difficultés.

**La première** : extraire des informations fiables des articles. **La deuxième** : classer l'attaque dans MITRE ATLAS. **La troisième** : retrouver des cas vraiment pertinents. **La quatrième** : recommander une défense vérifiée sans dépendre du modèle.

**En plus**, il y a la propagation des erreurs. **Par exemple**, un *jailbreak* mal classé donne une défense bien citée, **mais** inadaptée.

# Diapo 7 — État de l'art (1/2)

**Voyons maintenant l'état de l'art.**

CTINexus et LADDER extraient des connaissances sur les attaques, **mais** ne proposent pas de défense. FALCON génère des règles de détection, **mais** le modèle contrôle lui-même ce qu'il produit.

# Diapo 8 — État de l'art (2/2)

**Ensuite**, TechniqueRAG classe les attaques dans une taxonomie, **mais** ne mesure pas l'effet d'une erreur sur la suite. ATAG utilise MITRE ATLAS, **mais** sa base est faite à la main. **Enfin**, avec Self-Refine, le modèle juge sa propre réponse.

# Diapo 9 — Synthèse de l'état de l'art

**En résumé**, aucune approche ne couvre les quatre difficultés, **et** aucune ne mesure la propagation des erreurs.

# Diapo 10 — Limites et réponses de CARL

**À partir de ce constat**, CARL répond à chaque limite. **Par exemple**, il construit sa base à partir d'articles scientifiques, il utilise MITRE ATLAS, **et** il vérifie les défenses avec une règle extérieure au modèle.

# Diapo 11 — Positionnement

**Passons à l'approche CARL.**

CARL utilise le raisonnement à partir de cas : pour une nouvelle attaque, il cherche des cas déjà connus et réutilise leur défense.

Il suit quatre principes : chaque recommandation cite son cas ; CARL préfère s'abstenir plutôt qu'inventer ; le modèle propose **mais** une règle décide ; **et** chaque contrôle est évalué.

# Diapo 12 — Objectifs

**L'objectif général** est de transformer la littérature en recommandations traçables. **Pour cela**, il y a cinq objectifs : deux hors ligne, pour construire la base, **et** trois en ligne, pour répondre à une nouvelle attaque.

# Diapo 13 — Pipeline

Ce schéma montre le *pipeline* : **pour chaque limite**, on voit l'étape de CARL qui y répond.

# Diapo 14 — Architecture

CARL a deux phases. **La phase hors ligne** construit la base de cas une seule fois. **La phase en ligne** répond à chaque nouvelle attaque. Tout fonctionne en local.

# Diapo 15 — Phase hors ligne

**Dans la phase hors ligne**, CARL nettoie les articles, **puis** GLiNER extrait les entités, **ensuite** Mistral-7B résume l'attaque et la défense. **Enfin**, CARL vérifie l'identifiant MITRE ATLAS.

**Résultat** : 14 articles donnent une base de 119 cas.

# Diapo 16 — Phase en ligne

**Dans la phase en ligne**, l'analyste décrit une attaque. CARL la découpe en trois maillons : l'entrée, le contournement et l'impact. **Ensuite**, il cherche les trois cas les plus proches. **Puis** le modèle propose une mesure qui cite un cas. **Enfin**, une règle vérifie cette mesure. **Si elle est rejetée**, le modèle a une seule chance de la corriger.

# Diapo 17 — Pourquoi MITRE ATLAS ?

**Pourquoi MITRE ATLAS ?** **Parce qu'**ATT&CK ne couvre pas bien les attaques sur les LLM, **alors qu'**ATLAS les décrit. **Et** le bon niveau de détail change la défense : une injection et un *jailbreak* ne se traitent pas de la même façon.

# Diapo 18 — Récapitulatif

Ce tableau résume les outils et les paramètres. **CARL est construit. Mais que valent vraiment ses garanties ?**

# Diapo 19 — Données

**Pour le savoir**, j'utilise 14 articles, 119 cas, 18 requêtes de test et 76 recommandations notées par deux doctorants.

# Diapo 20 — Protocole

**Le principe de l'évaluation** est simple : pour chaque étape, je compare ce que le contrôle vérifie à ce qu'il doit garantir, sur les mêmes cas.

# Diapo 21 — Extraction

**D'abord**, le choix de l'extracteur. Je choisis GLiNER, **car** il n'invente aucune entité. **En effet**, une erreur à cette étape passe dans toutes les étapes suivantes.

# Diapo 22 — RQ1 : classification

**Première question** : un identifiant valide est-il correct ?

**Non.** 89,9 % des identifiants sont valides, **mais** seulement 47,5 % sont corrects. L'erreur la plus fréquente : un *jailbreak* classé comme injection.

**Donc** la validation garantit la forme, **pas** l'exactitude.

# Diapo 23 — RQ2 : récupération

**Deuxième question** : CARL retrouve-t-il les bons cas ?

Le premier cas est pertinent pour 57,1 % des requêtes. **Quand on corrige** seulement les identifiants, ce taux monte à 92,9 %. **Autrement dit**, 36 des 43 points perdus viennent de la classification. **L'erreur de RQ1 se propage donc à RQ2.**

# Diapo 24 — RQ3 : recommandations

**Troisième question** : une recommandation vérifiée est-elle adaptée ?

Chaque recommandation cite bien un cas : l'ancrage est de 1,00. **Mais** seules 7 requêtes sur 13 reçoivent une réponse, **et** certaines mesures restent inadaptées.

**Donc** traçable ne veut pas dire pertinent.

# Diapo 25 — Synthèse

**En résumé**, ce tableau montre qu'à chaque étape, le contrôle vérifie moins que ce qu'il doit garantir, **et** l'erreur passe à l'étape suivante.

# Diapo 26 — Discussion (1/2)

**J'en tire trois leçons.** **Premièrement**, les contrôles locaux rassurent à tort. **Deuxièmement**, les erreurs se propagent. **Troisièmement**, une défense traçable n'est pas toujours adaptée.

**Ma réponse à la problématique** : CARL rend les erreurs visibles et mesurables, **mais** il ne garantit pas une recommandation correcte.

# Diapo 27 — Discussion (2/2)

**Par rapport à l'état de l'art**, CARL construit sa base automatiquement et mesure la propagation des erreurs, ce qu'aucune approche étudiée ne fait.

**Ce travail a aussi des limites** : un petit corpus, une seule annotatrice, peu de requêtes et un seul modèle. **Enfin**, je préfère qu'il s'abstienne plutôt qu'il propose une mauvaise défense.

# Diapo 28 — Conclusion

**Pour conclure**, ce travail apporte une approche traçable et une analyse de la propagation des erreurs.

**Comme perspectives**, il est utile d'élargir le corpus, d'améliorer la classification **et** de tester les défenses sur des attaques réelles.

# Diapo 29 — Références

Voici les références utilisées. *(Ne pas lire, passer à la diapo suivante.)*

# Diapo 30 — Merci

Merci pour votre attention. Je suis à votre disposition pour vos questions.
