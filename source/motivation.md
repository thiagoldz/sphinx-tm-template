# Description du problème et motivation

## Le problème

### La tâche à automatiser

Entrée : ce que l'utilisateur fournit, date d'examen, rendez-vous chez le dentiste, séance de TM, devoirs, etc.
Le tout sous format texte dans une application type Notion, à définir encore lors de la création selon les outils disponibles.
Sortie : un ajout, une modification, une suppression sur le calendrier personnel, cela dépend de l'entrée et de la requête de l'utilisateur. De plus, l'agent peut planifier le déroulement de la tâche si c'est un devoir ou une évaluation, il peut consacrer un créneau de séance devoir ou de révision en fonction de l'emploi du temps disponible. Pour éviter une mauvaise suggestion, l'agent demande toujours l'approbation avant une quelconque modification. En cas de conflit, il le signale à l'utilisateur et lui suggère une modification.
**L'agent a accès au calendrier personnel**

**→ Automatiser la mise à jour de l'agenda et la planification des révisions, une tâche que je fais à la main plusieurs fois par semaine.**

### Pour qui, et le besoin réel

Premièrement moi-même, je dois souvent faire ça : repenser à tous mes plannings, qu'ils soient scolaires ou privés, et c'est souvent pénible de tout bien coordonner.
En outre, il y a un réel manque d'organisation chez les étudiants causé par la procrastination, que ce soit pour les révisions ou pour les devoirs. L'agent IA résoudrait un problème concret.
Les entreprises aussi pourraient être intéressées par un agent IA de gestion du temps souverain. 

### Ce qui existe déjà, et mon angle

Déjà existant mais sur le cloud : Motion {cite}`motion`, Reclaim.ai {cite}`reclaim`.
**Motion** est un outil tout-en-un (tâches, calendrier, projets) qui planifie et replanifie automatiquement sa journée par IA, tandis que **Reclaim.ai** se greffe sur le compte Google Calendar ou Outlook pour réserver du temps aux tâches et aux habitudes, autour des réunions.
La distinction avec mon projet :
1. Personnes ciblées : les étudiants, avec leur horaire scolaire, leurs périodes de cours, leurs devoirs et leurs révisions.
2. Les données : 
	- chez eux : des serveurs américains
	- chez moi : l'agenda sur ma machine, le LLM chez Infomaniak (serveurs en Suisse)
3. La transparence de l'agent :
	- chaque changement attend l'accord de l'utilisateur à la place de décider tout seul.
4. La langue et le prix :
    - eux : anglais, abonnement (Reclaim.ai a une version gratuite limitée)
    - moi : français, payé à l'usage (appels à l'API d'Infomaniak)

## Motivation

Premièrement, l'idée m'est venue à la rentrée : je n'avais pas d'agenda et je devais en trouver un qui me convenait dans le format, donc j'ai pris un agenda basique. Mais le souci, c'est que je me rends compte que c'est pénible de noter et parfois de s'organiser pour les devoirs, révisions, etc. Je n'ai pas d'outil à disposition pour faire cela. C'est de là que vient cette idée. 

Cet agent m'intéresse particulièrement par son utilité : avoir un emploi du temps bien structuré. De plus, le côté souverain me permettra de comparer les deux mondes de l'IA actuelle : d'un côté l'open source et de l'autre les fournisseurs fermés. D'un point de vue technique aussi, j'ai envie de comprendre les mécanismes derrière le tool calling, la boucle agentique, la gestion de la mémoire ; ce projet me permettra de réellement les aborder, les utiliser ou encore les tester. 

Je pense aussi que la souveraineté est nécessaire dans ce sujet car le planning c'est quelque chose de personnel et ce qu'il contient révèle de la sphère privée de chacun, comme les rendez-vous médicaux. La souveraineté permet de garder ses données en Suisse, sur sa machine ou chez un hébergeur suisse, plutôt que sur des serveurs américains où une fuite est possible {cite}`openai2023outage`.





