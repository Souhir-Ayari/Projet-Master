# Plan des corrections — 2e relecture de l'encadrante (mails du 29/11/2026)

Source : « Rapport de correction du mémoire de mastère » (Dr Amal Tarifa), 2 mails du 29/11.
Base de travail finale : `Rapport_Memoire_CARL_1.docx` fourni par l'étudiante (mise en page conservée).
Statut : ☐ à faire · ◐ en cours · ☑ validé

## Étape 0 — Décisions préalables ☐
- Titre : garder « Nexus Intel… » ou adopter la proposition « CARL : Recommandation de défenses contre les attaques visant les LLM par raisonnement à partir de cas et analyse de la propagation des erreurs ».
- RQ2 : refaire l'expérience contrôlée (base A automatique, B identifiants corrigés seulement, C cas non pertinents retirés seulement, D base révisée) sur la machine de l'étudiante, ou reformuler le résultat comme « effet global de la révision de la base ».
- Évaluation humaine : pas de nouvelle campagne → présentée comme exploratoire.
- Bibliographie : actualisation ciblée 2025–2026 (CBR + LLM, recommandation de contre-mesures, vérification indépendante, fiabilité des pipelines), références vérifiées uniquement.

## Étape 1 — Restructuration (prioritaire) ☐
- Fusion des chapitres 3 et 4 → **Chapitre 3 — Approche proposée : CARL** (3.1 Introduction · 3.2 Positionnement scientifique · 3.3 Objectifs et contributions · 3.4 Fondements et formalisation · 3.5 Architecture globale · 3.6 Construction automatique de la base de cas · 3.7 Recommandation et adaptation · 3.8 Vérification et révision · 3.9 Mise en œuvre · 3.10 Conclusion).
- Chapitre 4 — Évaluation expérimentale ; Chapitre 5 — Discussion et limites.
- Chapitre 1 renommé « Contexte et problématique ».
- Tableau 2.2 (comparaison avec CARL) déplacé dans 3.2 ; suppression des redondances entre tableaux 2.2, 3.1 et 4.1.
- Chaque chapitre commence par une introduction et se termine par une conclusion.
- Renumérotation de tous les renvois (chapitres, sections, figures, tableaux).

## Étape 2 — Chapitre 1 ☐
- 1.1 Fondements : familles d'attaques contre les LLM, ATT&CK vs ATLAS, notion de défense, rôle de la CTI (court).
- Problématique reformulée (fiabilité de toute la chaîne + propagation des erreurs).
- Propagation des erreurs présentée comme dimension transversale reliant RQ1–RQ3.
- Justifier pourquoi l'extraction est une évaluation préliminaire et non une RQ.
- Tableau RQ ↔ dimension étudiée ↔ contribution ↔ expérience.

## Étape 3 — Chapitre 2 (état de l'art analytique) ☐
- Organisation par axes : extraction et structuration ; classification et ancrage taxonomique ; bases de connaissances sur les LLM ; CBR et recommandation de défenses ; ancrage, vérification et révision ; évaluation des systèmes multiétapes.
- Approfondir CBR (Aamodt et Plaza, CBR-RAG), CyberRAG, RAGAS, RAGTruth, MiniCheck.
- Question directrice : qu'apporte CARL par rapport à CBR + RAG + vérification ?
- Limites L1–L5 : distinguer limites reconnues par les auteurs, limites de notre analyse, limites de transfert de domaine, questions ouvertes ; restreindre « aucune approche ne mesure… » au périmètre étudié.
- Tableau 2.1 : définir « traitée / partiellement / non traitée » et préciser que l'absence d'information ≠ absence de fonctionnalité.
- Actualisation bibliographique ciblée.

