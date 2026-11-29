# Chapitre 1 — Problématique

L'introduction a présenté le contexte général de ce travail : l'essor des modèles de langage, les attaques qui les visent et l'abondance des travaux scientifiques consacrés à leur défense. Ce chapitre précise le problème auquel nous nous intéressons, les difficultés qu'il soulève, les questions de recherche qui guident la suite du mémoire, le périmètre du travail et ses enjeux.

## 1.1 Du constat au problème

Lorsqu'une nouvelle attaque contre un système fondé sur un LLM est signalée, il est rare qu'elle soit entièrement inédite. Le plus souvent, une attaque comparable, ou une variante proche, a déjà été décrite dans un article, avec son mode opératoire et, parfois, une contre-mesure. La connaissance nécessaire pour se défendre existe donc ; ce qui manque, c'est un moyen fiable de la retrouver et de la transformer en une recommandation applicable à la situation présente.

Le problème que nous étudions est donc celui du passage de la publication à la protection : à partir d'un ensemble d'articles scientifiques sur les attaques contre les LLM, il s'agit de produire, pour une attaque donnée, une recommandation de défense qui soit fondée sur ces articles. Cette recommandation doit être précise, c'est-à-dire viser le mécanisme réel de l'attaque ; contextualisée, c'est-à-dire adaptée à l'attaque étudiée plutôt que copiée d'un cas différent ; et vérifiable, c'est-à-dire accompagnée de la source sur laquelle elle s'appuie, afin qu'un analyste puisse la contrôler avant de l'appliquer.

Confier directement cette tâche à un modèle de langage n'est pas satisfaisant. Un LLM interrogé sur une attaque produit volontiers une réponse fluide et générale, mais rien ne garantit qu'elle provienne d'une source identifiable : le modèle peut s'appuyer sur ses connaissances internes, les combiner de manière inexacte ou inventer une mesure plausible. Ce phénomène d'hallucination est aujourd'hui bien documenté. Niu et al. (2024) ont par exemple construit RAGTruth, un corpus de réponses produites par des systèmes de génération augmentée par la recherche, dans lequel les passages non justifiés par les documents fournis sont annotés à la main. Dans un contexte de sécurité, une recommandation hallucinée est particulièrement problématique, car elle peut être appliquée avec une confiance qu'elle ne mérite pas.

Un scénario simple illustre ce problème. Un analyste apprend qu'un assistant intégré à un navigateur a envoyé la conversation d'un utilisateur vers un site extérieur, après avoir lu une page web. La littérature décrit ce type d'attaque, l'injection de *prompt* indirecte (Greshake et al., 2023), et plusieurs articles proposent des défenses contre les injections de *prompt* (Yi et al., 2023 ; Chen et al., 2024). Mais l'analyste ne connaît pas forcément ce terme, les articles décrivent l'attaque avec leur propre vocabulaire, et les défenses proposées ne visent pas toutes le même point de l'attaque. La connaissance est disponible, mais elle n'est ni facile à retrouver, ni directement applicable.

## 1.2 Les difficultés à surmonter

Exploiter la littérature pour recommander des défenses soulève quatre difficultés, qui interviennent à des étapes différentes du traitement, ainsi qu'une difficulté transversale qui les relie.

![De la publication à la protection](../figures/fig1_1_publication_protection.png)

*Figure 1.1 — De la publication à la protection : les difficultés à surmonter*

La figure 1.1 résume ces difficultés : elles se situent entre la littérature scientifique, où la connaissance est disponible, et l'analyste, qui a besoin d'une défense applicable. La propagation des erreurs les traverse toutes.

### 1.2.1 Extraire des connaissances fiables à partir d'articles hétérogènes

Les articles scientifiques ne sont pas rédigés pour être exploités automatiquement. Une même section peut mêler la description d'une attaque, les résultats d'une expérience et la présentation d'une défense, avec des terminologies qui varient d'un auteur à l'autre. Il faut donc identifier, dans un texte long et peu structuré, les passages qui décrivent réellement une attaque, puis en extraire le mécanisme et la défense proposée. Par exemple, un article consacré à une seule attaque la reformule dans son introduction, son état de l'art, sa discussion et sa conclusion : sans précaution, une même attaque est comptée plusieurs fois. Une difficulté supplémentaire tient au fait que tous les articles ne proposent pas de défense : dans ce cas, le système doit enregistrer cette absence, plutôt que de la combler par une mesure inventée.

