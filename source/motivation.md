# Description du problème et motivation

## Le problème

### La tâche à automatiser

L'agent est un programme qui s'appuie sur un LLM (grand modèle de langage, *large language model*), l'IA qui lit et comprend les notes. L'utilisateur, un étudiant, lui donne tout ce qui doit entrer dans son agenda : une date d'examen, un rendez-vous chez le dentiste, une séance de TM, des devoirs. Il l'écrit sous la forme d'une note rapide, comme il le ferait pour lui-même. Il tape cette note dans le terminal ou, depuis son téléphone, dans la messagerie Telegram ; l'agent lui pose ses questions au même endroit. L'agent a accès à l'agenda personnel de l'utilisateur et à son horaire de cours. Selon la note, il ajoute, modifie ou supprime un événement. En cas de conflit avec un autre événement, il le signale à l'utilisateur et lui propose une modification. Pour éviter une erreur, il demande toujours l'accord de l'utilisateur avant d'écrire dans l'agenda. C'est le but à atteindre : pour l'instant, l'agent travaille sur un agenda de test et un horaire fictif, et proposer un autre créneau viendra avec la planification.

Pour tester l'agent, j'ai écrit une *situation concrète* : la semaine inventée de Noah, un élève de troisième année au collège, du lundi 09.11 au dimanche 15.11.2026. Noah note ses devoirs et ses évaluations sans date précise (« pour vendredi »), si bien que l'agent doit souvent lui demander de quelle date il parle. Pendant cette semaine, il tape onze notes rapides. Le tableau ci-dessous en montre trois ; la liste complète se trouve juste après, dans la section {ref}`onze-notes`.

```{list-table} Trois notes de Noah et ce que l'agent en fait
:header-rows: 1
:widths: 20 23 37 20

* - Noah écrit
  - L'agent comprend
  - Ce qu'il fait (il n'écrit rien sans l'accord de Noah)
  - État
* - « lundi 24, maths éval » (n° 2, lundi 09.11)
  - une évaluation de maths le 24.11, mais le 24.11 est un mardi
  - il demande s'il s'agit bien du mardi 24, puis crée « Évaluation de maths » le mardi 24.11, pendant le cours de maths (de 8 h 15 à 9 h 50)
  - testé le 13.12.2026
* - « devoir de math pour demain » (n° 7, jeudi 12.11)
  - un devoir de maths à rendre le vendredi 13.11, d'une durée inconnue
  - il demande combien de temps il faut, puis propose un créneau libre en fin de journée, par exemple « Devoir de maths » de 16 h à 17 h
  - après la version intermédiaire
* - « livre a lire pour vendredi » (n° 8, jeudi 12.11)
  - une lecture, mais pour le vendredi 13 ou le vendredi 20 ?
  - il demande la date (le 20) et le nombre de pages (120), estime la durée (environ 3 h), puis propose un créneau, par exemple le samedi 14.11 de 14 h à 17 h
  - après la version intermédiaire
```

Parmi ces trois notes, seule la première a déjà été testée. Pour la version intermédiaire, je me concentre en effet sur la base : ajouter, modifier et supprimer des événements, toujours avec l'accord de l'utilisateur. Les deux autres notes demandent de trouver un créneau libre : c'est la planification, qui viendra ensuite. Pour un devoir ou une évaluation, l'agent réservera alors des créneaux de travail ou de révision en fonction de l'horaire et de l'agenda.

**La tâche à automatiser est donc la mise à jour de l'agenda et la planification du travail et des révisions, que je fais à la main plusieurs fois par semaine.**

(onze-notes)=
### Les onze notes de Noah

Le tableau suivant donne les onze notes[^notes-reelles] avec leur numéro, utilisé dans tous les chapitres. Pendant les tests, c'est moi qui joue le rôle de Noah et qui réponds aux questions de l'agent, ou un petit programme qui le fait à ma place. Le moment indiqué est fictif : le programme le donne au LLM comme « maintenant », quel que soit le jour réel du test. C'est par rapport à lui que « demain » ou « ce soir » prennent un sens.

