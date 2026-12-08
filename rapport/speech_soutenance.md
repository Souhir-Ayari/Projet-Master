---
title: "Speech de soutenance — CARL"
subtitle: "Souhir Ayari · Mastère de Recherche · ENSI · LARIA · 10 décembre 2026"
---

*Conseils : parler lentement, regarder le jury, marquer une courte pause à chaque mot de transition (en gras). Durée visée : environ 20 minutes.*

# Diapo 1 — Page de titre

Madame la Présidente, Madame la Rapportrice, Madame l'Encadrante, bonjour.

Je m'appelle Souhir Ayari et j'ai l'honneur de vous présenter mon travail de mastère de recherche, réalisé au sein de l'unité LARIA de l'ENSI. Il s'intitule : **CARL**, une approche de recommandation de défenses contre les attaques visant les grands modèles de langage, par raisonnement à partir de cas, avec une analyse de la propagation des erreurs.

# Diapo 2 — Sommaire

Ma présentation suit **sept parties**.

**D'abord**, j'introduirai le sujet, **puis** je présenterai le contexte et la problématique. **Ensuite**, je ferai le point sur l'état de l'art, **avant de** décrire l'approche CARL. **Après cela**, je présenterai l'évaluation expérimentale, **puis** la discussion et les limites. **Enfin**, je conclurai avec les perspectives.

# Diapo 3 — Introduction

**Pour commencer**, partons d'un constat simple : les LLM sont aujourd'hui partout, et avec eux sont apparues de nouvelles attaques, comme l'injection de *prompt*, le *jailbreak* ou l'empoisonnement des données.

**Heureusement**, des défenses existent. **Cependant**, elles sont dispersées dans une littérature scientifique très abondante. **De plus**, si l'on demande simplement à un LLM de recommander une défense, il peut halluciner, et même approuver sa propre réponse.

**Le cœur du problème** est donc le suivant : chaque étape d'un système peut sembler correcte localement, sans que le résultat final soit de bonne qualité.

**C'est pourquoi** nous proposons CARL, avec deux contributions : **C1**, des recommandations traçables ; **et C2**, la mesure de la propagation des erreurs d'une étape à l'autre.

# Diapo 4 — Contexte

**Regardons maintenant le contexte plus en détail.**

**Premièrement**, les LLM sont intégrés dans de nombreuses applications : assistants, messageries, moteurs de recherche ou agents.

**Deuxièmement**, cela crée de nouvelles menaces. Le point commun est que le modèle prend le texte qu'il reçoit pour des instructions. MITRE ATLAS décrit notamment l'injection de *prompt*, le *jailbreak* et l'empoisonnement des données d'entraînement.

**Troisièmement**, le besoin : les défenses existent, mais chaque article a son propre vocabulaire et son propre niveau de détail. Dans notre corpus, 14 articles nous ont donné 119 cas d'attaques. Une bonne recommandation doit donc être **précise**, **contextualisée** et **traçable**.

**D'où la question** : comment transformer ces connaissances dispersées en recommandations fiables ?

# Diapo 5 — Question de recherche

**Cette question nous amène à notre problématique.**

Comment exploiter automatiquement la littérature scientifique pour recommander des défenses contextualisées et traçables contre les attaques visant les LLM, **tout en** évaluant ce que garantissent réellement les mécanismes de contrôle, **et** l'impact de la propagation des erreurs ?

**Autrement dit**, notre question a trois volets : produire des défenses traçables, mesurer les garanties des contrôles, **et** suivre la propagation des erreurs.

# Diapo 6 — Les difficultés à surmonter

**Pour y répondre**, il faut surmonter quatre difficultés.

**La première**, D1, est d'extraire des informations fiables à partir d'articles hétérogènes, et de noter « null » lorsqu'aucune défense n'est proposée.

**La deuxième**, D2, est de classer l'attaque dans MITRE ATLAS. **Par exemple**, un *jailbreak* et une injection de *prompt* se ressemblent, **mais** n'appellent pas la même défense.

**La troisième**, D3, est de retrouver des cas pertinents : un cas proche n'est pas forcément pertinent.

**Enfin**, D4 : recommander une défense adaptée, rattachée à sa source, et vérifiée sans dépendre du modèle qui l'a produite.

**À cela s'ajoute** une difficulté transversale : la propagation des erreurs. **Par exemple**, un *jailbreak* classé comme injection conduit à retrouver des cas d'injection, **puis** à une défense bien citée, **mais** inadaptée.

**Chacune de ces difficultés motive donc une étape de CARL.**

# Diapo 7 — État de l'art (1/2)

**Voyons à présent ce que propose l'état de l'art**, d'abord pour l'extraction des connaissances.