### 1.2.2 Ancrer chaque attaque dans une taxonomie adaptée

Pour comparer des attaques issues d'articles différents, il est nécessaire de les rattacher à un référentiel commun. Le référentiel le plus utilisé en renseignement sur les menaces, MITRE ATT&CK, a été conçu pour les menaces informatiques classiques et ne couvre pas nativement des techniques comme l'injection de *prompt* ou le *jailbreak*. Le référentiel MITRE ATLAS, dédié aux systèmes d'intelligence artificielle, répond à ce besoin, mais il introduit une autre difficulté : certaines de ses techniques sont proches les unes des autres, et un modèle peut proposer un identifiant qui existe bien dans la taxonomie sans pour autant correspondre à l'attaque décrite. Ainsi, un *jailbreak*, qui vise les protections du modèle lui-même, et une injection de *prompt*, qui détourne les instructions d'une application, consistent tous deux à faire suivre au modèle des instructions malveillantes : leurs descriptions se ressemblent, alors que les défenses adaptées diffèrent.

### 1.2.3 Décrire l'attaque avec une granularité suffisante

Une défense n'est utile que si elle agit sur une partie précise de l'attaque. Savoir qu'un passage décrit « une injection de *prompt* » ne suffit pas pour choisir une contre-mesure : il faut savoir par quel canal l'instruction malveillante entre dans le système, quel mécanisme lui permet de contourner les protections et quel effet elle produit. Par exemple, une injection cachée dans un courriel et une injection saisie directement par l'utilisateur relèvent de la même famille, mais la première appelle un contrôle des contenus externes, alors que la seconde appelle un contrôle de l'entrée de l'utilisateur. Sans cette granularité, la recommandation reste générique et risque de ne pas correspondre à l'attaque étudiée.

### 1.2.4 Maîtriser les hallucinations et vérifier les recommandations

Dans ce mémoire, nous distinguons deux formes d'hallucination. L'**hallucination factuelle** désigne une affirmation fausse au regard des connaissances établies. La **non-fidélité à la source** désigne une affirmation qui n'est pas justifiée par les documents fournis au modèle, même si elle peut sembler plausible. C'est la seconde qui nous concerne directement : nous considérons qu'une recommandation est hallucinée lorsque son contenu n'est justifié par aucun des cas sur lesquels elle est censée s'appuyer.

Même lorsque des cas pertinents sont retrouvés, le modèle chargé de rédiger la recommandation peut s'en écarter, ajouter des éléments non justifiés ou reprendre une défense qui ne s'applique pas à l'attaque. Il faut donc vérifier chaque recommandation avant de la proposer. Une solution courante consiste à demander au modèle de relire et de corriger sa propre réponse, mais plusieurs travaux montrent que cette auto-correction est peu fiable : un modèle a tendance à juger favorablement ce qu'il a lui-même produit (Xu et al., 2024 ; Kamoi et al., 2024). Se pose alors la question de savoir comment vérifier une recommandation sans dépendre du modèle qui l'a générée, et surtout de savoir ce que cette vérification garantit réellement.

### 1.2.5 Difficulté transversale : la propagation des erreurs

Ces quatre difficultés ne sont pas indépendantes. Une erreur commise lors de l'extraction ou du rattachement à la taxonomie peut fausser la recherche des cas similaires, et une recherche faussée peut conduire à une recommandation correctement citée mais inadaptée. Par exemple, si une attaque de type *jailbreak* est classée par erreur comme une injection de *prompt*, le système retrouvera des cas d'injection, et la défense proposée, bien qu'appuyée sur une source réelle, ne répondra pas à l'attaque. Le problème ne se réduit donc pas à la qualité de chaque étape prise isolément : il porte aussi sur la manière dont les erreurs se transmettent d'une étape à l'autre. Mesurer cette propagation est l'un des objectifs de ce travail.

## 1.3 Questions de recherche

Ces constats conduisent à formuler la question centrale de ce mémoire :

**Comment exploiter les connaissances issues de la littérature scientifique en cybersécurité pour générer, face à une attaque visant un LLM, des recommandations de défense précises, contextualisées et vérifiables, tout en maîtrisant les hallucinations, le manque de granularité et les déviations des modèles de langage ?**