```{list-table} Les onze notes de Noah et leur état au 26.12.2026
:header-rows: 1
:widths: 6 27 37 30

* - N°
  - Moment fictif
  - Note
  - État
* - 1
  - lundi 09.11, 10 h 58
  - « Finir acte 4 »
  - pas encore testée
* - 2
  - lundi 09.11, 12 h 40
  - « lundi 24, maths éval »
  - testée les 13, 18, 21 et 23.12
* - 3
  - mardi 10.11, 9 h 52
  - « maths 3.10, 3.12 »
  - après la version intermédiaire
* - 4
  - mardi 10.11, 12 h 45
  - « faut que je bosse la bio 2h ce soir »
  - après la version intermédiaire
* - 5
  - mercredi 11.11, 19 h 30
  - « le foot de demain c a 19h »
  - testée les 13 et 21.12
* - 6
  - jeudi 12.11, 9 h 52
  - « commentaires composés de français jeudi 27 »
  - testée le 09.12, seulement jusqu'à la question de l'agent
* - 7
  - jeudi 12.11, 12 h 40
  - « devoir de math pour demain »
  - après la version intermédiaire
* - 8
  - jeudi 12.11, 15 h 15
  - « livre a lire pour vendredi »
  - après la version intermédiaire
* - 9
  - samedi 14.11, 10 h
  - « anniv de léo dimanche aprem »
  - testée le 21.12, avec le jeudi 12.11 comme moment fictif
* - 10
  - dimanche 15.11, 11 h
  - « lanniv est annulé »
  - testée les 13, 19 et 21.12
* - 11
  - dimanche 15.11, 20 h
  - « jai quoi demain »
  - pas encore testée
```

Les notes n° 3, 4, 7 et 8 demandent de trouver un créneau libre : elles attendent la planification.

### Pour qui, et le besoin réel

Le premier utilisateur, c'est moi. Quand plusieurs choses arrivent en même temps, je dois m'arrêter quelques minutes pour réfléchir et m'organiser : repenser à tous mes plannings, scolaires ou privés, et les coordonner avec mon agenda. Il y a beaucoup de facteurs à prendre en compte, et c'est fatigant. Comme je dois le faire souvent, tout ce temps finit par compter. L'agent doit fortement réduire ce temps.

Je vois le même besoin chez mes camarades. Noter ses devoirs et ses évaluations n'est pas toujours simple : nous avons l'horaire de cours d'un côté et un agenda pour les devoirs de l'autre. Avec l'agent, il suffit de taper une note rapide pour qu'elle soit enregistrée clairement, et tout se trouve au même endroit, modifications comprises.

Plus largement, les études demandent d'être bien organisé : on a souvent plusieurs évaluations et plusieurs échéances en même temps, et le temps n'est pas infini. Or beaucoup d'étudiants ont du mal à se mettre au travail à temps. Dans une enquête menée auprès de 65 950 étudiants de 97 hautes écoles américaines, 72,3 % disent avoir eu des problèmes de procrastination au cours des douze derniers mois. C'est, avec le stress, l'un des deux problèmes les plus fréquents de l'enquête, et 45,4 % des étudiants disent que la procrastination a nui à leurs résultats {cite}`shatz2026`. Ces chiffres concernent des étudiants américains et reposent sur leurs propres réponses : ils ne valent pas directement pour des gymnasiens suisses, mais ils montrent que le problème est très répandu.

Le même article rappelle que la procrastination peut être réduite : il existe des techniques pratiques, comme découper les travaux complexes en étapes, que les enseignants peuvent utiliser pour aider leurs étudiants à agir à temps {cite}`shatz2026`. La planification de l'agent, prévue après la version intermédiaire, suit le même principe : répartir à l'avance le travail d'un devoir ou d'une évaluation sur plusieurs créneaux. Mon agent n'est pas une recette miracle, mais une aide : un agenda et une planification bien faits permettent de perdre moins de temps, de garder plus de temps libre et de moins subir le stress des études.