## Étape 4 — Chapitre 3 (CARL) : formalisation ☐
- Positionnement : tableau comparatif avec CARL ; principes de conception propres à CARL.
- Contributions : C1 méthodologique, C2 empirique et analytique ; pour chacune : méthode réutilisée / adaptation au domaine / choix original / résultat expérimental.
- Quatre propriétés : traçabilité, fidélité, adéquation, efficacité (CARL ne démontre pas l'efficacité) ; usage du mot « vérifiable » revu dans tout le mémoire.
- Formalisation : corpus D, base B, cas c = (a, t, d, g, s, …) selon les champs réels du code ; entrées, sorties, conditions d'abstention.
- Cycle CBR ↔ CARL, avec ce qui n'est pas évalué (Retain dynamique, recherche secondaire).
- Équations de la recherche (similarité cosinus, bonus α, filtre par technique, top-k, seuil θ) et rôle exact du bonus quand le filtre est strict.
- Score de généralisabilité : reformulé comme « dépendance apparente à des produits nommés » ; il n'intervient pas dans la sélection ni l'adaptation (vérifié dans le code).
- « Chaîne causale » → représentation structurée du mécanisme de l'attaque (pas d'inférence causale).
- Vérification : formule V(r, c, h) complète (cas retrouvé, défense non nulle, seuils, étiquettes, maillon existant, citation inférée) + pseudo-code de la boucle proposer–vérifier–réviser ; déterministe ≠ correct.
- Citations inférées distinguées des citations produites par le modèle.
- Figures 4.1/4.2 (futures 3.x) : entrées, sorties, contrôles, abstention, boucle de révision, composants non évalués (en pointillés).

## Étape 5 — Chapitre 4 (évaluation) ☐
- Corpus : critères d'inclusion/exclusion, période, stratégie de recherche, répartition par famille, 15 articles sélectionnés vs 14 contributifs ; 119 cas ≠ 119 attaques indépendantes.
- Reproductibilité : modèles et versions, paramètres, prompts (annexe), calibration, sources de non-déterminisme.
- Extraction : évaluation préliminaire ; formules P, R, F1 ; correspondance (fuzzy ≥ 0,85, une entité comptée une fois, calcul global).
- RQ1 : dénominateurs explicites (119, 107, 108, 99) ; 89,9 % et 47,5 % sur des populations différentes ; analyse approfondie de la matrice de confusion ; intra-annotateur ≠ validation indépendante.
- RQ2 : effet global de la révision (ou expérience contrôlée A/B/C/D) ; « référence corrigée manuellement » au lieu de « borne supérieure » ; seuil 0,75 = résultat descriptif ; conclusions exploratoires (4 requêtes).
- RQ3 : compromis couverture/qualité (7/13 servies) ; métriques internes vs critères indépendants ; ancrage 100 % par construction.
- Tableau unique des 18 requêtes (famille, statut, expériences) et justification du cas « extraction du prompt système ».
- Calibration : fonction objectif (indice de Youden), procédure, séparation calibration/test, pertinence des paires.
- Évaluation humaine exploratoire, causes possibles du désaccord.
- Statistiques : méthodes d'IC (Wilson, bootstrap), tests et unités d'analyse, absence de différence ≠ équivalence.

## Étape 6 — Chapitre 5 (discussion) ☐
- Tableau des proxies étendu (classification, récupération, vérification, adaptation, protection non évaluée), relié à la littérature sur l'évaluation RAG et la fiabilité des systèmes multiétapes.
- Distinguer phénomènes observés et hypothèses.
- Menaces à la validité : interne, externe, de construit, des conclusions.

## Étape 7 — Introduction et conclusion générales ☐
- Introduction recentrée : l'automatisation introduit une succession de décisions dont la validité locale ne garantit pas le résultat final ; affirmations générales référencées ; contributions synthétiques ; organisation mise à jour.
- Conclusion : retour à la problématique, deux contributions, réponses aux trois RQ, limites.

## Étape 8 — Titre, résumé et abstract ☐
- Titre (selon décision étape 0) sur la page de garde et partout.
- Résumé/abstract : problématique, approche, protocole, résultats avec dénominateurs, « 43 points de pourcentage de Hit@1 » (ou effet global de la révision), nuance sur la vérification, compromis couverture/qualité, caractère exploratoire ; cohérence FR/EN.

## Étape 9 — Annexes ☐
- Prompts complets, schémas JSON, guide d'annotation, configurations expérimentales (depuis le code du dépôt).

## Étape 10 — Intégration finale ☐
- Report de tout le contenu dans `Rapport_Memoire_CARL_1.docx` en conservant sa page de garde, ses styles et sa mise en page ; mise à jour de la version LaTeX.
