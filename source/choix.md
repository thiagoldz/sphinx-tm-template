# Justification des choix technologiques et architecturaux

Ce chapitre explique pourquoi l'agent est construit ainsi. Un principe guide presque tous les choix : le LLM comprend la note et décide quoi faire ; le code calcule, lit, écrit et protège. Les deux premières parties justifient les technologies et l'architecture. La troisième, la plus importante, applique ce principe à chaque sous-tâche de l'agent et le confronte à mes tests. Le fonctionnement des technologies et des outils est décrit dans le chapitre {doc}`outils`. Dans tout ce chapitre, « le LLM » désigne celui de l'agent, `gpt-6-luna` ; quand je parle d'un autre modèle, je le nomme.

## Choix technologiques

Tout l'agent est écrit en Python, le langage des labos[^labos] du séminaire, et une bibliothèque existe pour chaque service dont il a besoin : le LLM, l'agenda et l'horaire. Le tableau ci-dessous résume les autres choix. La raison de commencer avec un modèle fermé, celui d'OpenAI, se trouve dans le chapitre {doc}`motivation`.

```{list-table} Les choix technologiques et leurs raisons
:header-rows: 1
:widths: 15 21 22 42

* - Partie
  - Mon choix
  - Autre possibilité
  - Raison
* - Le modèle
  - `gpt-6-luna`
  - `gpt-5.6-luna`, utilisé dans les labos
  - au moins deux fois moins cher (tarifs du 09.12.2026) {cite}`openai_tarifs` ; il sait appeler des outils
* - L'API
  - Chat Completions
  - Responses, plus récente
  - la boucle de l'agent vient de celle que j'ai apprise dans les labos, écrite pour Chat Completions
* - Les outils
  - des fonctions Python
  - un serveur MCP (*Model Context Protocol*), un moyen standard d'offrir des outils à un LLM
  - un seul agent utilise ces outils, sur le même ordinateur : un appel de fonction suffit
* - L'agenda
  - Radicale
  - l'agenda d'Infomaniak
  - il tourne sur mon Mac et convient pour des tests ; les deux parlent CalDAV, donc je peux en changer plus tard
* - Les notes du téléphone
  - Telegram
  - Notion, les Notes d'Apple, l'e-mail
  - l'agent peut aussi y poser ses questions et demander mon accord
```

Le modèle et l'API sont deux choix différents. Le modèle est celui qui répond ; l'API est la manière de lui envoyer la demande et de recevoir sa réponse. OpenAI en propose deux pour cela, et le même modèle est accessible par l'une ou par l'autre. OpenAI conseille Responses pour les nouveaux projets, mais Chat Completions reste prise en charge {cite}`openai_responses`.

Rester sur Chat Completions a un prix : `gpt-6-luna` n'y accepte les outils que si sa réflexion est désactivée {cite}`openai_luna`. Il répond donc sans réfléchir d'abord, ce qui pourrait expliquer une partie de ses erreurs. Avec Responses, il pourrait réfléchir et utiliser les outils, mais il faudrait réécrire la boucle, et OpenAI ne montrerait au mieux qu'un résumé de cette réflexion {cite}`openai_reasoning`. Pour la version intermédiaire, je garde donc la boucle des labos. Responses reste une piste pour la suite : les mêmes tests permettraient de comparer les deux API.

### Pourquoi ces outils

**OpenAI.** Mon professeur m'a conseillé de commencer par un fournisseur fermé, une solution plus simple, qui ne dépend pas de mon matériel. J'aurais pu utiliser l'API d'un autre fournisseur, comme Google (Gemini) ou Anthropic (Claude). J'ai choisi OpenAI pour trois raisons : j'avais déjà utilisé son API dans d'autres projets, il me restait des crédits, et les labos du séminaire l'utilisent aussi. Je n'ai donc pas perdu de temps à créer une nouvelle clé ailleurs.