**CTINexus** utilise un LLM pour construire un graphe de connaissances à partir de rapports de menaces, avec très peu d'annotations. **Toutefois**, il ne propose aucune défense.

**LADDER**, **quant à lui**, extrait les schémas d'attaque avec des modèles BERT et les rattache à MITRE ATT&CK. **Mais** ATT&CK ne couvre pas les attaques sur les LLM.

**Enfin**, **FALCON** génère des règles de détection avec un agent LLM, qui les valide en partie lui-même. **Le problème**, c'est que le modèle contrôle ce qu'il produit.

**En résumé**, aucune de ces approches ne mesure la propagation des erreurs.

# Diapo 8 — État de l'art (2/2)

**Passons maintenant** à la classification et à l'ancrage taxonomique.

**TechniqueRAG** retrouve des techniques candidates, **puis** les reclasse avec un LLM. Il atteint 91,1 % de F1 sur un jeu de données, **mais seulement** 50,2 % sur le jeu expert.

**ATAG** est l'approche la plus proche de la nôtre : elle utilise MITRE ATLAS. **En revanche**, sa base de 44 enregistrements est construite à la main, et elle ne recommande pas de défense.

**Enfin**, **Self-Refine** fait générer, critiquer **puis** réviser la réponse par le même modèle. **Sa limite** est claire : le modèle juge sa propre réponse.

**Là encore**, aucune approche ne mesure la propagation des erreurs.

# Diapo 9 — Synthèse de l'état de l'art

**Pour résumer**, ce tableau croise les six approches avec nos quatre difficultés.

**On constate que** chaque approche couvre une partie du problème, **mais** aucune ne couvre les quatre difficultés à la fois. **Et surtout**, aucune ne mesure la propagation des erreurs.

# Diapo 10 — Limites et réponses de CARL

**À partir de ce constat**, nous avons identifié cinq limites, et pour chacune, une réponse de CARL.

**Par exemple** : les connaissances viennent de rapports CTI, **alors que** CARL construit sa base à partir d'articles scientifiques. La taxonomie ATT&CK est inadaptée, **donc** CARL s'ancre dans MITRE ATLAS. La vérification est souvent confiée au modèle, **c'est pourquoi** CARL utilise une règle extérieure au LLM.

**Enfin**, chaque réponse est associée à une expérience : RQ1, RQ2 ou RQ3.

# Diapo 11 — Positionnement scientifique

**Venons-en maintenant à notre approche.**

CARL traite la recommandation de défense comme un problème de **raisonnement à partir de cas**. Elle repose sur quatre principes.

**D'abord**, le cas est l'unité traçable : chaque recommandation cite l'attaque, la technique, la défense et l'article.

**Ensuite**, l'abstention plutôt que l'invention : si l'information manque, CARL préfère ne pas répondre.

**Troisièmement**, on sépare génération et contrôle : le modèle propose, **mais** c'est une règle fixe qui décide.

**Enfin**, on évalue chaque contrôle, en comparant ce qu'il vérifie à ce qu'il doit garantir.

# Diapo 12 — Objectifs

**Concrètement**, ces principes se traduisent en un objectif général et cinq objectifs spécifiques.

**L'objectif général** est de transformer la littérature en recommandations contextualisées et traçables, acceptées ou rejetées par un contrôle extérieur au modèle.

**Les deux premiers objectifs** se font hors ligne : extraire l'attaque et sa défense, **puis** ancrer chaque cas dans MITRE ATLAS.

**Les trois suivants** se font en ligne : décrire l'attaque en trois maillons, recommander à partir de cas similaires, **et enfin** contrôler hors du LLM.

# Diapo 13 — Pipeline

**Comment ces objectifs s'enchaînent-ils ?**

Ce schéma montre le *pipeline* de CARL. **Pour chaque limite** de l'état de l'art, on voit l'étape du système qui y répond, **de** l'extraction **jusqu'à** la vérification.

# Diapo 14 — Architecture globale

**Plus précisément**, l'architecture comporte deux phases.

**La phase hors ligne** construit la base de cas une seule fois pour un corpus. **La phase en ligne**, **elle**, répond à chaque nouvelle attaque soumise par un analyste.

**Les deux phases partagent** les mêmes services : MITRE ATLAS, la base de cas, le modèle de plongements et Mistral-7B, le tout exécuté en local.

**On retrouve ainsi** le cycle classique du raisonnement à partir de cas : chercher, réutiliser, **puis** réviser.

# Diapo 15 — Phase hors ligne

**Commençons par la première phase.**

**D'abord**, les articles sont nettoyés et découpés en passages. **Ensuite**, GLiNER extrait les entités. **Puis** Mistral-7B résume l'attaque et sa défense, ou écrit « null » s'il n'y en a pas.

