# Chapitre 1 — Contexte et problématique

## Introduction

L'introduction a présenté le contexte général de ce travail : l'essor des modèles de langage, les attaques qui les visent et l'abondance des travaux scientifiques consacrés à leur défense. Ce chapitre présente d'abord les notions nécessaires pour comprendre ce travail, puis précise le problème auquel nous nous intéressons, les difficultés qu'il soulève, la problématique et les questions de recherche qui guident la suite du mémoire, le périmètre du travail et ses enjeux.

## 1.1 Notions de base

### 1.1.1 Les attaques contre les LLM

Les attaques étudiées dans ce mémoire visent les grands modèles de langage et les applications qui les intègrent. Elles se répartissent en quelques grandes familles.

- **L'injection de *prompt*** consiste à introduire des instructions malveillantes dans le texte traité par le modèle, afin de détourner son comportement. Elle est dite *directe* lorsque l'attaquant saisit lui-même ces instructions, par exemple pour faire ignorer au modèle ses consignes initiales [22], et *indirecte* lorsque les instructions sont cachées dans un contenu externe lu par l'application, comme une page web ou un courriel [10]. Liu et al. [15] en proposent une formalisation et un banc d'essai.
- **Le *jailbreak*** vise à contourner les protections du modèle lui-même, pour lui faire produire un contenu qu'il devrait refuser. Il peut reposer sur des formulations conçues à la main [28] ou sur des suffixes optimisés automatiquement [35].
- **L'empoisonnement des données** consiste à manipuler les données utilisées pour entraîner ou adapter le modèle, afin d'influencer son comportement futur [4, 27].
- **La fuite d'informations**, enfin, regroupe les attaques qui cherchent à extraire des informations protégées, comme le *prompt* système de l'application [22].

### 1.1.2 Les défenses

Dans ce mémoire, une **défense** désigne une mesure qui empêche une attaque, la détecte ou en limite les effets. Les articles du domaine en proposent de plusieurs natures : filtrer ou transformer les entrées suspectes, par exemple en les reformulant ou en mesurant leur caractère inhabituel [11] ; séparer explicitement les instructions de l'application et les données externes [6] ; rappeler au modèle de ne pas suivre les instructions contenues dans les données [32] ; ou perturber aléatoirement l'entrée pour neutraliser les suffixes adverses [23]. Une défense vise donc toujours un point précis du déroulement de l'attaque, ce qui justifie de décrire l'attaque avec un niveau de détail suffisant.

Le tableau 1.1 résume, pour chaque famille d'attaques étudiée, son objectif et un exemple de défense proposé dans la littérature.

*Tableau 1.1 — Familles d'attaques, objectifs et exemples de défenses*

| Type d'attaque | Objectif de l'attaquant | Exemple de défense |
|---|---|---|
| Injection de *prompt* directe | Modifier les instructions suivies par le modèle | Séparation explicite des instructions et des données [6] |
| Injection de *prompt* indirecte | Exploiter un contenu externe lu par l'application (page web, courriel, document) | Isolation et validation des contenus externes [32] |
| *Jailbreak* | Contourner les mécanismes de sécurité du modèle | Renforcement de l'alignement et filtrage des entrées [11, 23] |
| Empoisonnement des données | Manipuler les données d'entraînement ou d'adaptation | Détection et validation des données d'entraînement [27] |

Ce tableau montre que des attaques proches peuvent exiger des défenses différentes. Une injection directe et une injection indirecte reposent sur le même mécanisme, faire suivre au modèle des instructions malveillantes, mais elles n'entrent pas dans le système par le même canal : la première est saisie par l'utilisateur, la seconde est cachée dans un contenu que l'application lit à sa place. Contrôler l'entrée de l'utilisateur ne protège donc pas contre la seconde. De même, un *jailbreak* et une injection de *prompt* se ressemblent dans leur forme, mais le premier vise les protections du modèle lui-même, alors que la seconde détourne les instructions d'une application. Pour choisir une défense, il ne suffit pas de connaître la famille de l'attaque : il faut savoir par où elle entre, comment elle contourne les protections et quel effet elle produit.

### 1.1.3 Le renseignement sur les menaces et les taxonomies d'attaques