Les entreprises pourraient aussi être intéressées par un agent souverain de gestion du temps. D'abord, une entreprise a besoin d'un planning bien organisé, et le temps passé à l'organiser a un coût : c'est du temps qui n'est consacré ni au travail ni aux services offerts aux clients. Ensuite, la souveraineté y joue un rôle important. Les données d'une entreprise, son agenda compris, sont confidentielles, et la confidentialité entre un prestataire et son client est essentielle dans le monde professionnel. Ces données doivent donc être traitées de manière sûre, par un système souverain, hébergé par exemple dans le pays ou par l'entreprise elle-même. Comme on sait où elles sont stockées et quelle loi s'applique, elles sont mieux protégées qu'avec une solution non souveraine.

```{admonition} Trois mots à définir
**Souverain.** Le Conseil fédéral définit la souveraineté numérique de l'État comme sa « capacité de contrôle et d'action » dans l'espace numérique {cite}`conseil_federal2025`. J'applique la même idée à mon agent : il est souverain si son utilisateur garde le contrôle. Il faut pour cela trois conditions :

- les données sont traitées sur sa machine ou chez un hébergeur situé en Suisse ou en Europe ;
- il sait quelle loi s'applique à ces données ;
- il peut changer d'hébergeur en gardant le même LLM.

**Open weight** (« à poids ouverts »). Les poids d'un modèle, c'est-à-dire les nombres réglés pendant son entraînement, sont publiés. On peut donc télécharger le modèle et le faire tourner où l'on veut. En revanche, les données et le code de l'entraînement restent souvent secrets, et la licence peut fixer des limites. LFM3, le petit modèle que j'ai testé, en est un exemple : au-delà de 10 millions de dollars de revenu annuel, une entreprise ne peut pas l'utiliser gratuitement à des fins commerciales {cite}`liquid_licence`.

**Open source.** Pour l'Open Source Initiative, chacun doit pouvoir utiliser, étudier, modifier et partager le modèle. Il faut donc publier les poids, mais aussi le code et une description détaillée des données d'entraînement {cite}`osi_definition`.

Dans le langage courant, « open source » désigne souvent aussi les modèles à poids ouverts. J'emploie le mot dans ce sens large, car ma version souveraine a seulement besoin des poids. Un modèle ouvert ne suffit pourtant pas à la rendre souveraine : il faut encore que les trois conditions soient remplies.
```

### Ce qui existe déjà, et mon angle

Des assistants d'agenda à IA existent déjà, mais ils fonctionnent dans le cloud. **Motion** {cite}`motion` est un outil tout-en-un (tâches, agenda, projets) qui planifie et replanifie automatiquement la journée de l'utilisateur. **Reclaim.ai** {cite}`reclaim` se greffe sur un compte Google Calendar ou Outlook pour réserver du temps aux tâches et aux habitudes, autour des réunions. Le tableau ci-dessous les compare avec mon agent[^sites].

```{list-table} Mon agent comparé à Motion et à Reclaim.ai
:header-rows: 1
:stub-columns: 1
:widths: 13 27 27 33

* - Critère
  - Motion
  - Reclaim.ai
  - Mon agent
* - Pour qui
  - les professionnels et les équipes (tâches, projets)
  - les professionnels, pour le travail et la vie privée
  - les étudiants (devoirs, évaluations, révisions)
* - Données
  - aux États-Unis (Google Cloud)
  - aux États-Unis (Amazon Web Services)
  - agenda sur mon Mac ; LLM d'OpenAI aux États-Unis (données fictives) pour l'instant, puis un modèle open source
* - Contrôle
  - planification automatique, réorganisée plusieurs fois par jour
  - planification automatique, conflits réglés en un clic
  - accord de l'utilisateur avant chaque écriture
* - Langue
  - site en anglais
  - site en anglais
  - français
* - Prix
  - abonnement dès 19 $ par mois, essai gratuit
  - version gratuite limitée, abonnement dès 10 $ par mois
  - à l'usage : entre 0,0005 et 0,001 $ par note avec OpenAI (tests du 13.12.2026)
```