**Après cela**, l'identifiant ATLAS est validé : il doit exister **et** concerner les LLM ; **sinon**, CARL s'abstient, mais garde le cas.

**Au final**, 14 articles donnent une base de 119 cas.

# Diapo 16 — Phase en ligne

**Passons maintenant à la phase en ligne.**

**Tout d'abord**, l'analyste décrit une nouvelle attaque. Mistral-7B la décompose en trois maillons : entrée, contournement, impact.

**Ensuite**, CARL recherche les trois cas les plus proches, avec un filtre par technique et un seuil de 0,6.

**Puis** le modèle propose une mesure qui cite un cas et nomme le maillon qu'elle casse.

**Enfin**, une règle hors du LLM vérifie six conditions. **En cas de rejet**, les raisons sont renvoyées au modèle pour une révision.

**Le résultat** est soit une mesure traçable, soit une abstention.

# Diapo 17 — Pourquoi MITRE ATLAS ?

**Une question se pose naturellement** : pourquoi ATLAS plutôt qu'ATT&CK ?

**Tout simplement parce qu'**ATT&CK décrit les menaces informatiques classiques et ne couvre pas nativement l'injection de *prompt* ni le *jailbreak*. **À l'inverse**, ATLAS décrit les menaces propres aux systèmes d'IA.

**Et ce niveau de détail est important**, car il change la défense : contre une injection, on sépare instructions et données ; **alors que** contre un *jailbreak*, on renforce l'alignement et on filtre les requêtes.

# Diapo 18 — Récapitulatif

**Pour résumer l'approche**, ce tableau rassemble les composants, les outils et les paramètres principaux de CARL.

**Notons que** le même modèle, Mistral-7B, sert à l'extraction et à la proposition, **tandis que** la vérification est faite par une règle déterministe.

**CARL est donc construit. Mais que valent réellement ses garanties ?**

# Diapo 19 — Données

**C'est ce que nous avons évalué.** **Tout d'abord**, les données.

Le corpus compte 14 articles, publiés entre 2022 et 2024, sur l'injection, le *jailbreak*, l'empoisonnement et les limites de l'alignement.

**À partir de ce corpus**, nous avons obtenu une base de 119 cas : 107 identifiants validés et 12 abstentions.

**Pour évaluer**, nous avons utilisé cinq jeux de test : un article annoté, la revue des 119 cas, 18 requêtes, 20 paires de calibration et 76 recommandations notées par deux doctorants.

# Diapo 20 — Protocole

**Avec ces données**, comment évaluer chaque étape ?

**Le principe** est simple : à chaque étape, comparer ce que le mécanisme vérifie à ce qu'il est censé garantir, **et ce**, sur les mêmes cas.

**Ainsi**, l'extraction est une étape préliminaire, **puis** RQ1 évalue la classification, RQ2 la récupération, **et** RQ3 les recommandations. **Enfin**, une évaluation humaine apporte un jugement extérieur, de manière exploratoire.

# Diapo 21 — Extraction (préliminaire)

**Commençons par l'étape préliminaire** : le choix de l'extracteur.

GLiNER obtient le meilleur F1, 0,292, **et surtout** un taux d'hallucination nul. **En revanche**, Mistral-7B a un meilleur rappel, **mais** une précision très faible.

**Notre choix** repose donc sur l'absence d'hallucination : une entité inventée serait transmise à toutes les étapes suivantes.

**Précisons toutefois** que l'annotation était incomplète : la précision est sans doute sous-estimée.

# Diapo 22 — RQ1 : classification

**Passons maintenant à la première question de recherche** : un identifiant ATLAS valide est-il un identifiant correct ?

**La réponse est non.** 89,9 % des identifiants sont valides, **mais seulement** 47,5 % sont corrects.

**Où se trompe CARL ?** Sur 52 erreurs, 22 viennent d'un *jailbreak* classé comme injection, 12 de confusions entre types d'injection, et 13 de techniques rares.

**Retenons donc** que la validation garantit la forme de l'identifiant, **mais pas** son exactitude.

**Si la technique est mal classée, CARL retrouve-t-il quand même les bons cas ?**

# Diapo 23 — RQ2 : récupération

**C'est l'objet de la deuxième question.**

Sur la base automatique, le premier cas retrouvé est pertinent dans 57,1 % des cas. **Or**, si l'on corrige uniquement les identifiants, on monte à 92,9 %. **Autrement dit**, 36 des 43 points perdus sont dus à la classification.

**Par ailleurs**, le seuil ne signale pas de manière fiable les attaques hors corpus : 3 requêtes sur 4 le dépassent.

**La réponse à RQ2 est donc non.** **Mais alors**, quand un cas proche est retrouvé, la défense qu'on en tire est-elle adaptée ?