Le **renseignement sur les menaces** (*Cyber Threat Intelligence*, CTI) désigne l'ensemble des informations qui décrivent les menaces observées : acteurs, outils, techniques employées et indicateurs de compromission. Il est le plus souvent diffusé sous forme de rapports, rédigés à partir d'incidents réels. Les attaques contre les LLM, plus récentes, sont surtout décrites dans des **articles scientifiques**, qui présentent le mécanisme de l'attaque et, souvent, une défense évaluée.

Pour comparer des attaques décrites par des sources différentes, les analystes utilisent des **taxonomies**, c'est-à-dire des classifications hiérarchiques et partagées, dans lesquelles chaque catégorie possède un nom et un identifiant. MITRE ATT&CK [19] est la taxonomie de référence pour les menaces informatiques classiques : elle organise les techniques d'attaque selon les objectifs de l'attaquant, appelés tactiques. MITRE ATLAS [18] applique le même principe aux systèmes d'intelligence artificielle. Ses techniques portent un identifiant de la forme AML.Txxxx, et certaines se divisent en sous-techniques : l'injection de *prompt* (AML.T0051) comprend ainsi une sous-technique indirecte (AML.T0051.001). ATT&CK ne couvrant pas nativement l'injection de *prompt* ni le *jailbreak*, c'est ATLAS qui sert de référentiel dans ce travail.

## 1.2 Du constat au problème

Lorsqu'une nouvelle attaque contre un système fondé sur un LLM est signalée, il est rare qu'elle soit entièrement inédite. Le plus souvent, une attaque comparable, ou une variante proche, a déjà été décrite dans un article, avec son mode opératoire et, parfois, une contre-mesure. La connaissance nécessaire pour se défendre existe donc ; ce qui manque, c'est un moyen fiable de la retrouver et de la transformer en une recommandation applicable à la situation présente.

Le problème que nous étudions est donc celui du passage de la publication à la protection : à partir d'un ensemble d'articles scientifiques sur les attaques contre les LLM, il s'agit de produire, pour une attaque donnée, une recommandation de défense qui soit fondée sur ces articles. Cette recommandation doit être précise, c'est-à-dire viser le mécanisme réel de l'attaque ; contextualisée, c'est-à-dire adaptée à l'attaque étudiée plutôt que copiée d'un cas différent ; et traçable, c'est-à-dire accompagnée de la source sur laquelle elle s'appuie, afin qu'un analyste puisse la contrôler avant de l'appliquer.

Confier directement cette tâche à un modèle de langage n'est pas satisfaisant. Un LLM interrogé sur une attaque produit volontiers une réponse fluide et générale, mais rien ne garantit qu'elle provienne d'une source identifiable : le modèle peut s'appuyer sur ses connaissances internes, les combiner de manière inexacte ou inventer une mesure plausible. Ce phénomène d'hallucination est aujourd'hui bien documenté. Niu et al. [20] ont par exemple construit RAGTruth, un corpus de réponses produites par des systèmes de génération augmentée par la recherche, dans lequel les passages non justifiés par les documents fournis sont annotés à la main. Dans un contexte de sécurité, une recommandation hallucinée est particulièrement problématique, car elle peut être appliquée avec une confiance qu'elle ne mérite pas.

Un scénario simple illustre ce problème. Un analyste apprend qu'un assistant intégré à un navigateur a envoyé la conversation d'un utilisateur vers un site extérieur, après avoir lu une page web. La littérature décrit ce type d'attaque, l'injection de *prompt* indirecte [10], et plusieurs articles proposent des défenses contre les injections de *prompt* [32, 6]. Mais l'analyste ne connaît pas forcément ce terme, les articles décrivent l'attaque avec leur propre vocabulaire, et les défenses proposées ne visent pas toutes le même point de l'attaque. La connaissance est disponible, mais elle n'est ni facile à retrouver, ni directement applicable.

## 1.3 Les difficultés à surmonter

Exploiter la littérature pour recommander des défenses soulève quatre difficultés, qui interviennent à des étapes différentes du traitement, ainsi qu'une difficulté transversale qui les relie. Chacune motive une étape de l'approche proposée.

![De la publication à la protection](../figures/fig1_1_publication_protection.png)

*Figure 1.1 — De la publication à la protection : les difficultés à surmonter*