Cette question comporte deux versants. Le premier est un objectif : obtenir des recommandations précises, contextualisées et vérifiables. Le second désigne les obstacles à maîtriser : les hallucinations, le manque de granularité, et les déviations, par lesquelles le modèle s'écarte des sources qu'il est censé utiliser ou valide ses propres erreurs.

Pour y répondre, il ne suffit pas qu'un identifiant soit accepté par la taxonomie, qu'un cas soit jugé proche de l'attaque ou qu'une recommandation cite une source : il faut mesurer si l'identifiant est correct, si le cas est pertinent et si la recommandation constitue une défense adaptée. La question centrale se décompose donc en trois questions de recherche (*Research Questions*, RQ), chacune correspondant à une étape de l'approche présentée au chapitre 4 et évaluée au chapitre 5 :

- **RQ1 — Classification.** Un identifiant MITRE ATLAS validé par le système désigne-t-il réellement la bonne technique d'attaque, malgré la proximité de certaines techniques ?
- **RQ2 — Récupération.** Le cas le plus proche retrouvé dans la base est-il vraiment pertinent pour une nouvelle attaque, dans quelle mesure les erreurs de classification affectent-elles cette récupération, et le système sait-il signaler qu'une attaque n'est pas couverte ?
- **RQ3 — Recommandation.** Une recommandation qui cite un cas, et passe donc la vérification, est-elle vraiment une défense adaptée à l'attaque ?

## 1.4 Périmètre et niveau d'ambition

Trois choix délimitent le périmètre de ce travail.

**Attaques considérées.** Nous nous concentrons sur les attaques qui visent directement les LLM et les applications qui les intègrent, telles qu'elles sont décrites dans la littérature récente et dans MITRE ATLAS : principalement l'injection de *prompt*, directe ou indirecte, le *jailbreak* et l'empoisonnement des données d'entraînement. Les attaques plus éloignées de ces familles, comme l'inférence d'appartenance ou l'extraction de modèle, ne sont pas couvertes par notre base ; elles servent uniquement à tester la capacité du système à signaler une attaque inconnue.

**Source des connaissances.** Les connaissances sont extraites exclusivement d'articles scientifiques : un corpus de quatorze articles, dont trois articles de départ et onze articles publiés sur arXiv, présentés au chapitre 5. Les rapports de renseignement sur les menaces (CTI) ne sont pas utilisés, car les attaques contre les LLM sont aujourd'hui surtout décrites dans des articles de recherche, qui présentent à la fois le mécanisme de l'attaque et, souvent, une défense évaluée.

**Niveau d'ambition.** L'objectif est un prototype de recherche, et non un système prêt à être déployé. Il s'agit de montrer qu'une chaîne de traitement complète, de l'article à la recommandation vérifiée, peut être construite avec des modèles exécutés localement, puis de mesurer ce que chacune de ses étapes garantit réellement. Le prototype est évalué sur un corpus restreint ; tester l'efficacité réelle des défenses recommandées face à l'attaque, par exemple en générant des variantes de cette attaque, sort du périmètre de ce travail.

## 1.5 Enjeux

Ce travail s'adresse à trois publics. L'analyste en cybersécurité, qui dispose de peu de temps pour identifier une défense applicable à une attaque signalée, a besoin de recommandations dont il peut vérifier la source. Le chercheur peut confronter une nouvelle attaque à la littérature existante sans en faire une lecture exhaustive. Enfin, les équipes qui développent des applications fondées sur des LLM ont besoin de mesures de protection dont l'origine est identifiable avant de les mettre en œuvre.

## 1.6 Conclusion

Ce chapitre a précisé le problème étudié : transformer une littérature scientifique abondante et dispersée en recommandations de défense fiables contre les attaques visant les LLM. Il a mis en évidence quatre difficultés, liées à l'extraction des connaissances, à leur ancrage dans une taxonomie, à la granularité de la description des attaques et à la maîtrise des hallucinations, ainsi que le risque de voir les erreurs se propager d'une étape à l'autre. Il a ensuite décomposé la question centrale en trois questions de recherche, et délimité le périmètre du travail. Le chapitre suivant présente les travaux existants qui exploitent des textes de cybersécurité à l'aide de modèles de langage, afin d'identifier dans quelle mesure ils répondent à ces difficultés.