Dans sa version actuelle, l'agent utilise encore l'API d'OpenAI, le service qui permet à un programme d'interroger ses modèles. J'ai choisi de commencer ainsi parce que c'est la manière la plus simple et la plus courante : le modèle est appelé par Internet avec une clé d'API, et toute l'inférence, c'est-à-dire le calcul des réponses, a lieu sur les serveurs d'OpenAI. De plus, les modèles récents d'OpenAI savent en général appeler des outils (*tool calling*) et répondent assez vite, alors que ce n'est le cas que d'une partie des modèles open source. Je n'ai donc pas besoin de passer du temps à chercher le modèle le plus adapté. Je peux ainsi construire une base solide et consacrer mon temps à l'agent lui-même plutôt qu'à l'infrastructure.

Pendant cette phase, j'applique une règle de mon cahier des charges : n'envoyer à OpenAI aucune donnée personnelle[^openai-donnees]. L'agent lit donc un horaire inventé au lieu de mon vrai horaire, et je le teste avec les notes d'une semaine inventée. Quelques-unes de ces notes sont reprises de mon propre agenda, comme « lundi 24, maths éval », mais elles ne disent rien de ma vie privée. Mes données personnelles ne partent donc pas aux États-Unis.

Après la version intermédiaire, je remplacerai OpenAI par un modèle open source, que l'on peut télécharger et faire tourner où l'on veut, contrairement à un modèle fermé comme ceux d'OpenAI. Avec un hébergement qui respecte les conditions données plus haut, ce sera la version souveraine de l'agent. Le fournisseur n'est pas encore choisi ; j'explique où en est ce choix dans la section {ref}`progression`.

### La problématique

Tout ce travail cherche à répondre à la question suivante :

> **Un agent de planification avec un LLM souverain peut-il transformer les notes d'un étudiant en événements, puis proposer des créneaux adaptés à son agenda, et à quel point sa justesse, son temps de réponse et son coût sont-ils comparables à ceux d'un LLM fermé ?**

### Critères de réussite

Pour juger l'agent, j'écris la bonne réponse avant chaque test : elle ne dépend pas de mon avis une fois le résultat connu. Chaque scénario de test contient l'état de départ de l'agenda, la note de l'utilisateur, l'état final attendu et les informations que l'agent doit demander avant d'agir. Les onze notes de la semaine de Noah forment une première partie du jeu de tests ; le jeu complet, d'une cinquantaine de scénarios, reste à construire.

Les valeurs à atteindre ne peuvent pas être fixées à l'avance : ni mon professeur ni moi n'avons d'idée réaliste des scores qu'un tel agent peut obtenir. Je fixe donc dès maintenant *ce que je mesure*, et les valeurs plus tard : les premières mesures avec OpenAI serviront de référence, et la version souveraine sera jugée par rapport à elles.

Une règle ne dépend pas du LLM, car le code la garantit : aucune création, modification ou suppression n'a lieu sans l'accord de l'utilisateur. Le programme bloque l'écriture tant que l'utilisateur n'a pas répondu « o » (pour « oui ») ou appuyé sur le bouton « Oui » dans Telegram, quelle que soit la décision du LLM. La détection des conflits, elle, n'est garantie qu'en partie. L'outil qui vérifie les conflits est du code et trouve de façon fiable les chevauchements d'une même journée (voir ses limites dans le chapitre {doc}`outils`), mais c'est le LLM qui décide de l'appeler, parce que son *prompt*, la consigne écrite que le code lui donne, le lui demande. On pourrait changer le code pour qu'il lance lui-même cette vérification avant chaque écriture. Il faudrait alors tenir compte des chevauchements qui ne sont pas des conflits : une évaluation de maths, par exemple, a lieu pendant le cours de maths lui-même.