# Diapo 24 — RQ3 : recommandations

**C'est justement la troisième question.**

**L'objectif** est de vérifier si une recommandation acceptée par le vérificateur est vraiment adaptée à l'attaque.

**Du côté positif**, l'ancrage est de 1,00 : chaque recommandation cite un cas. L'adaptation atteint 0,89, et aucune recommandation n'est donnée pour une attaque hors corpus.

**En revanche**, seules 7 requêtes couvertes sur 13 sont réellement servies.

**En résumé** : traçable ne veut pas dire pertinent. La vérification garantit la source, **mais pas** l'efficacité de la défense.

# Diapo 25 — Synthèse des résultats

**Au final**, que garantit chaque étape de CARL ?

Ce tableau reprend les cinq étapes. **Pour chacune**, on lit ce qui est garanti, ce qui ne l'est pas, le résultat obtenu **et** son effet sur l'étape suivante.

**Le message est clair** : chaque contrôle vérifie moins que ce qu'il doit garantir, **et** l'écart d'une étape devient l'entrée de la suivante.

# Diapo 26 — Discussion (1/2)

**Que retenir de ces résultats ?** Nous en tirons trois enseignements.

**Premièrement**, les contrôles locaux rassurent à tort : ils sont presque toujours satisfaits, **mais** ils vérifient une propriété plus facile.

**Deuxièmement**, les erreurs se propagent : une erreur faite en construisant la base se retrouve dans la recherche, **puis** dans les recommandations.

**Troisièmement**, traçable ne veut pas dire adapté, comme le montre l'exemple du *jailbreak* encodé en Base64.

**Pour répondre à la problématique** : CARL rend les recommandations traçables et les erreurs mesurables, **mais** ne garantit pas une recommandation correcte.

# Diapo 27 — Discussion (2/2)

**Que nous apporte CARL par rapport à l'état de l'art ?**

**Par rapport à ATAG**, CARL automatise la construction de la base, **et** mesure ce que cela coûte : 43 points de Hit@1. **Par rapport à FALCON et Self-Refine**, nos résultats confirment le risque d'auto-validation. **Quant à TechniqueRAG**, restreindre les candidats évite les identifiants inventés, **mais pas** les confusions entre techniques voisines. **Enfin**, aucune approche étudiée ne mesure la propagation : c'est notre deuxième contribution.

**Bien sûr**, ce travail a des limites : un petit corpus, une seule annotatrice, des techniques de requêtes fournies à la main, peu de requêtes, un seul modèle, **et** une efficacité réelle des défenses non évaluée.

**Enfin**, nous assumons un compromis : mieux vaut s'abstenir que proposer une défense inadaptée.

# Diapo 28 — Conclusion et perspectives

**Pour conclure**, ce travail apporte deux contributions.

**La première**, C1, est une approche traçable : la base est construite automatiquement, ancrée dans MITRE ATLAS, et chaque recommandation cite sa source.

**La seconde**, C2, est une analyse empirique de l'écart entre ce que vérifie chaque contrôle et ce qu'il doit garantir, **ainsi que** de la propagation des erreurs.

**Le message principal** est le suivant : à chaque étape, le contrôle vérifie moins que ce qui est recherché, **et** l'écart se propage.

**Comme perspectives**, nous proposons **d'abord** d'élargir le corpus et de faire valider les annotations par une autre personne, **ensuite** d'améliorer la classification, **et enfin** de tester les défenses recommandées sur des attaques réelles.

# Diapo 29 — Références

**Voici** les principales références citées dans cette présentation.

*(Ne pas lire la liste : passer directement à la diapo suivante.)*

# Diapo 30 — Merci pour votre attention

**Je vous remercie** pour votre attention. **Je suis maintenant à votre disposition** pour répondre à vos questions.

---

# Mots de transition utiles

| Pour… | Mots à utiliser |
|---|---|
| Commencer | Pour commencer · Tout d'abord · Partons de… |
| Enchaîner les idées | Ensuite · Puis · Après cela · Par ailleurs · De plus |
| Énumérer | Premièrement · Deuxièmement · Troisièmement · Enfin |
| Opposer | Cependant · Mais · En revanche · Toutefois · Or · À l'inverse |
| Expliquer une cause | Parce que · En effet · Car |
| Donner une conséquence | Donc · C'est pourquoi · Ainsi · D'où |
| Donner un exemple | Par exemple · Notamment · Comme le montre… |
| Reformuler | Autrement dit · En d'autres termes |
| Résumer | En résumé · Pour résumer · Au final · Retenons que |
| Passer à la diapo suivante | Voyons à présent… · Passons maintenant à… · Venons-en à… · C'est justement l'objet de… |
| Conclure | Pour conclure · En conclusion · Enfin |