La figure 1.1 résume ces difficultés : elles se situent entre la littérature scientifique, où la connaissance est disponible, et l'analyste, qui a besoin d'une défense applicable. La propagation des erreurs les traverse toutes.

### 1.3.1 Extraire automatiquement des informations fiables à partir d'articles scientifiques

Les articles scientifiques ne sont pas rédigés pour être exploités automatiquement. Une même section peut mêler la description d'une attaque, les résultats d'une expérience et la présentation d'une défense, avec des terminologies qui varient d'un auteur à l'autre. Il faut donc identifier, dans un texte long et peu structuré, les passages qui décrivent réellement une attaque, puis en extraire le mécanisme et la défense proposée. Par exemple, un article consacré à une seule attaque la reformule dans son introduction, son état de l'art, sa discussion et sa conclusion : sans précaution, une même attaque est comptée plusieurs fois. Une difficulté supplémentaire tient au fait que tous les articles ne proposent pas de défense : dans ce cas, le système doit enregistrer cette absence, plutôt que de la combler par une mesure inventée.

### 1.3.2 Classer correctement les attaques dans une taxonomie spécialisée

Pour comparer des attaques issues d'articles différents, il est nécessaire de les rattacher à un référentiel commun. Le référentiel le plus utilisé en renseignement sur les menaces, MITRE ATT&CK, a été conçu pour les menaces informatiques classiques et ne couvre pas nativement des techniques comme l'injection de *prompt* ou le *jailbreak*. Le référentiel MITRE ATLAS, dédié aux systèmes d'intelligence artificielle, répond à ce besoin, mais il introduit une autre difficulté : certaines de ses techniques sont proches les unes des autres, et un modèle peut proposer un identifiant qui existe bien dans la taxonomie sans pour autant correspondre à l'attaque décrite. Ainsi, un *jailbreak*, qui vise les protections du modèle lui-même, et une injection de *prompt*, qui détourne les instructions d'une application, consistent tous deux à faire suivre au modèle des instructions malveillantes : leurs descriptions se ressemblent, alors que les défenses adaptées diffèrent.

### 1.3.3 Retrouver des cas réellement pertinents, et non seulement proches

Face à une nouvelle attaque, il faut retrouver dans la base les cas dont la défense peut s'appliquer. Une approche naturelle consiste à mesurer la similarité entre la description de la nouvelle attaque et celle des cas, mais deux descriptions proches ne décrivent pas nécessairement la même attaque. Comme le montre le tableau 1.1, une injection cachée dans un courriel et une injection saisie directement par l'utilisateur relèvent de la même famille, mais la première appelle un contrôle des contenus externes, alors que la seconde appelle un contrôle de l'entrée de l'utilisateur. La pertinence d'un cas dépend donc d'une description suffisamment fine de l'attaque, et de la qualité de la classification des cas : un cas mal classé peut être retrouvé pour une attaque à laquelle il ne correspond pas. Il faut aussi savoir reconnaître qu'aucun cas de la base ne couvre une attaque, plutôt que de retenir le cas le moins éloigné.

### 1.3.4 Générer des recommandations adaptées, vérifiables et traçables

Dans ce mémoire, nous distinguons deux formes d'hallucination. L'**hallucination factuelle** désigne une affirmation fausse au regard des connaissances établies. La **non-fidélité à la source** désigne une affirmation qui n'est pas justifiée par les documents fournis au modèle, même si elle peut sembler plausible. C'est la seconde qui nous concerne directement : nous considérons qu'une recommandation est hallucinée lorsque son contenu n'est justifié par aucun des cas sur lesquels elle est censée s'appuyer.

Même lorsque des cas pertinents sont retrouvés, le modèle chargé de rédiger la recommandation peut s'en écarter, ajouter des éléments non justifiés, recopier une défense sans l'adapter, ou reprendre une défense qui ne vise pas le bon point de l'attaque. Une recommandation utile doit donc être adaptée à l'attaque, rattachée à sa source pour qu'un analyste puisse la contrôler, et vérifiée avant d'être proposée. Une solution courante consiste à demander au modèle de relire et de corriger sa propre réponse, mais plusieurs travaux montrent que cette auto-correction est peu fiable : un modèle a tendance à juger favorablement ce qu'il a lui-même produit [31, 13]. Se pose alors la question de savoir comment vérifier une recommandation sans dépendre du modèle qui l'a générée, et surtout de savoir ce que cette vérification garantit réellement.