Tout le reste dépend du LLM et se mesure sur le jeu de tests :

```{list-table} Ce que je mesure
:header-rows: 1
:widths: 30 70

* - Indicateur
  - Ce qu'il mesure
* - Action correcte
  - l'agent choisit le bon outil (ajouter, modifier, supprimer, consulter)
* - Détails corrects
  - la date, l'heure, la durée et le titre de l'événement
* - Question à bon escient
  - l'agent pose une question quand une information manque ou est ambiguë
* - Information inventée
  - l'agent ajoute quelque chose que l'utilisateur n'a pas dit
* - Temps de réponse
  - le temps écoulé entre la note et la proposition de l'agent
* - Coût
  - le prix des appels à l'API pour tout le jeu de tests, converti en francs
```

Ces mesures serviront à trois comparaisons :

- l'agent face à un système à règles simples, qui ne reconnaît que quelques formulations fixes : l'agent doit faire nettement mieux sur les formulations variées et les dates relatives (« mardi prochain », « dans deux semaines ») ;
- la version avec OpenAI face à la version souveraine, sur les mêmes scénarios : justesse (les quatre premiers indicateurs), temps de réponse et coût. C'est la comparaison centrale de ce travail, car elle répond à la problématique : ce que la souveraineté coûte, ou ne coûte pas ;
- si une saisie vocale est ajoutée, la même note écrite puis dite à voix haute, pour mesurer les erreurs de transcription sur les dates, les heures et les noms.

(souverainete)=

### Souveraineté et risques

Dans mon projet, la souveraineté porte d'abord sur le LLM, parce que c'est la partie la plus difficile à remplacer. Pour une messagerie ou un agenda, il existe des équivalents open source qui font le même travail. Pour un LLM, un modèle open source n'est pas forcément aussi bon qu'un modèle fermé : c'est justement ce que mon travail mesure. Concrètement, la version souveraine utilisera un modèle open source, dont le fournisseur n'est pas encore choisi, et tout ce qui peut tourner sur mon Mac y reste. Le tableau ci-dessous montre où tourne chaque partie de l'agent et ce qu'elle envoie au LLM.

```{list-table} Où tourne chaque partie de l'agent
:header-rows: 1
:widths: 24 40 36

* - Partie
  - Où elle tourne
  - Ce qu'elle envoie au LLM
* - La saisie des notes
  - le terminal, sur mon Mac, ou Telegram : le message passe par ses serveurs, puis le programme qui tourne sur mon Mac le récupère
  - le texte de la note
* - L'agenda
  - Radicale, sur mon Mac
  - les événements que l'agent lit
* - L'horaire de cours
  - un fichier, sur mon Mac
  - les cours du jour demandé
* - Le LLM
  - OpenAI, aux États-Unis, pour l'instant ; après la version intermédiaire, un modèle open source (fournisseur pas encore choisi)
  - –
```

Tant que le LLM tourne aux États-Unis, tout ce que l'agent lui envoie quitte donc la Suisse. C'est pourquoi, avec OpenAI, l'agent ne travaille que sur des données fictives ou sans information privée : un agenda de test, un horaire inventé et les notes de Noah, dont quelques-unes sont reprises de mon agenda. Avec la version souveraine, l'agent pourra travailler sur mes vraies données, si les trois conditions données dans la définition de « souverain » sont remplies. Telegram ne les remplit pas : la question de la messagerie se posera donc de nouveau à ce moment-là.

Le tableau suivant reprend les risques de sécurité et de confidentialité de mon cahier des charges et y ajoute ceux de Telegram, avec la parade prévue pour chacun et son état actuel.