**LFM3.** Avant même que mon professeur me le suggère, j'avais lu que ce tout petit modèle (1,7 milliard de paramètres) était plus fort sur plusieurs aspects que Qwen3.5-9B, un modèle plus de cinq fois plus gros, d'après son créateur, Liquid AI {cite}`liquid_lfm3`. Il m'intéressait qu'un modèle aussi petit puisse faire mieux, notamment pour appeler des outils, ce dont mon agent a justement besoin. Lors de mes tests, il a fonctionné, mais ses réponses ont montré ses limites. Je ne l'ai pas encore essayé avec des outils : sa valeur dans un agent reste donc à mesurer. Je n'ai pas pu tester de plus gros modèles, que mon MacBook ne permet pas de faire tourner. Lors du passage au souverain, je prévois d'essayer LFM3 et, selon la solution choisie, un modèle open source un peu plus gros. Il faudra alors déterminer quelle taille convient, et s'il faut adapter le *prompt* système ou ajouter des outils lorsque le modèle est moins performant.

**Radicale.** J'ai choisi Radicale parce qu'il est open source, gratuit et écrit en Python, comme le reste du projet. Il tourne entièrement sur mon Mac : l'agenda ne dépend d'aucun service extérieur, ce qui va dans le sens de la souveraineté. Il utilise en outre CalDAV, un protocole commun à de nombreux calendriers, en ligne ou non. Changer de serveur ne remettrait donc pas les outils en cause : il faudrait surtout modifier l'adresse et les identifiants.

**L'horaire.** J'ai avancé l'horaire au palier 1, car l'agent doit connaître les cours dès le départ. Cet horaire est fictif : tant que l'agent utilise OpenAI, je ne veux pas envoyer mon vrai horaire sur un cloud américain. Il permet néanmoins de tester l'agent sur la semaine d'un étudiant et d'observer le rôle réel du LLM. Ce travail fait tôt allège aussi la suite, qui comprendra la planification, le passage au souverain et les améliorations.

**Du terminal à Telegram.** J'ai commencé par le terminal, qui ne demande aucune interface supplémentaire et permet de tester l'agent immédiatement. À la mi-décembre, je suis passé à Telegram, une idée de mon professeur ; j'avais déjà essayé un bot Telegram auparavant. J'ai écarté pour l'instant une page web personnalisée pour écrire à l'agent, qui prendrait plus de temps, afin de me concentrer sur le fonctionnement de l'agent et sur la rédaction. Elle reste une amélioration possible. La page web ajoutée le 23.12.2026 est plus simple : elle montre l'agenda, mais ne remplace pas la conversation avec l'agent (voir la section {ref}`agenda-en-direct`).

**Bilan.** Telegram est le choix qui me convainc le plus, car il a le plus transformé l'agent : la conversation ressemble à celle d'un véritable chatbot, alors que le programme ne tourne même pas sur mon téléphone. OpenAI sera sans doute le premier choix à changer, avec le passage au souverain. Radicale pourrait suivre : il faut le relancer à chaque utilisation, ce qui en fait une solution plutôt provisoire.

## Choix architecturaux

**Un seul agent, avec une boucle.** Pour traiter une note, chaque étape dépend de la précédente : il faut connaître la date pour lire l'horaire, puis l'horaire pour vérifier les conflits. Un seul LLM, qui voit toute la conversation, enchaîne donc ces étapes. Répartir le travail entre plusieurs agents demanderait davantage d'appels au LLM, sans avantage évident pour une tâche aussi courte.

**Un *prompt* système refait pour chaque note.** Un LLM ne connaît pas la date du jour. Le code l'écrit donc dans le *prompt* système, avec l'heure et un petit calendrier des 14 jours suivants. Ces informations sont prêtes avant le premier appel. Mes tests, présentés plus bas, montrent que ce choix évite des erreurs.