### 1.3.5 Difficulté transversale : la propagation des erreurs

Ces quatre difficultés ne sont pas indépendantes. Une erreur commise lors de l'extraction ou du rattachement à la taxonomie peut fausser la recherche des cas similaires, et une recherche faussée peut conduire à une recommandation correctement citée mais inadaptée. Par exemple, si une attaque de type *jailbreak* est classée par erreur comme une injection de *prompt*, le système retrouvera des cas d'injection, et la défense proposée, bien qu'appuyée sur une source réelle, ne répondra pas à l'attaque. Le problème ne se réduit donc pas à la qualité de chaque étape prise isolément : il porte aussi sur la manière dont les erreurs se transmettent d'une étape à l'autre. Mesurer cette propagation est l'un des objectifs de ce travail.

### 1.3.6 Synthèse des difficultés

Les difficultés qui motivent ce travail peuvent être résumées en quatre points, chacun associé à une étape de l'approche proposée :

1. **l'extraction automatique d'informations fiables** à partir d'articles scientifiques hétérogènes ;
2. **la classification correcte des attaques** dans une taxonomie spécialisée, où certaines techniques sont proches ;
3. **la recherche de cas réellement pertinents**, et non simplement proches sur le plan sémantique ;
4. **la génération de recommandations adaptées, vérifiables et traçables**, sans dépendre du modèle qui les produit.

La propagation des erreurs relie ces quatre difficultés : une erreur commise à l'une des étapes peut se transmettre aux suivantes. Ces quatre difficultés conduisent directement aux objectifs de l'approche CARL, présentés au chapitre 3, et aux questions de recherche formulées ci-dessous.

## 1.4 Problématique et questions de recherche

**Comment exploiter automatiquement les connaissances issues de la littérature scientifique pour recommander des défenses contextualisées et traçables contre les attaques visant les LLM, tout en évaluant les garanties apportées par les mécanismes de contrôle et l'impact de la propagation des erreurs sur la qualité des recommandations ?**

Cette problématique comporte deux volets. Le premier est la conception d'une approche capable de produire de telles recommandations en répondant aux quatre difficultés précédentes. Le second est l'évaluation de ce que cette approche garantit réellement. Il ne suffit pas, en effet, qu'un identifiant soit accepté par la taxonomie, qu'un cas soit jugé proche de l'attaque ou qu'une recommandation cite une source : il faut mesurer si l'identifiant est correct, si le cas est pertinent et si la recommandation est adaptée à l'attaque.

Ce second volet se décompose en trois questions de recherche (*Research Questions*, RQ), chacune portant sur un mécanisme de contrôle de l'approche présentée au chapitre 3 et évaluée au chapitre 4 :