```{list-table} Risques et parades
:header-rows: 1
:widths: 30 52 18

* - Risque
  - Parade
  - État
* - Modification accidentelle de l'agenda
  - le code demande toujours l'accord avant d'écrire, en affichant le titre, la date et l'heure de l'événement ; l'étudiant doit lire cette demande, car il peut accepter une erreur (voir le chapitre {doc}`choix`)
  - en place
* - Le LLM se trompe de date (« jeudi prochain » mal compris)
  - le programme donne au LLM un calendrier du jour et des 14 jours suivants, et calcule la date qui correspond à un jour (« le 24 », « le 22 janvier ») ou à une durée (« dans trois semaines ») ; l'accord est demandé avec la date affichée
  - en partie
* - Données personnelles envoyées à un cloud américain
  - uniquement des données fictives ou sans information privée avec OpenAI ; les vraies données seulement avec la version souveraine, après la version intermédiaire
  - en place
* - Vrai agenda ou vrai horaire publié par erreur sur GitHub
  - les données de l'agenda (dossier de Radicale) et le fichier de mon vrai horaire (dossier Téléchargements) sont stockés hors du dépôt. Le dépôt est privé, mais un de mes documents, la situation concrète, contient la grille d'une de mes semaines de cours
  - en partie
* - Fuite de la clé d'API ou du *token* du bot Telegram
  - les deux sont lus dans des variables d'environnement ; sur mon Mac, ils sont rangés dans le trousseau de macOS ; ils ne sont jamais écrits dans le code ni dans le dépôt
  - en place
* - Un inconnu écrit au bot Telegram
  - l'agent ignore tout message qui ne vient pas de ma conversation (filtre sur le `chat_id`, l'identifiant de cette conversation), avant tout appel au LLM ; le bot ne peut pas être ajouté à un groupe
  - en place
* - Notes lisibles par Telegram : une conversation avec un bot n'est pas chiffrée de bout en bout, contrairement aux « échanges secrets » entre deux personnes {cite}`telegram_faq`
  - uniquement des notes fictives ou sans information privée pour l'instant ; Telegram peut être remplacé par une autre messagerie sans toucher au reste de l'agent
  - accepté pour la version intermédiaire
* - Ancienne réponse prise pour un accord, après une coupure d'Internet
  - l'agent n'accepte que les réponses à la question en cours ; les autres sont ignorées
  - en place
* - Note perdue parce que le Mac est éteint ou l'agent arrêté
  - Telegram garde les messages non lus pendant 24 heures {cite}`telegram_bot_api`, et l'agent traite la première note au lancement suivant ; s'il y en a d'autres, il les signale et il faut les renvoyer. Au-delà de 24 heures, la note est perdue pour l'agent. Un petit serveur toujours allumé réglerait le problème, plus tard
  - en partie
* - Vol ou perte du Mac
  - disque chiffré avec FileVault, intégré à macOS
  - en place
```


(progression)=
## Progression du TM

Mon cahier des charges découpe le travail en paliers. Chacun ajoute une capacité à l'agent, et l'agent fonctionne à la fin de chaque palier : d'abord le faire marcher, puis enrichir ses entrées, planifier, le rendre souverain et, si le temps le permet, le rendre plus autonome et l'étendre. Pour la version intermédiaire, je me limite aux paliers 1 et 2.

```{list-table} Les paliers du TM et leur état au 28.12.2026
:header-rows: 1
:widths: 22 46 32

* - Palier
  - Ce qu'il ajoute
  - État
* - 1\. Agenda géré à partir de notes écrites
  - l'agent consulte l'agenda et, avec l'accord de l'utilisateur, ajoute, modifie ou supprime un événement ; il signale les conflits
  - fonctionne dans le terminal et sur Telegram, avec un horaire de cours fictif ; conflits simples testés les 23 et 28.12.2026
* - 2\. Nouvelles sources
  - l'agent lit les notes prises sur le téléphone (l'horaire de cours, prévu ici, a été avancé au palier 1)
  - fonctionne avec un bot Telegram, l'agent tournant sur mon Mac
* - 3\. Planification
  - l'agent propose des créneaux de révision à partir des devoirs et des évaluations
  - après la version intermédiaire
* - 4\. Passage à un modèle souverain
  - le même agent avec un modèle open source, comparé à la version avec OpenAI
  - après la version intermédiaire
* - 5\. Autonomie réglée
  - les actions autorisées à l'avance se font sans demander l'accord
  - si le temps le permet
* - 6\. Extensions
  - par exemple la saisie vocale ou les trajets en train
  - si le temps le permet
```