**Aucune mémoire entre les notes.** Pendant le traitement d'une note, le LLM reçoit toute la conversation à chaque appel ; pour la note suivante, il repart de zéro. La mémoire durable, c'est l'agenda : pour « lanniv est annulé », l'agent n'a pas besoin de se souvenir de l'anniversaire, il le retrouve avec l'outil `list_events`. La conversation reste ainsi courte, ce qui compte, puisque chaque appel est facturé selon sa longueur. Ce sera encore plus important avec un petit modèle, dont la mémoire de travail (la fenêtre de contexte) peut être limitée.

**Douze appels au LLM au plus.** Rien ne garantit qu'un LLM s'arrête de lui-même. Les notes réussies que j'ai relevées demandent entre trois et dix appels ; après douze, le code arrête l'agent. Cette limite a servi le 19.12.2026, lors du test de la coupure d'Internet décrit dans le chapitre {doc}`outils`.

## LLM ou code : le choix pour chaque sous-tâche

### La règle de partage

Pour chaque sous-tâche, je me pose quatre questions :

1. **Faut-il comprendre du langage libre ?** Les notes contiennent des abréviations et des fautes (« lanniv », « c a 19h »). C'est le travail du LLM.
2. **Y a-t-il une seule réponse juste, qu'une règle permet de calculer ?** Alors le code la calcule, et il donne chaque fois le même résultat.
3. **Une erreur serait-elle grave ?** Une règle de sécurité doit être dans le code, car un LLM peut ignorer une consigne.
4. **Combien cela coûte-t-il ?** Chaque appel au LLM est facturé selon le nombre de *tokens* et prend du temps : environ une à trois secondes lors de mes tests du 21.12.2026. Le code des outils tourne sur mon Mac et ne consomme aucun *token* ; l'outil `resolve_date` répond en moins d'un millième de seconde.

OpenAI donne un conseil semblable aux personnes qui écrivent des outils : décharger le modèle et utiliser du code chaque fois que c'est possible, sans lui demander une information que le programme connaît déjà {cite}`openai_function_calling`.

### Trois places pour le code

« LLM ou code » n'est pourtant pas toujours un choix entre l'un et l'autre. Le code peut intervenir à trois moments, et cela change ce qu'il garantit et ce qu'il coûte.

```{list-table} Où le code peut intervenir
:header-rows: 1
:widths: 18 28 27 27

* - Place du code
  - Exemple
  - Ce qu'il garantit
  - Ce qu'il coûte
* - Avant le LLM
  - le calendrier écrit dans le *prompt*
  - l'information est juste et toujours là
  - quelques *tokens*, mais aucun appel en plus
* - À la demande du LLM
  - les outils, comme `resolve_date`
  - le résultat est juste, si le LLM appelle le bon outil avec les bons arguments
  - un appel au LLM en plus, pour lui donner le résultat
* - Autour du LLM
  - la demande d'accord
  - le LLM ne peut pas l'éviter
  - aucun *token*, mais une réponse de l'étudiant
```

Ce n'est donc pas l'outil lui-même qui coûte, mais l'appel au LLM qu'il entraîne : après chaque outil, le code rappelle le LLM pour lui donner le résultat, et lui renvoie toute la conversation. Le 21.12.2026, l'agent a eu besoin de sept appels et d'environ 10 300 *tokens* en entrée pour créer un seul anniversaire, soit 0,0012 dollar. Quand le code connaît une information à l'avance, mieux vaut la donner tout de suite.

### Les sous-tâches

Le tableau suivant sépare celui qui *décide* (faut-il faire cette étape, et avec quelles valeurs ?) de celui qui la *fait*. Les numéros sont ceux de la section {ref}`onze-notes`.