- **RQ1 — Classification.** Quel est l'écart entre la validité et l'exactitude de la classification : un identifiant MITRE ATLAS validé par le système désigne-t-il réellement la bonne technique d'attaque ?
- **RQ2 — Récupération.** Les cas retrouvés pour une nouvelle attaque sont-ils pertinents, et dans quelle mesure les erreurs de classification de la base dégradent-elles cette récupération ? Le seuil de similarité permet-il de signaler qu'une attaque n'est pas couverte ?
- **RQ3 — Recommandation.** Quelles propriétés le mécanisme de contrôle vérifie-t-il réellement (ancrage dans une source, adaptation, adéquation au mécanisme de l'attaque), et quelle est la qualité perçue des recommandations acceptées ?

RQ3 ne permet pas de conclure que les défenses recommandées sont efficaces contre les attaques : cette efficacité n'a pas été testée directement. Elle porte sur ce que le contrôle vérifie et sur la qualité perçue par des évaluateurs.

*Tableau 1.2 — Questions de recherche, dimensions étudiées et contributions*

| Question | Dimension étudiée | Mécanisme de contrôle concerné | Contribution |
|---|---|---|---|
| RQ1 | Écart entre validité et exactitude de la classification | Validation de l'identifiant ATLAS | C1 (conception), C2 (écart mesuré) |
| RQ2 | Pertinence des cas récupérés et effet des erreurs de classification | Seuil de similarité et filtre par technique | C1, C2 |
| RQ3 | Propriétés vérifiées par le contrôle et qualité perçue des recommandations | Vérification par une règle extérieure au modèle | C1, C2 |
| Transversale | Propagation des erreurs d'une étape à l'autre | Ensemble de la chaîne | C2 |

La **propagation des erreurs** n'est pas une quatrième question indépendante : elle relie les trois précédentes. Chaque question mesure l'écart entre ce qu'un mécanisme vérifie et ce qu'il est censé garantir, et les trois sont évaluées sur les mêmes cas, ce qui permet de suivre une erreur d'une étape à la suivante : une erreur de classification (RQ1) peut fausser la récupération (RQ2), qui peut à son tour conduire à une recommandation citée mais inadaptée (RQ3). Les contributions C1 et C2 sont présentées au chapitre 3.

L'**extraction des entités**, qui précède ces trois étapes, ne fait pas l'objet d'une question de recherche. Elle sert à choisir l'extracteur utilisé dans l'approche, et son évaluation, menée sur un seul article annoté, est présentée comme une évaluation préliminaire. Ses erreurs ne sont pas ignorées pour autant : elles se retrouvent dans le contenu des cas, que la revue manuelle utilisée pour RQ1 examine directement.

## 1.5 Périmètre et niveau d'ambition

Trois choix délimitent le périmètre de ce travail.

**Attaques considérées.** Nous nous concentrons sur les attaques qui visent directement les LLM et les applications qui les intègrent, telles qu'elles sont décrites dans la littérature récente et dans MITRE ATLAS : principalement l'injection de *prompt*, directe ou indirecte, le *jailbreak* et l'empoisonnement des données d'entraînement. Les attaques plus éloignées de ces familles, comme l'inférence d'appartenance ou l'extraction de modèle, ne sont pas couvertes par notre base ; elles servent uniquement à tester la capacité du système à signaler une attaque inconnue.

**Source des connaissances.** Les connaissances sont extraites exclusivement d'articles scientifiques : un corpus de quatorze articles, dont trois articles de départ et onze articles publiés sur arXiv, présentés au chapitre 4. Les rapports de renseignement sur les menaces (CTI) ne sont pas utilisés, car les attaques contre les LLM sont aujourd'hui surtout décrites dans des articles de recherche, qui présentent à la fois le mécanisme de l'attaque et, souvent, une défense évaluée.

**Niveau d'ambition.** L'objectif est un prototype de recherche, et non un système prêt à être déployé. Il s'agit de montrer qu'une chaîne de traitement complète, de l'article à la recommandation vérifiée, peut être construite avec des modèles exécutés localement, puis de mesurer ce que chacune de ses étapes garantit réellement. Le prototype est évalué sur un corpus restreint ; tester l'efficacité réelle des défenses recommandées face à l'attaque, par exemple en générant des variantes de cette attaque, sort du périmètre de ce travail. CARL produit des recommandations à partir de la littérature scientifique : il ne constitue pas un système de validation opérationnelle des défenses, et une recommandation acceptée par CARL doit encore être évaluée par un analyste avant d'être appliquée.

## 1.6 Enjeux

Ce travail s'adresse à trois publics. L'analyste en cybersécurité, qui dispose de peu de temps pour identifier une défense applicable à une attaque signalée, a besoin de recommandations dont il peut vérifier la source. Le chercheur peut confronter une nouvelle attaque à la littérature existante sans en faire une lecture exhaustive. Enfin, les équipes qui développent des applications fondées sur des LLM ont besoin de mesures de protection dont l'origine est identifiable avant de les mettre en œuvre.

## 1.7 Conclusion

Ce chapitre a précisé le problème étudié : transformer une littérature scientifique abondante et dispersée en recommandations de défense fiables contre les attaques visant les LLM. Il a mis en évidence quatre difficultés : extraire des informations fiables des articles, classer correctement les attaques dans une taxonomie spécialisée, retrouver des cas réellement pertinents et générer des recommandations adaptées, vérifiables et traçables, ainsi que le risque de voir les erreurs se propager d'une étape à l'autre. Il a ensuite décomposé la question centrale en trois questions de recherche, et délimité le périmètre du travail. Le chapitre suivant présente les travaux existants qui exploitent des textes de cybersécurité à l'aide de modèles de langage, afin d'identifier dans quelle mesure ils répondent à ces difficultés.
