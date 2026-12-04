# Plan des corrections — 3e relecture de l'encadrante (mail « amélioration » du 02/12/2026)

**Base de travail :** dernière version validée par l'étudiante, `rapport/Rapport_Memoire_CARL_final.docx` (version déposée le 01/12), dont le contenu est identique aux sources `rapport/sections/*.md`.
**Méthode :** modifications rédigées dans les sources, puis report dans le Word de l'étudiante (page de garde et mise en page conservées). Version LaTeX produite seulement après validation du Word.
**Échéance :** envoi de la version corrigée aux membres du jury **au plus tard samedi 05/12 au soir** (mail de l'encadrante du 04/12). Soutenance : jeudi 10/12/2026 à 14 h 30.
**Principe fixé par l'encadrante :** aucune nouvelle expérience ; mieux exploiter et interpréter les résultats existants, avec des conclusions proportionnées.

Légende : ☐ à faire · ◐ en partie présent dans la version actuelle · ☑ déjà présent (à vérifier seulement).
Données : **[dispo]** calculable avec les fichiers déjà disponibles · **[PC]** nécessite un fichier présent seulement sur le PC de l'étudiante.

---

## Étape 1 — Introduction générale

| N° | Modification demandée | État actuel | Action |
|---|---|---|---|
| 1.1 | Scénario illustrant le problème : un article décrit une attaque et une défense → extraction et classification → une erreur de classification conduit à retrouver un cas inadapté → recommandation incorrecte mais citant une source existante → les contrôles locaux ne garantissent pas la qualité finale | ◐ Idée présente (3e paragraphe), sans scénario concret | Ajouter un paragraphe-scénario, après la présentation des attaques ; s'appuyer sur l'exemple réel du *jailbreak* encodé en Base64 (figure 4.5) |
| 1.2 | Annoncer C1 (approche traçable de construction d'une base de cas et de recommandation) et C2 (analyse empirique des écarts entre propriétés vérifiées et recherchées, et de la propagation des erreurs) | ◐ Deux contributions déjà annoncées | Reprendre exactement la formulation de l'encadrante ; préciser que CARL n'est ni une nouvelle architecture de LLM ni un nouvel algorithme d'apprentissage : contribution méthodologique et expérimentale |
| 1.3 | Annoncer les résultats essentiels : 89,9 % d'identifiants valides ; 47,5 % de corrects parmi les validés retenus ; gain après correction des identifiants (36 des 43 points de Hit@1) ; couverture limitée du vérificateur (7 requêtes sur 13) | ☐ Absents de l'introduction | Ajouter un paragraphe « Principaux résultats », en précisant qu'ils ne constituent pas une preuve d'efficacité globale de CARL |

## Étape 2 — Chapitre 1 (Contexte et problématique)

| N° | Modification demandée | État actuel | Action |
|---|---|---|---|
| 2.1 | Tableau comparatif « type d'attaque / objectif / exemple de défense » (injection directe, injection indirecte, *jailbreak*, empoisonnement) | ☐ | Ajouter le tableau en 1.1 (nouveau tableau 1.1 ; l'actuel tableau 1.1 devient 1.2) avec les références déjà citées pour chaque défense |
| 2.2 | Expliquer pourquoi deux attaques proches peuvent exiger des défenses différentes | ☐ | Paragraphe après le tableau (ex. : injection directe vs indirecte, même mécanisme mais point d'entrée différent) |
| 2.3 | Terminer 1.2–1.3 par une synthèse en quatre difficultés : extraction fiable ; classification dans une taxonomie spécialisée ; recherche de cas pertinents et non seulement proches ; recommandations adaptées, vérifiables et traçables | ◐ Quatre difficultés + une transversale, formulées autrement | Reformuler les quatre difficultés avec les intitulés de l'encadrante et ajouter un paragraphe de synthèse menant aux objectifs de CARL ; garder la propagation comme dimension transversale |
| 2.4 | RQ alignées sur le chapitre 4 : RQ1 = écart validité/exactitude ; RQ2 = pertinence des cas et effet des erreurs de classification ; RQ3 = propriétés vérifiées par le contrôle et qualité perçue | ◐ | Reformuler RQ3 (« qualité perçue » au lieu de « défense adaptée ») ; ajouter que RQ3 ne teste pas l'efficacité réelle des défenses |
| 2.5 | Périmètre : CARL produit des recommandations à partir de la littérature et n'est pas un système de validation opérationnelle des défenses | ☐ | Ajouter une phrase explicite en 1.5 |

## Étape 3 — Chapitre 2 (État de l'art)

| N° | Modification demandée | État actuel | Action |
|---|---|---|---|
| 3.1 | Pour chaque approche (CTINexus, LADDER, TechniqueRAG, FALCON, ATAG, CyberRAG, Self-Refine…) : problème résolu, méthode, résultats/avantages, limite pertinente | ◐ | Restructurer chaque description en quatre phrases-clés ; réduire les descriptions générales qui ne servent pas le positionnement |
| 3.2 | Justifier MITRE ATLAS ; expliquer pourquoi une taxonomie généraliste ne suffit pas ; exemple concret de deux techniques proches | ◐ | Ajouter l'exemple AML.T0051 (injection) / AML.T0054 (*jailbreak*), qui prépare directement l'analyse de RQ1 |
| 3.3 | CBR : Retrieve / Reuse / Revise / Retain dans CARL ; recherche secondaire et ajout dynamique implémentés mais non évalués | ◐ Présent au chapitre 3 (tableau 3.5) | Ajouter en 2.4 un paragraphe court qui annonce cette correspondance et renvoie au tableau 3.5 |
| 3.4 | Synthèse critique : tableau des cinq limites avec colonnes Limite / Conséquence / Réponse de CARL / Évaluation (expérience du chapitre 4) | ◐ L1–L5 en texte | Ajouter ce tableau en 2.7 |
| 3.5 | Paragraphe final : la contribution n'est pas de combiner RAG, CBR et LLM, mais de mesurer l'écart entre garanties locales et qualité recherchée à chaque étape | ◐ | Réécrire le dernier paragraphe de 2.7 et la conclusion 2.8 autour de ce message |

## Étape 4 — Chapitre 3 (Approche proposée : CARL)

| N° | Modification demandée | État actuel | Action |
|---|---|---|---|
| 4.1 | Paragraphe distinguant : composants réutilisés / adaptations au domaine / mécanismes propres / contributions empiriques ; ne pas revendiquer GLiNER, Mistral, les plongements ou ATLAS comme innovations | ◐ Tableau 3.3 | Ajouter le paragraphe en 3.1, cohérent avec le tableau 3.3 |
| 4.2 | Relier chaque objectif spécifique à une étape, un mécanisme de contrôle, une expérience et un résultat | ◐ Tableau 3.2 | Étendre le tableau 3.2 avec les colonnes « Mécanisme de contrôle », « Expérience », « Résultat » |
| 4.3 | Conserver la distinction propriétés visées / démontrées (3.2.4) | ☑ | Vérifier seulement |
| 4.4 | Formalisation plus accessible : après chaque équation importante, signification pratique (cas, nouvelle attaque, similarité, sélection, adaptation, abstention) | ◐ Phrases « où… » déjà ajoutées | Compléter pour l'adaptation et l'abstention |
| 4.5 | Remplacer « chaîne causale » par « chaîne mécanistique » (représentation entrée → contournement → impact, sans inférence causale statistique) | ☐ | Remplacer dans tout le mémoire, y compris « adéquation causale » → « adéquation mécanistique », figures 3.1, 3.2 et 4.x, annexes |
| 4.6 | Figures 3.1 et 3.2 : cheminement complet (article → GLiNER → Mistral → validation ATLAS → base ; nouvelle attaque → recherche et adaptation → vérification et révision → recommandation ou abstention), points d'abstention et informations de traçabilité | ◐ Abstentions déjà ajoutées | Redessiner la figure 3.2 sur ce cheminement et y ajouter la traçabilité (cas, technique, article, verdict) |
| 4.7 | GLiNER : justifier les sept catégories et le seuil 0,4 ; Mistral : justifier Mistral-7B-Instruct-v0.3 et donner ses paramètres ; traitement des sorties invalides et des informations manquantes ; ne pas présenter la base comme entièrement fiable | ◐ | Ajouter ces justifications en 3.5 ; décrire le traitement des JSON invalides (relance, enregistrement de l'erreur) à partir du code |
| 4.8 | Justifier k = 3, θ = 0,6 et le filtre par technique ; expliquer pourquoi une similarité élevée ne prouve pas la pertinence ; préciser que la technique des requêtes de test est une référence manuelle, pas une prédiction de CARL | ◐ | Ajouter un paragraphe de justification en 3.6.1 |
| 4.9 | Tableau « vérification / ce qu'elle permet d'affirmer / ce qu'elle ne permet pas d'affirmer » (citation, similarité lexicale, similarité mécanistique, acceptation) ; justifier N = 1 ; ce qui se passe si aucune mesure n'est acceptée | ◐ | Ajouter le tableau en 3.7 ; justifier N = 1 par le résultat de l'ablation sur N (déjà rapporté au chapitre 4) |

## Étape 5 — Chapitre 4 (Évaluation expérimentale)

| N° | Modification demandée | État actuel | Action | Données |
|---|---|---|---|---|
| 5.1 | Tableau des 14 articles : année, famille d'attaques, nombre de cas extraits ; non-indépendance des cas | ◐ Tableau 4.1 sans le nombre de cas | Remplacer le tableau 4.1 par le tableau des 14 articles avec le nombre de cas (total 119) | **[dispo]** CSV de relecture ; le fichier « llm.pdf » correspond à Wolf et al. [30] (confirmé par l'étudiante) |
| 5.2 | Transparence de l'annotation : une seule personne ; pré-annotation par LLM vérifiée manuellement ; 30 cas réannotés par la même personne ; cohérence intra-annotateur et non accord inter-annotateurs ; pas une validation indépendante | ◐ | Regrouper ces quatre points dans un paragraphe en 4.1.3 et dans les menaces à la validité | — |
| 5.3 | Tableau récapitulatif des expériences : entrée, sortie évaluée, référence, métriques, objectif | ◐ Tableau 4.5 | Compléter le tableau 4.5 avec les colonnes « Entrée », « Référence » et « Objectif » ; rappeler que la technique des requêtes RQ2 est fournie manuellement | — |
| 5.4 | Extraction : F1 de 0,292 limité et obtenu sur un seul article ; 2–3 exemples d'entités bien extraites ; 2–3 exemples d'erreurs expliquées ; audit des faux positifs présenté comme exploratoire (17/30, sans généralisation) ; pas de conclusion sur la supériorité générale de GLiNER | ◐ | Ajouter les exemples et reformuler 4.3.3 | **[PC]** sorties de GLiNER sur l'article annoté et fichier d'audit des faux positifs |
| 5.5 | RQ1 : interprétation de l'écart 89,9 % / 47,5 % (la validation taxonomique ne vérifie pas la pertinence sémantique) ; principales confusions, en particulier injection / *jailbreak* ; exemples concrets de cas mal classés ; conséquences sur la récupération ; si possible précision, rappel et F1 par classe | ◐ Analyse des erreurs déjà détaillée | Ajouter le paragraphe d'interprétation, 2–3 cas mal classés (déjà en annexe B), et un tableau par classe | **[dispo]** CSV de relecture (calcul exact, sans invention) |
| 5.6 | RQ2 : justifier les quatre bases et ce que chaque comparaison isole ; interpréter les 36 des 43 points ; Hit@k = pertinence taxonomique, pas équivalence des mécanismes ; requêtes hors corpus à similarité élevée | ◐ | Ajouter une phrase par comparaison (A/B, A/C, B/D, C/D) et un paragraphe sur la limite de Hit@k | — |
| 5.7 | RQ3 : origine des seuils calibrés (20 paires, Youden), non universels ; ancrage de 1,00 = rattachement à une source, pas adéquation ni efficacité ; compromis sélectivité / couverture (7/13) ; évaluation humaine exploratoire, pas de préférence fiable, pas d'équivalence ; stabilité (14 sur 9 contre 9 sur 7) | ◐ La plupart des éléments sont présents | Ajouter un paragraphe sur la stabilité des générations et renforcer la prudence des formulations | — |
| 5.8 | Tableau de synthèse final : extraction → classification → récupération → recommandation → vérification, avec le résultat et la conséquence de chaque étape | ◐ Tableau 4.12 (trois RQ) | Étendre le tableau 4.12 aux cinq étapes demandées | — |

## Étape 6 — Chapitre 5 (Discussion et menaces à la validité)

| N° | Modification demandée | État actuel | Action |
|---|---|---|---|
| 6.1 | Discussion organisée en trois enseignements : (1) les contrôles locaux peuvent donner une impression trompeuse de fiabilité ; (2) les erreurs initiales affectent les étapes suivantes ; (3) la traçabilité ne garantit pas la qualité | ◐ | Réorganiser 5.1 autour de ces trois enseignements, sans répéter les chiffres du chapitre 4 |
| 6.2 | Distinguer ce qui est démontré, ce qui est suggéré, ce qui reste une hypothèse ; ne pas généraliser à tous les systèmes RAG ou CBR | ◐ Observé / hypothèse | Passer à trois niveaux : démontré / suggéré / hypothèse |
| 6.3 | Réponse plus directe à la problématique : ce que CARL apporte et ce qu'il ne garantit pas ; conclusion : la traçabilité et les contrôles déterministes permettent d'observer et de diagnostiquer les erreurs, mais ne garantissent pas une recommandation correcte | ◐ | Réécrire 5.2 de façon plus directe |
| 6.4 | Tableau des menaces à la validité : menace → conséquence sur les résultats (corpus de 14 articles, annotation unique, extraction sur un article, techniques fournies manuellement, peu de requêtes, faible accord entre évaluateurs, non-déterminisme du LLM) | ◐ Menaces en texte | Ajouter le tableau en tête de 5.5 |

## Étape 7 — Conclusion générale

| N° | Modification demandée | Action |
|---|---|---|
| 7.1 | Plus synthétique : problème, deux contributions, résultats essentiels, ce que les expériences démontrent, limites | Réécrire en six paragraphes courts |
| 7.2 | Trois perspectives prioritaires : élargir le corpus et valider les annotations ; améliorer la classification et la récupération ; évaluer les défenses dans des scénarios d'attaque réels. Recherche secondaire seulement mentionnée | Remplacer les six perspectives actuelles par ces trois, plus une phrase sur la recherche secondaire |

## Étape 8 — Corrections finales de présentation

- ☐ Retirer les pages du rapport iThenticate du PDF destiné au jury (envoyer le mémoire seul).
- ☐ Les 34 caractères suspects : remplacer les lettres grecques et le ℓ saisis comme caractères spéciaux par des notations mathématiques uniformes (éditeur d'équations Word ou texte simple : theta, tau_s, tau_l), puis vérifier qu'aucun homoglyphe ne reste.
- ☐ Finaliser la page de garde : soutenue le jeudi 10 décembre 2026 ; Présidente : Mme Narjes Bellamine Ben Saoud ; Rapportrice : Mme Fadoua Ouamani ; Encadrante : Dr Amal Tarifa.
- ☐ Actualiser la table des matières et les listes (Ctrl+A puis F9).
- ☐ Vérifier la numérotation des figures et des tableaux après les ajouts, et que chaque figure est commentée dans le texte.
- ☐ Vérifier les références bibliographiques et ajouter les DOI disponibles.
- ☐ Uniformiser les notations k, θ, τ_s, τ_ℓ dans tous les chapitres et les annexes.
- ☐ Vérifier les pourcentages et leurs dénominateurs, et la correspondance entre les résultats du chapitre 4 et les conclusions du chapitre 5.
- ☐ Relire l'abstract anglais.
- ☐ Vérifier les annexes et les renvois depuis le texte.

## Étape 9 — Fiche de défense orale (document séparé)

Trois questions sensibles, avec une réponse courte et honnête pour chacune :
1. Pourquoi 47,5 % d'exactitude ne signifie pas que toute l'approche CARL est invalide.
2. Pourquoi un ancrage de 100 % ne signifie pas une efficacité de 100 %.
3. Pourquoi les résultats sur la propagation des erreurs restent intéressants malgré les limites du corpus et de l'évaluation humaine.

---

## Ordre de travail proposé (contrainte : envoi au jury samedi soir)

| Ordre | Bloc | Étapes du plan |
|---|---|---|
| 1 | Introduction, chapitre 1, chapitre 2 | 1, 2, 3 |
| 2 | Chapitre 3 et figures | 4 |
| 3 | Chapitre 4 (RQ1, RQ2, puis RQ3 et synthèse) | 5 |
| 4 | Discussion et conclusion | 6, 7 |
| 5 | Finalisation, intégration dans le Word, contrôle du PDF | 8 |
| 6 | Version LaTeX (après validation du Word) et fiche de défense orale | 9 |