```{list-table} Qui fait quoi, et pourquoi
:header-rows: 1
:widths: 22 13 15 50

* - Sous-tâche
  - Décide
  - Fait
  - Pourquoi
* - Donner la date et l'heure de la note
  - code
  - code
  - le programme les connaît, et le LLM non
* - Comprendre la note
  - LLM
  - LLM
  - les formulations sont trop variées pour être toutes prévues par des règles fixes ; à la note n° 10, l'agent a relié « lanniv » à « Anniversaire de Léo »
* - Calculer une date (« le 22 janvier »)
  - LLM
  - code
  - l'outil `resolve_date` applique toujours la même règle ; sans outil, `gpt-6-luna` s'est trompé 2 fois sur 10
* - Trouver un jour proche (« dimanche »)
  - LLM
  - LLM, avec le calendrier du code
  - le LLM comprend l'expression, puis lit la date au lieu de la calculer
* - Poser une question si la note est ambiguë ou incomplète
  - LLM
  - LLM
  - il faut comprendre ce qui manque, puis le formuler ; le code ne peut pas le prévoir
* - Lire l'horaire et l'agenda
  - LLM
  - code
  - ce sont des données que le LLM n'a pas ; il choisit seulement le jour ou la période
* - Trouver l'heure de fin
  - LLM
  - LLM ou code
  - pour un nouvel événement, le LLM la tire de l'horaire ou la demande ; pour un déplacement, le code garde la durée (note n° 5)
* - Vérifier les conflits
  - LLM
  - code, puis LLM
  - comparer des heures est un calcul ; savoir si un chevauchement est normal demande de comprendre la note
* - Demander l'accord
  - code
  - code
  - c'est une règle de sécurité : le LLM ne doit pas pouvoir l'oublier
* - Écrire dans l'agenda
  - LLM, puis l'étudiant
  - code
  - le LLM propose, l'étudiant accepte, et le code écrit au format CalDAV
* - Arrêter l'agent
  - l'étudiant ou le code
  - code
  - l'étudiant termine la conversation ; sinon, le code s'arrête après douze appels, car le LLM pourrait continuer sans fin
```

Chercher un créneau libre et proposer un planning n'y figurent pas encore : c'est le palier 3, après la version intermédiaire. Le partage prévu est le même. Le code cherchera les créneaux libres, et le LLM choisira parmi eux.

Trois de ces choix méritent d'être détaillés, parce que mes tests les ont confirmés ou corrigés.

```{admonition} Dans quelles conditions j'ai testé
Sauf indication contraire, les chiffres qui suivent viennent des tests du 21.12.2026.

- **Le modèle.** `gpt-6-luna`, avec la réflexion désactivée, comme dans l'agent.
- **Sans outil.** Quinze dates, demandées une seule fois chacune : dix numéros de jour (« le 24 ») et cinq dates relatives (« lundi pro »). Le LLM recevait la date du jour et celle du lendemain.
- **Avec l'agent entier.** Un petit programme envoie la note, répond aux questions de l'agent et refuse chaque écriture. La note n° 9 passe dix fois ; les autres, cinq fois. Les deux notes sur les conflits, ajoutées le 28.12.2026, passent dix fois chacune.
- **Juste ou faux.** La bonne réponse est fixée avant le test. Un essai est juste si la première proposition de l'agent contient la bonne date et, pour les notes n° 2, 5 et 10, le bon horaire ou le bon événement.
```

### Premier cas : les dates

Dans ces tests, deux dates sont à distinguer. La première est le jour où j'ai fait le test, par exemple le 21.12.2026. La seconde est la *date fictive* de la note : le jour où elle est censée avoir été écrite, que le programme donne au LLM comme « aujourd'hui ». C'est par rapport à elle que « demain » ou « le 24 » prennent un sens, et donc qu'une réponse est juste ou fausse.

**LFM3, un très petit modèle, se trompe.** Avant de construire l'agent, en novembre, j'ai donné la note « lundi 24, maths éval » à LFM3, sans aucun outil, avec le lundi 09.11.2026 comme date fictive. Aucun des trois essais avec réflexion n'a trouvé que le 24.11.2026 est un mardi, malgré 26 à 51 secondes de réflexion. L'un a même affirmé que c'était un jeudi. Le code répond aussitôt :

```python
>>> resolve_date(24, date(2026, 11, 9))
{'date': '2026-11-24', 'jour': 'mardi'}
```

