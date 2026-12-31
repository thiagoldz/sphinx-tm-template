# Usage de l'IA

J'ai décidé de ce que l'agent devait faire, choisi les solutions, joué le rôle du LLM à
la main, mené les essais avec le vrai agent et relu les textes. La motivation et les
réflexions personnelles viennent de moi.

Pour avancer, j'ai travaillé avec Claude Code, l'assistant de programmation d'Anthropic
(« l'IA » dans la suite de ce chapitre). Je lui ai soumis mes idées, nous avons discuté
des plans et comparé plusieurs solutions, puis j'ai choisi. À partir de ces échanges, de
mes essais et de mon journal, l'IA a écrit le code de l'agent et rédigé la plus grande
partie du texte, avec ses schémas et ses tableaux.

## Le code et les tests

```{list-table} Le code et les tests : la part de l'IA et la mienne
:header-rows: 1
:stub-columns: 1
:widths: 20 40 40

* - Partie
  - Ce que l'IA a fait
  - Ce que j'ai fait
* - La situation concrète
  - transformé mon raisonnement en liste d'outils, rédigé la note et proposé cinq des onze messages de Noah (n° 4, 5, 9, 10 et 11)
  - décrit comment je planifie moi-même, fourni les autres messages, puis traité des notes à la main en jouant le rôle du LLM
* - Le test de LFM3
  - préparé le test et proposé les points de chaque réponse
  - fait les essais et les mesures, vérifié les points
* - Les sept outils
  - écrit le code, avec des commentaires, et essayé les fonctions sur un agenda jetable
  - relu le code, expliqué une partie de ses lignes en répondant aux questions de l'IA, lancé les outils un par un
* - La boucle, le *prompt* système, les descriptions des outils et l'accord
  - écrit le code à partir de la boucle des labos, puis corrigé le *prompt* après les essais
  - programmé les labos du cours, avec l'aide de l'IA quand j'étais bloqué ; lancé l'agent et répondu à ses questions ; choisi comment régler le cas de l'évaluation
* - Telegram
  - écrit le programme et ses corrections, essayés d'abord avec un faux Telegram
  - choisi Telegram, créé le bot et fait tous les essais réels, dont la coupure d'Internet qui a révélé une faille ; décidé des corrections
* - L'agenda en direct
  - écrit tout le code de la page, essayée avec quatre notes sur une copie de l'agenda
  - eu l'idée de la page, choisi son style et essayé le résultat
* - Les tests du 21.12.2026
  - écrit les programmes de test et les corrections qui ont suivi
  - lancé tous les tests ; posé la question sur les dates lointaines, qui a révélé l'erreur sur le mois
* - Les tests de conflit du 28.12.2026
  - proposé les deux notes et écrit le programme qui les répète
  - lancé les vingt essais et mené les trois conversations ; eu l'idée de répondre par un second créneau occupé
```

Quand j'écris dans ce travail « j'ai ajouté » ou « j'ai précisé » à propos du code ou du
*prompt*, c'est donc l'IA qui a écrit la modification ; je l'ai demandée ou acceptée,
puis j'ai essayé le résultat.

## Le texte

```{list-table} Le texte : la part de l'IA et la mienne
:header-rows: 1
:stub-columns: 1
:widths: 20 40 40

* - Partie
  - Ce que l'IA a fait
  - Ce que j'ai fait
* - L'introduction
  - proposé un plan à partir du modèle du professeur, puis rédigé le texte à partir de mes autres chapitres
  - fourni le contenu par mon projet (la problématique et les paliers viennent de mon cahier des charges) ; relu le texte, fait présenter les paliers, puis fait retirer une répétition avec la section « Progression du TM »
* - Le problème et la progression du TM
  - rédigé le texte et les tableaux à partir de mon cahier des charges et de mes réponses à ses questions
  - donné les idées, validé chaque partie l'une après l'autre
* - La motivation
  - corrigé la langue, cherché les sources et les chiffres sur les prix
  - écrit le texte
* - L'architecture
  - détaillé le plan, rédigé le texte, réalisé le schéma de la boucle, comparé le texte au code
  - fixé les trois parties et leur contenu, lancé la note suivie tour par tour, relu et fait préciser le chapitre
* - Les choix
  - proposé un plan, rédigé le texte et les tableaux
  - discuté le plan, relu et fait corriger le chapitre
* - « Pourquoi ces outils » et « Ce que ce partage m'a appris »
  - corrigé la langue et les formulations, cherché les sources sur la distillation
  - donné toutes les idées
* - Les outils
  - rédigé le texte, réalisé le schéma et les tableaux
  - relu le chapitre, demandé des corrections, essayé moi-même l'installation
```

Ma relecture a beaucoup compté dans le résultat. En suivant moi-même le guide
d'installation, j'ai vu que ses étapes étaient mal ordonnées et je les ai fait
réorganiser. Dans le chapitre des choix, j'ai fait expliquer la date fictive des notes et
corriger un style encore trop oral. Dans celui de l'architecture, j'ai demandé que chaque
nom tiré du code soit présenté, car le lecteur n'a pas ce code sous les yeux. Relire m'a
même permis de trouver une erreur de l'agent : je me suis demandé ce qui se passait
au-delà des 14 jours du calendrier, et les tests ont montré que « le 22 janvier »
devenait le 22 novembre.

L'IA a aussi cherché et vérifié les sources de tous les chapitres, et rédigé cette
description à partir de mon journal de travail.