Le 13.12.2026, l'agent a traité correctement les notes n° 2, 5 et 10 de Noah, et j'ai vérifié le résultat dans l'agenda. Pour la note n° 2, « lundi 24, maths éval », il a fallu deux essais : au premier, l'agent a pris le cours de maths pour un conflit et n'a pas créé l'évaluation ; j'ai alors ajouté une règle à son *prompt*. Le 18.12.2026, j'ai refait cette même note depuis mon téléphone, et l'agent a créé l'évaluation, mais il m'a fait confirmer deux fois (voir le chapitre {doc}`outils`).

Depuis le cahier des charges d'octobre, plusieurs choix ont changé ou ont été faits. Chacun concerne un palier précis :

- **Palier 1, l'agenda.** Le cahier des charges laissait ce choix ouvert. J'ai pris Radicale, un petit serveur d'agenda gratuit qui tourne sur mon Mac. Il utilise CalDAV, le standard des agendas, tout comme l'agenda d'Infomaniak, une piste que mon professeur a approuvée le 12.11.2026 et qui me permettrait de consulter aussi mon agenda sur mon téléphone. Passer de l'un à l'autre demanderait surtout de changer l'adresse et le mot de passe, et d'adapter l'outil `list_events` aux événements d'une journée entière.
- **Palier 1, la saisie.** J'ai commencé par le terminal, le plus simple. Je prévoyais ensuite une petite fenêtre de discussion ; la conversation avec le bot Telegram la remplace. Depuis le 23.12.2026, une page web affiche aussi l'agenda en direct sur mon Mac, sans permettre de le modifier (voir la section {ref}`agenda-en-direct`). Une page web pour écrire à l'agent reste une amélioration possible après la version intermédiaire.
- **Du palier 2 au palier 1, l'horaire.** L'horaire de cours était prévu au palier 2. Je l'ai avancé au palier 1, pour que l'agent connaisse les heures de cours dès le départ et signale un événement placé pendant un cours.
- **Palier 2, les notes du téléphone.** Le cahier des charges citait Notion ; j'ai choisi Telegram le 18.12.2026, une idée que mon professeur avait proposée le 12.11.2026, parce que l'agent peut aussi m'y poser ses questions et me demander mon accord, directement sur le téléphone (voir le chapitre {doc}`outils`). Telegram n'est pas suisse, et les notes passent par ses serveurs. Je l'accepte pour la version intermédiaire, parce que ces notes ne contiennent aucune information privée. Avant d'utiliser mes vraies données, il faudra décider si je garde ce canal ; le remplacer ne changerait que la partie qui reçoit les notes et envoie les questions (voir la section {ref}`souverainete`).
- **Palier 4, l'endroit où tourne le modèle.** Le cahier des charges prévoyait l'API d'un hébergeur suisse, parce que je pensais que mon Mac, avec 8 Go de mémoire, ne pouvait pas faire tourner un LLM. Le 29.10.2026, mon professeur m'a conseillé d'essayer un très petit modèle, LFM3. Je l'ai testé en novembre sur mon Mac avec cinq notes de Noah, chaque réponse valant 2 points : il tourne, mais, dans le meilleur des quatre réglages essayés, il n'a obtenu que 6 points sur 10 et a réfléchi[^reflexion] environ 21 secondes par note. Ses erreurs sur les dates m'ont aussi montré qu'il valait mieux les faire calculer par le programme. Le fournisseur n'est pas encore choisi : mon professeur compare plusieurs solutions, et le choix se fera au début du palier 4. Dans tous les cas, ce sera un modèle open source.