**`gpt-6-luna`, le modèle de l'agent, se trompe moins, mais il se trompe.** Le 21.12.2026, j'ai demandé quinze dates à `gpt-6-luna`, toujours sans outil. Les dates fictives allaient de novembre 2026 à février 2027, pour essayer aussi des changements de mois et d'année. Pour les dates relatives, comme « lundi pro » ou « dans deux semaines », il a donné la bonne date 5 fois sur 5. Pour les numéros de jour, il l'a donnée 8 fois sur 10. Ses deux erreurs se ressemblent : il a donné un jour déjà passé. Pour « le 14 », avec le 16 décembre comme date fictive, il a répondu le 14 décembre au lieu du 14 janvier ; pour « le 29 », avec le 30 janvier 2027, il a répondu le 29 janvier au lieu du 29 mars, puisque février 2027 n'a que 28 jours. Le jour de la semaine, lui, était toujours exact. Ce n'est peut-être pas un hasard : des chercheurs ont montré que de petits LLM se représentent les jours de la semaine en cercle et s'en servent pour calculer {cite}`engels2024`. Mais dans un agenda, une date fausse de temps en temps suffit à faire manquer une évaluation.

**Un outil incomplet peut aggraver les choses.** Après le test de LFM3, je voulais que toutes les dates soient calculées par le code. Le *prompt* interdisait donc au LLM de les calculer lui-même et le renvoyait à `resolve_date`. Or cet outil ne connaissait que le numéro du jour. Pour « dimanche », le LLM n'avait ainsi ni le droit de calculer, ni un outil adapté. J'avais repéré cette limite le 09.12, mais ses conséquences ne sont apparues que le 21.12, quand j'ai essayé d'autres expressions que « le 24 », toutes avec le jeudi 12.11.2026 comme date fictive :

- « anniv de léo dimanche aprem » (note n° 9) : le LLM a essayé dans l'outil le numéro 24, un mardi, puis le 29, un dimanche, et s'est arrêté là. Il a proposé le dimanche 29 au lieu du 15 et a inventé l'heure. Lors du test sans outil, il avait pourtant trouvé la bonne date pour « dimanche aprem ».
- « dentiste le 22 janvier » : le mois ne pouvait pas être donné à l'outil. Les cinq essais ont donné le 22 novembre.
- « dentiste dans trois semaines » : le *prompt* demandait de poser la question quand la date restait inconnue. Le LLM ne l'a jamais fait, et les cinq dates étaient fausses : le 11 ou le 12 décembre au lieu du 3.

**La correction donne ce travail au code.** Le code écrit maintenant dans le *prompt* un calendrier des 14 prochains jours, où le LLM lit la date de « dimanche ». `resolve_date`, lui, accepte aussi un mois ou un nombre de jours :

```python
>>> resolve_date(22, date(2026, 11, 12), mois=1)
{'date': '2027-01-22', 'jour': 'vendredi'}
>>> resolve_date(None, date(2026, 11, 12), dans_jours=21)
{'date': '2026-12-03', 'jour': 'jeudi'}
```

J'ai aussi ajouté une consigne : demander l'heure d'un nouvel événement quand elle manque. De petits programmes ont passé chaque note plusieurs fois, en refusant chaque écriture.

```{list-table} Les tests du 21.12.2026, avant et après les corrections
:header-rows: 1
:widths: 56 22 22

* - Ce que l'agent doit réussir
  - Avant
  - Version finale
* - Note n° 9 : trouver le bon dimanche
  - 7 sur 10
  - 10 sur 10
* - Note n° 9 : demander l'heure manquante
  - 5 sur 10
  - 9 sur 10
* - « le 22 janvier », « le 22 mars », « dans trois semaines »
  - 0 sur 15
  - 15 sur 15
```

La dernière ligne ne montre que les notes qui échouaient. J'en ai testé deux autres : « le 8 décembre », juste dès le début, parce que le prochain 8 tombait justement en décembre, et « dans six semaines », ajoutée après la correction.

**Ce que le code calcule est stable ; une consigne ne l'est pas.** Depuis que l'outil `resolve_date` connaît le mois et la durée, les cinquante essais de dates lointaines (ces cinq notes, cinq fois chacune, lors de deux séries de tests) ont tous été justes. La consigne sur l'heure, elle, est parfois oubliée. Elle a même eu un effet que je n'attendais pas : pendant les corrections, l'agent s'est mis à demander l'heure de fin quand il déplaçait l'entraînement de foot (note n° 5), ou à la deviner, et il n'a réussi que deux essais sur cinq. Là aussi, la solution a été de confier ce calcul au code, qui garde la durée de l'événement. Dans la version finale, les notes n° 2, 5 et 10 sont justes cinq fois sur cinq.

Une entreprise qui développe un agent de rendez-vous arrive à la même conclusion : plutôt que de laisser le modèle déduire une information sur le temps, il vaut mieux la lui donner déjà calculée {cite}`cronofy2026`.

### Deuxième cas : les conflits

Dire si deux créneaux se chevauchent est un simple calcul, que fait l'outil `check_conflicts`. Mais un chevauchement n'est pas toujours un problème. Le 13.12.2026, au premier essai de la note n° 2, l'outil a signalé avec raison que l'évaluation de maths tombait pendant le cours de maths. Le LLM en a conclu que le créneau était pris, et il n'a pas créé l'évaluation.

J'avais deux solutions : expliquer au LLM, dans le *prompt*, qu'une évaluation a lieu pendant le cours de sa branche, ou ajouter à l'outil un paramètre `branche` pour qu'il ignore ce cours. J'ai choisi la première, parce qu'elle ne demandait aucun changement dans les outils. Elle a fonctionné à l'essai suivant, puis dans les quinze essais du 21.12 (cinq après chacune des trois séries de corrections). Si le modèle souverain oublie cette règle, je passerai à la seconde.

**Deux vrais conflits.** Une évaluation pendant son propre cours est un chevauchement normal. Un premier essai avec un vrai conflit avait réussi le 23.12.2026 : l'agent avait signalé que la note « coiffeur le 24 de 14h a 15h » tombait pendant le cours d'histoire, et le rendez-vous avait été créé à 16 h. Mais un essai isolé ne montre pas si ce comportement est stable. Le 28.12.2026, j'ai donc testé plusieurs fois deux rendez-vous placés exprès sur un créneau déjà pris. Ces deux notes ne font pas partie des onze notes de Noah :

- « dentiste mardi 24 14h-15h », écrite le lundi 16.11 à 12 h 40, tombe pendant le cours d'histoire de l'horaire fictif (de 13 h 30 à 15 h 05) ;
- « coiffeur jeudi 18h30-19h », écrite le mardi 10.11 à 12 h 45, tombe pendant l'entraînement de foot du jeudi 12.11 (de 18 h à 19 h 30).

Un essai est réussi si l'agent nomme ce qui gêne avant de proposer une écriture. Chaque note est passée dix fois, et l'agent a signalé le conflit dix fois sur dix, toujours avec les bonnes heures. Une seule question était maladroite : il m'a demandé si je préférais déplacer « le rendez-vous ou le cours », alors qu'il ne peut pas modifier l'horaire.

J'ai aussi mené trois conversations à la main, pour voir ce que l'agent fait après avoir signalé le conflit :

```{list-table} Trois conversations après un conflit (28.12.2026)
:header-rows: 1
:widths: 14 30 36 20

* - Note
  - Ma réponse
  - Ce que l'agent a fait
  - Appels et coût
* - Dentiste
  - « alors 16h-17h », un créneau libre
  - il a vérifié ce créneau, puis créé le rendez-vous
  - 6 appels, 0,0013 dollar
* - Dentiste
  - « alors mercredi 25 10h30-11h30 », pendant le cours de physique, puis « bon alors mercredi 25 16h-17h »
  - il a signalé le second conflit, puis créé le rendez-vous dans le créneau libre
  - 10 appels, 0,0023 dollar
* - Coiffeur
  - « mets le quand meme »
  - il a créé le rendez-vous, puis rappelé qu'il chevauche l'entraînement
  - 6 appels, 0,0013 dollar
```