## Motivation

Premièrement, l'idée m'est venue à la rentrée : je n'avais pas d'agenda et je devais en trouver un qui me convienne dans le format, donc j'ai pris un agenda basique. Mais le souci, c'est que je me suis rendu compte que c'était pénible de noter et parfois de s'organiser pour les devoirs, les révisions, etc. Actuellement, je n'ai pas d'outil adapté à mon besoin. Il existe bien des formules, le plus souvent payantes, mais avec elles, mes données ne sont plus en ma possession, puisqu'elles sont stockées aux États-Unis. De plus, il leur manque tout l'aspect personnel d'un agenda intelligent pensé pour un étudiant. C'est de là que vient cette idée. 

Cet agent m'intéresse particulièrement par son utilité : avoir un emploi du temps bien structuré. De plus, le côté souverain me permettra de comparer les deux mondes de l'IA actuelle : d'un côté l'open source et de l'autre les fournisseurs fermés. D'un point de vue technique aussi, j'ai envie de comprendre les mécanismes derrière le *tool calling*, la boucle agentique et la gestion de la mémoire ; ce projet me permettra de réellement les aborder, les utiliser ou encore les tester. 

Je pense aussi que la souveraineté est nécessaire dans ce sujet, car un planning est personnel : ce qu'il contient relève de la sphère privée de chacun, comme les rendez-vous médicaux. La souveraineté permet de garder ses données en Suisse, sur sa machine ou chez un hébergeur suisse, plutôt que sur des serveurs américains où une fuite est possible {cite}`openai2023outage`, et de savoir quelle loi s'applique à leur conservation.

Enfin, il faut parler du coût d'un abonnement chez un fournisseur de LLM comme Anthropic ou OpenAI. Ce coût est encore abordable aujourd'hui, mais nous ne sommes pas à l'abri d'une hausse brutale des prix. La raison est que faire tourner les LLM, ce qu'on appelle l'inférence, coûte très cher : Sam Altman, le directeur d'OpenAI, a reconnu que l'entreprise perdait de l'argent sur son abonnement le plus cher, à 200 dollars par mois, parce que les utilisateurs s'en servaient plus que prévu {cite}`techcrunch2025pro`. OpenAI dépense en effet plus qu'elle ne gagne : elle s'attendait à perdre environ 5 milliards de dollars en 2024 et, d'après des documents internes révélés par le *New York Times*, prévoyait de faire passer son abonnement ChatGPT Plus de 20 à 44 dollars par mois d'ici 2029 {cite}`techcrunch2024prix`. Il est donc normal de se méfier d'une augmentation du prix de leurs abonnements, qui servirait à réduire leurs pertes. C'est pourquoi une solution souveraine, avec un modèle open source, est primordiale : on ne dépend plus d'un seul fournisseur, car le même modèle peut tourner chez un autre hébergeur ou, si l'ordinateur le permet, sur sa propre machine.

[^notes-reelles]: Les notes n° 1, 2, 3 et 6 viennent de mon propre agenda. Dans les notes n° 2 et 6, j'ai faussé le jour exprès, pour voir si l'agent le remarque.

[^sites]: J'ai consulté les sites de Motion et de Reclaim.ai le 16.12.2026. Les prix peuvent avoir changé depuis.

[^openai-donnees]: OpenAI indique ne pas entraîner ses modèles avec les données envoyées à son API, mais elle conserve en général les échanges jusqu'à 30 jours pour repérer les abus {cite}`openai_donnees`.

[^reflexion]: Certains LLM écrivent d'abord un raisonnement, étape par étape, avant de donner leur réponse. C'est ce que j'appelle la réflexion (*reasoning*) dans ce travail. Elle prend du temps et se paie en *tokens*.