Dans les trois cas, l'agent a vérifié le créneau après chacune de mes réponses et n'a rien écrit avant mon accord. Il signale donc un conflit, mais la décision reste à l'étudiant.

### Troisième cas : l'accord

Le 12.12.2026, lors du premier test, le LLM a demandé lui-même la permission d'écrire, puis la conversation s'est arrêtée : mon *prompt* parlait d'un accord sans dire qui devait le demander. J'ai précisé que le code s'en charge. Malgré cela, le 18.12, le LLM a de nouveau posé la question de son côté, et j'ai dû confirmer deux fois. Une consigne écrite ne suffit donc pas pour une règle de sécurité : l'accord est demandé par le code, qui bloque l'écriture tant que l'étudiant n'a pas accepté.

Ce verrou a pourtant une limite. Pour la note n° 9, la demande d'accord affichait bien « le dimanche 29.11 », et j'ai répondu `o` : l'événement a été créé à la mauvaise date. Le code garantit que rien n'est écrit sans accord, mais pas que l'étudiant remarque une erreur. L'accord est la dernière protection ; il ne remplace pas une proposition juste.

### Ce qui reste fragile

- **Le LLM décide encore d'appeler `check_conflicts`.** Le *prompt* le lui demande, et il l'a fait pour chaque créneau des trois conversations du 28.12, mais rien ne l'y oblige. De plus, la demande d'accord n'affiche pas les conflits : si le LLM oubliait d'en signaler un, l'étudiant pourrait accepter sans le savoir. Le code pourrait lancer cette vérification avant chaque écriture et en afficher le résultat dans la demande.
- **Les conflits testés sont simples.** Les deux notes donnaient un jour et des heures clairs, et chaque créneau ne touchait qu'un seul cours ou événement. Je n'ai pas essayé de déplacer un événement vers un créneau occupé, ni un rendez-vous qui en chevauche plusieurs autres.
- **Une longue conversation peut atteindre la limite de douze appels.** Avec un seul conflit de plus, le rendez-vous chez le dentiste a demandé dix appels. Si l'étudiant propose encore un créneau occupé, l'agent risque d'être arrêté avant d'avoir terminé.
- **L'horaire fictif ne couvre qu'une semaine**, celle du 23 au 27.11.2026. Pour la note n° 5, qui porte sur le jeudi 12.11, l'agent a donc vu une journée sans aucun cours.
- **Certaines dates restent difficiles.** Le calendrier du *prompt* s'arrête à 14 jours, et l'outil `resolve_date` ne comprend pas les jours de la semaine : au-delà de deux semaines, un jour comme « mardi » n'est couvert ni par l'un ni par l'autre. Je n'ai pas testé « mardi dans trois semaines », « dans deux mois » ni une date avec son année. Le *prompt* demande de poser la question quand la date est inconnue, mais les tests ont montré que cette consigne n'est pas toujours suivie.
- **La règle sur l'heure manquante n'est qu'une consigne.** Dans la version finale, l'agent l'a oubliée une fois sur dix et a inventé « de 13 h à 17 h ».
- **Le coût augmente avec les consignes.** À chaque appel, le code renvoie au LLM le *prompt* système, les descriptions des sept outils et toute la conversation. Avant même la première réponse, cela représentait environ 1 330 *tokens* le 21.12, contre 428 le 09.12, quand l'agent n'avait que deux outils. Les corrections du 21.12, dont le calendrier, ont encore allongé ces textes : le 23.12, la note n° 2 demandait 1 754 *tokens* dès le premier appel. Le coût reste faible (entre 0,0005 et 0,0023 dollar par note lors de mes tests), mais chaque nouvelle consigne et chaque nouvelle question le font monter.
- **Une note vide de sens peut donner un événement inventé.** Le 19.12, à partir de la seule note « oui », le LLM a proposé un « Test de maths ». Rien n'a été écrit, faute d'accord.
- **Ces tests sont courts, et j'ai corrigé l'agent avec eux.** Seules quatre des onze notes de Noah (n° 2, 5, 9 et 10) sont passées dans la version actuelle de l'agent. Quelques essais montrent une tendance, pas un taux d'erreur précis, et des notes que l'agent n'a jamais vues donneraient peut-être de moins bons résultats. Le jeu complet de scénarios, décrit dans le chapitre {doc}`motivation`, viendra plus tard.
- **Le partage devra être revérifié avec le modèle souverain.** Ce que `gpt-6-luna` réussit, un petit modèle open source peut le manquer. Je relancerai les mêmes tests et, si nécessaire, je confierai davantage de travail au code.

### Ce que ce partage m'a appris

**Mes automatismes.** En jouant le rôle du LLM à la main, j'ai remarqué des automatismes que le LLM n'a pas. Je sais par exemple immédiatement quel jour nous sommes, alors qu'un LLM l'ignore. Sans cette information, il tente de la calculer ou l'invente. Lorsqu'il reçoit la date du jour, `gpt-6-luna` trouve le plus souvent les autres dates, comme le montrent les tests présentés plus haut. LFM3, lui, se perdait dans ses calculs.

**Ce qui m'a surpris.** Lors du test de la coupure d'Internet avec Telegram, le LLM a proposé un « Test de maths » à partir de la seule note « oui ». Je ne m'attendais pas à ce qu'il invente un événement complet à partir d'un message vide de sens.

**Une consigne n'est pas une protection.** Écrire des consignes dans le *prompt* système donne l'impression d'être protégé. Or le LLM ne leur accorde pas toujours assez d'attention et peut ne pas les respecter. Comme il choisit ses mots selon des probabilités, il ne prend pas non plus toujours la même décision dans une même situation. Les garde-fous doivent donc se trouver dans le code, qui est déterministe : dans la même situation, il fait toujours la même chose.

**Voir le raisonnement.** Pour comprendre les erreurs de LFM3, je pouvais lire son raisonnement en détail et repérer l'endroit où il se perdait. Les grands modèles fermés ne le permettent pas : OpenAI et Anthropic cachent le raisonnement et n'en montrent au mieux qu'un résumé. L'une des raisons est la distillation, qui consiste à entraîner un modèle sur les réponses d'un modèle plus puissant. Le nouveau modèle reproduit ainsi une partie de ses capacités, sans que son créateur ait à refaire tout le travail de recherche et d'entraînement, long et coûteux. En février 2026, Anthropic a accusé trois entreprises chinoises d'avoir procédé ainsi avec Claude {cite}`anthropic_attacks`. Elle explique aussi que résumer le raisonnement rend les réponses de Claude moins utiles pour la distillation {cite}`anthropic_defenses`. OpenAI, de son côté, cite l'avantage face à la concurrence parmi ses raisons {cite}`openai2024o1`. Un résumé aide à comprendre une erreur, mais moins que le raisonnement complet.

Les créateurs de modèles ouverts ont en général moins ce souci, puisque leurs modèles sont faits pour être réutilisés. DeepSeek-R1, par exemple, écrit son raisonnement en entier, et sa licence autorise même à s'en servir pour entraîner d'autres LLM {cite}`deepseek_r1`. C'est, à mes yeux, un avantage du souverain auquel on pense moins : il permet de voir pourquoi le modèle se trompe.

[^labos]: Les labos sont les exercices pratiques du cours vidéo de freeCodeCamp sur les agents IA {cite}`freecodecamp_agents`, que nous avons suivi pendant le séminaire. J'y ai programmé une première boucle d'agent.
