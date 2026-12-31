# Les outils de l'agent

Mon agent dispose de sept outils. Le LLM (grand modèle de langage, *large language model*) lit la note de
l'étudiant, comprend ce
qu'elle demande et choisit l'outil à appeler. Le code de l'outil fait alors le
travail concret (calculer une date, lire l'horaire ou l'agenda, écrire dans
l'agenda), puis renvoie le résultat au LLM. Ce chapitre présente
d'abord les technologies sur lesquelles reposent les outils, puis documente
chaque outil, et explique enfin comment installer et lancer l'agent. La boucle
complète de l'agent (il appelle le LLM, lance l'outil demandé, puis recommence)
est décrite dans le chapitre {doc}`architecture`. Le choix de ces technologies et le
partage du travail entre le LLM et le code sont justifiés dans le chapitre
{doc}`choix`.

## Fonctionnement des outils

```{figure} figures/outils-vue-ensemble.*
:name: fig-outils-vue-ensemble
:width: 100%

Vue d'ensemble : l'étudiant, le code de l'agent, le LLM, les sept outils et
les données qu'ils utilisent. Le schéma montre l'agent dans le terminal ; avec
Telegram, seule change la façon de parler à l'étudiant.
```

```{tabularcolumns} \Y{0.24}\Y{0.38}\Y{0.20}\Y{0.18}
```

| Outil             | Ce qu'il fait                                                 | Données utilisées          | Modifie l'agenda ? |
| ----------------- | ------------------------------------------------------------- | -------------------------- | ------------------ |
| `resolve_date`    | Trouve la date exacte d'un jour (« le 27 », « le 22 janvier ») ou la date obtenue après une durée (« dans trois semaines ») | aucune (calcul)            | non                |
| `get_timetable`   | Donne les cours d'un jour                                     | horaire `.ics`             | non                |
| `list_events`     | Donne les événements entre deux moments                       | Radicale                   | non                |
| `check_conflicts` | Donne les cours et les événements qui chevauchent un créneau  | horaire `.ics` et Radicale | non                |
| `create_event`    | Ajoute un événement                                           | Radicale                   | oui, après accord  |
| `update_event`    | Modifie un événement                                          | Radicale                   | oui, après accord  |
| `delete_event`    | Supprime un événement                                         | Radicale                   | oui, après accord  |

### L'API d'OpenAI et l'appel d'outils

Pour cette première version, le LLM de l'agent est `gpt-6-luna`, un modèle
d'OpenAI que le code interroge par Internet, grâce à l'API d'OpenAI et à sa
bibliothèque Python `openai`. Un LLM ne fait que produire du texte : il ne peut
ni lire un agenda ni y écrire. C'est l'appel d'outils (*tool calling*, aussi
appelé *function calling* {cite}`openai_function_calling`) qui lui permet
d'agir, en quatre étapes :

1. Le code envoie au LLM la note de l'étudiant, une consigne générale (le
   *prompt* système, qui donne aussi la date et l'heure de la note, avec un
   calendrier des 14 jours suivants) et la
   description de chaque outil : son nom, ce qu'il fait et les paramètres qu'il
   attend. Ces descriptions se trouvent dans le fichier
   `code/agent/descriptions.py` ; le LLM ne voit jamais le code des outils.
2. Au lieu de répondre par du texte, le LLM peut demander un outil. Il renvoie
   alors le nom de l'outil et ses arguments au format JSON[^json], par exemple
   `resolve_date` avec `{"numero": 27}`.
3. Le code de l'agent lance la fonction Python qui correspond, puis renvoie son
   résultat au LLM, par exemple `{"date": "2026-11-27", "jour": "vendredi"}`.
4. Avec ce résultat, le LLM demande un autre outil ou répond à l'étudiant, par
   exemple pour lui poser une question. L'étudiant peut alors lui répondre, dans
   le terminal ou sur Telegram ; la réponse « fin » termine la
   conversation. Après douze appels au LLM, le code arrête l'agent dans tous
   les cas.

Le LLM décide donc **quel** outil utiliser et avec quels arguments, mais c'est
toujours le code qui l'exécute. Les descriptions sont dans un fichier à part
pour que la future version souveraine de l'agent puisse partir des mêmes, quitte à les
adapter au nouveau modèle.

La clé de l'API, qui identifie mon compte OpenAI et sert à facturer les appels,
est lue dans la variable d'environnement `OPENAI_API_KEY` : une valeur que le
terminal garde en mémoire et transmet aux programmes qu'il lance. Ce moyen existe
sur tous les systèmes : le même code est donc prévu pour macOS, Linux et Windows
(avec WSL, son sous-système Linux). Sur
mon Mac, la clé est rangée dans le trousseau de macOS, et le Terminal la place
dans cette variable à son ouverture. Elle n'apparaît ni dans le code ni dans le
dépôt GitHub.

Les descriptions des sept outils sont renvoyées au LLM à chaque appel, avec
toute la conversation (le *prompt* système, la note, les appels d'outils et leurs
résultats), ce qui alourdit chaque requête. Lors de mes tests du 12.12.2026, une note demandait environ
6 600 *tokens* (les morceaux de texte que traite un LLM) en entrée et 165 en
sortie. Au tarif de `gpt-6-luna` relevé le 09.12.2026 (0,10 dollar par million de *tokens* en entrée, 0,50 dollar en sortie) {cite}`openai_tarifs`, une note a coûté entre 0,0005 et
0,001 dollar[^cout] lors de mes tests du 13.12.2026, selon le nombre d'appels au LLM.

### Radicale et CalDAV

L'agenda de l'agent est un calendrier CalDAV. CalDAV {cite}`rfc4791` est un
standard ouvert qui étend WebDAV, lui-même une extension du protocole du Web
(HTTP), pour lire, créer, modifier et supprimer à distance les événements d'un
calendrier. De nombreuses
applications d'agenda le comprennent, comme l'application Calendrier de macOS
ou l'agenda d'Infomaniak.

Radicale {cite}`radicale` est un petit serveur CalDAV gratuit et libre, écrit
en Python, qui range ses données dans de simples fichiers, sans base de
données. Il tourne sur mon ordinateur, et sa configuration
(`code/radicale/config`) tient en trois réglages :

- il n'accepte que les connexions qui viennent de l'ordinateur lui-même
  (`localhost`, port 5232) ;
- il ne demande pas de mot de passe : tout programme qui tourne sur
  l'ordinateur peut donc lire et modifier les calendriers, ce qui reste
  acceptable pour des calendriers de test ;
- il range les calendriers hors du dépôt, dans le dossier
  `~/.local/share/radicale-tm/collections`.

L'agent utilise le calendrier « Agenda TM », un calendrier de test créé le
25.11.2026 pour mon travail, et non mon agenda personnel. Les outils d'agenda y
accèdent avec la bibliothèque Python `caldav`. Les événements que lisent les
outils sont envoyés à OpenAI, comme tous les résultats des outils, mais il ne
s'agit que d'événements de test. Comme CalDAV est un standard, passer plus
tard de Radicale à un autre agenda CalDAV, comme celui d'Infomaniak, demanderait
surtout de changer la connexion au calendrier, au début de `code/outils/agenda.py`
(l'adresse et les identifiants, avec un vrai mot de passe à ranger en sécurité). Il
faudrait aussi adapter `list_events` aux événements d'une journée entière, qu'un
vrai agenda contient (voir ses limites plus bas).

### L'horaire au format iCalendar

L'horaire des cours est un fichier `.ics`, au format iCalendar
{cite}`rfc5545`, le format standard d'échange des calendriers ; c'est aussi
celui que CalDAV transporte. Chaque cours y est un événement (`VEVENT`) avec un
début (`DTSTART`), une fin (`DTEND`) et un titre (`SUMMARY`) :

```text
BEGIN:VEVENT
UID:fictif-0@tm
DTSTAMP:20261201T000000Z
DTSTART:20261123T071500Z
DTEND:20261123T085000Z
SUMMARY:Maths
END:VEVENT
```

Les heures sont écrites en temps universel (le `Z` final) : `T071500Z` signifie 7 h 15 en temps universel,
soit 8 h 15 en Suisse en hiver. L'outil `get_timetable` lit le fichier avec la
bibliothèque Python `icalendar` et convertit les heures en heure suisse.

Mon vrai horaire vient de l'abonnement iCalendar du site `csud-horaires.ch` : je le télécharge à la main dans un fichier `.ics`. Pourtant, l'agent ne le
lit pas : comme le LLM reçoit les résultats des outils, mon vrai horaire
serait envoyé sur les serveurs d'OpenAI. L'agent lit donc un
horaire fictif, `code/agent/horaire-fictif.ics`, inventé pour les tests
(semaine du 23 au 27.11.2026). Quand je teste les fonctions `get_timetable`
et `check_conflicts` moi-même, directement en Python, sans LLM, elles lisent mon vrai
horaire : rien ne quitte alors mon ordinateur. Quand c'est l'agent qui les
appelle, il leur donne l'horaire fictif.

### La confirmation avant chaque écriture

Trois outils écrivent dans l'agenda : `create_event`, `update_event` et
`delete_event`. Avant d'exécuter l'un d'eux, le code affiche ce que l'agent veut
faire et attend la réponse de l'étudiant, par exemple dans le terminal :

```text
>>> L'agent veut CRÉER « Évaluation de maths » le mardi 24.11, de 8 h 15 à 9 h 50.
>>> D'accord ?
Toi (o = Oui, n = Non) :
```

Ici, les signes `>>>` font partie du message affiché par mon programme ; ils
n'indiquent pas une ligne à taper.

Sur Telegram, la même question s'affiche avec deux boutons, « Oui » et « Non ».

Pour une modification ou une suppression, le message donne le titre de
l'événement, sa date et son heure, et non son identifiant, qui ne dirait rien à
l'étudiant ; pour une modification, il ajoute ce qui change. Toute réponse autre
que `o` est un refus, même « oui » : rien
n'est écrit, et le
LLM reçoit le message « Refusé par l'étudiant : rien n'a été écrit dans
l'agenda. »

Ce contrôle par l'humain (*human in the loop*) se trouve dans le code, dans la
fonction `lancer_outil` du fichier `agent.py`, et pas seulement dans le *prompt* système : même
si le LLM ignorait la consigne, aucune écriture ne passerait sans l'accord de
l'étudiant. Les quatre autres outils ne demandent pas d'accord, car ils
n'écrivent rien dans l'agenda.

Mon premier test depuis le téléphone, le 18.12.2026, montre pourquoi une
consigne ne suffit pas. Pour la note « lundi 24, maths éval » (la note n° 2 de la
situation concrète, présentée plus bas), l'agent m'a fait confirmer deux fois
la même évaluation. Le *prompt* système demande pourtant au LLM d'appeler
directement l'outil d'écriture, sans demander la permission, puisque le code
s'en charge. Cette fois-là, au lieu d'appeler `create_event`, le LLM a d'abord
écrit une question ; après ma réponse, il a appelé l'outil, et le code a demandé
l'accord à son tour. Au deuxième essai, avec la même note, une seule
confirmation a suffi. Un LLM ne suit donc pas toujours son *prompt*. Ici,
l'écart était sans gravité : une question de trop. L'écart inverse, écrire sans
rien demander, serait plus grave, et c'est celui que le code empêche.

### Les notes du téléphone : Telegram

Dans le terminal, il faut être devant l'ordinateur pour donner une note à
l'agent. Avec Telegram, une application de messagerie, je la lui écris depuis mon
téléphone, là où je pense à noter quelque chose. L'agent y a son propre compte,
un *bot* : un compte piloté par un programme et non par une personne. Je lui
écris comme à n'importe quel contact.

L'agent lui-même ne tourne pas sur le téléphone, mais toujours sur mon Mac, avec
le programme `code/agent/telegram.py`. Entre les deux, les serveurs de Telegram
servent de boîte aux lettres : le téléphone y dépose le message, et le programme
vient le chercher. Il utilise pour cela l'API de Telegram
{cite}`telegram_bot_api`, avec la bibliothèque Python `requests`. Voici le trajet
d'une note :

1. **J'envoie la note au bot.** Telegram la garde sur ses serveurs jusqu'à ce que
   le programme la demande.
2. **Le programme la récupère** avec la commande `getUpdates`, qui veut dire
   « y a-t-il du nouveau ? ». S'il n'y a rien, Telegram ne répond pas tout de
   suite : il attend jusqu'à 30 secondes qu'un message arrive, puis le programme
   repose la question. Cette méthode (*long polling*) permet de recevoir un
   message presque aussitôt, sans interroger Telegram en permanence.
3. **Le programme note qu'il l'a lue.** Chaque nouveauté porte un numéro. À la
   demande suivante, le programme donne le numéro qui suit le dernier reçu (le
   paramètre `offset`) : Telegram sait ainsi que tout ce qui précède est lu. Sans
   cela, il renverrait toujours les mêmes messages.
4. **Le programme vérifie qui écrit.** N'importe qui peut trouver un bot et lui
   envoyer un message. Or chaque conversation a un identifiant, le `chat_id`. Si
   ce n'est pas le mien, le message est ignoré, avant tout appel au LLM.
5. **La note entre dans la boucle de l'agent**, la même que dans le terminal : le
   LLM la lit et demande des outils, que le code exécute sur mon Mac.
6. **Les questions de l'agent font le chemin inverse.** Le programme les envoie
   avec la commande `sendMessage`, puis attend ma réponse avec `getUpdates`, comme
   pour une note.

Pour passer du terminal à Telegram, la boucle de l'agent n'a presque pas changé.
Chaque fois que l'agent doit parler à l'étudiant, il appelle une fonction,
`demander(texte, boutons)`, qui montre un texte et renvoie la réponse. Il en
existe deux versions : celle du terminal, dans `agent.py`, utilisée par défaut,
et celle de Telegram, dans `telegram.py`. La boucle reçoit l'une ou l'autre au
lancement et ne sait pas laquelle elle utilise. Remplacer Telegram par une autre
messagerie demanderait donc d'écrire une troisième version de `demander` et la
réception des notes, sans toucher au LLM ni aux outils.

Les boutons évitent de taper les réponses les plus courantes : « Oui » et « Non »
pour un accord, « Terminer » pour finir la conversation. Chaque bouton a un texte,
que je vois, et une valeur, que le programme reçoit : « Oui » envoie `o`, exactement
ce que je taperais dans le terminal. La règle de l'accord reste donc la même :
seul `o` accepte, et tout autre message tapé à la place est un refus.

Une réponse ne vaut que pour la question à laquelle elle répond. Le programme
ignore donc un appui sur le bouton d'une ancienne question, ainsi qu'un message
envoyé avant la question en cours ; dans ce second cas, il me le signale. J'ai
ajouté cette règle après un test du 19.12.2026. Pendant une coupure d'Internet sur
le Mac, j'avais appuyé plusieurs fois sur « Oui » et envoyé plusieurs messages.
Telegram les a gardés, puis les a tous donnés au retour du réseau, et le programme
les a pris pour des réponses aux questions suivantes, jusqu'à ce que la limite de douze
appels arrête l'agent. Un dernier « oui » est même devenu une nouvelle note, et le LLM en a
tiré un « Test de maths » que personne n'avait demandé. Rien n'a été écrit, faute d'accord.
Mais un ancien appui sur « Oui » aurait pu accepter une écriture que je n'avais pas encore vue.

(agenda-en-direct)=
### L'agenda en direct dans le navigateur

L'agent dit ce qu'il a fait, mais il ne le montre pas : pour vérifier une écriture, il
fallait ouvrir l'agenda à part. Depuis le 23.12.2026, une page web affiche la semaine
sous forme de grille, comme Outlook ou l'application Calendrier de macOS, et se met à
jour toute seule (voir la [capture d'écran](#fig-agenda-en-direct)). J'envoie une note depuis mon téléphone, je donne mon accord, et
l'événement apparaît à l'écran environ deux secondes plus tard. La page sert donc à contrôler le
travail de l'agent et à le montrer pendant une démonstration.

```{figure} figures/agenda-en-direct.png
:name: fig-agenda-en-direct
:width: 100%

La page pendant la semaine de l'horaire fictif. En violet, les cours ; en bleu clair, un
événement déjà présent dans « Agenda TM » ; en bleu vif, l'événement qui vient d'être
ajouté, annoncé aussi dans la pastille noire en haut de la page.
```

Cette page n'est pas un huitième outil : le LLM ignore qu'elle existe, et le code de
l'agent n'a pas changé. C'est un programme séparé, dans le dossier `code/agenda-web/`,
qui tient en deux fichiers. Le fichier `serveur.py`, en Python, lit les données ; le
fichier `semaine.html` contient la page que le navigateur affiche. Voici le trajet d'un
événement, de l'agent jusqu'à l'écran :

1. **L'agent écrit dans Radicale**, après mon accord, avec `create_event`,
   `update_event` ou `delete_event`.
2. **La page demande les événements** au programme `serveur.py`, puis recommence deux
   secondes après chaque réponse.
3. **Le programme lit l'agenda** avec `list_events`, la même fonction que celle de
   l'agent, et renvoie la liste à la page au format JSON. Il lit aussi les cours de
   l'horaire fictif, avec `get_timetable`.
4. **La page compare cette liste à la précédente**, grâce à l'uid, l'identifiant unique de
   chaque événement. Un nouvel uid est un ajout, un uid disparu est une suppression, et un
   même uid avec un autre titre ou une autre heure est une modification.
5. **La page montre la différence.** L'événement ajouté ou modifié reste en bleu vif
   pendant huit secondes, et la pastille noire décrit le dernier changement. Un clic sur
   la pastille ouvre la semaine concernée.

Interroger l'agenda toutes les deux secondes est la solution la plus simple : ni l'agent
ni Radicale n'ont besoin de prévenir la page. Elle convient ici, car tout se passe sur le
même ordinateur et l'agenda de test contient peu d'événements.

Trois choix limitent volontairement ce que fait la page :

- **Elle ne fait que lire.** Aucun bouton ne permet de modifier l'agenda : toute écriture
  passe par l'agent et par mon accord.
- **Elle reste sur mon Mac.** Le programme n'accepte que les connexions qui viennent de
  l'ordinateur lui-même, comme Radicale. La page n'envoie rien à OpenAI et ne coûte donc
  aucun *token*.
- **Elle ne demande aucune installation supplémentaire.** Le serveur utilise le module
  `http.server`, fourni avec Python.

## Documentation des outils

Chaque outil est une fonction Python du dossier `code/outils/`. Le LLM n'en
voit que la description (`code/agent/descriptions.py`) : il donne les
paramètres, et le code de l'agent appelle la fonction. Les fiches ci-dessous
suivent toutes le même modèle : rôle, paramètres, résultat, limites et exemple.

Quelques règles valent pour tous les outils :

- **Les moments** (une date et une heure) sont écrits par le LLM en heure
  suisse, au format `AAAA-MM-JJTHH:MM`, par exemple `2026-11-24T08:15`. Le code
  leur ajoute le fuseau horaire de la Suisse avant d'appeler l'outil.
- **Le résultat** est renvoyé au LLM au format JSON.
- **En cas d'erreur** (un numéro de jour impossible, un événement introuvable…),
  l'agent ne s'arrête pas : le LLM reçoit le texte « Erreur : » suivi du message
  d'erreur, et peut corriger son appel.
- **L'uid** est l'identifiant unique que chaque événement de l'agenda reçoit à
  sa création, par exemple `bbaeec2b-6c23-4804-b4e0-1893a8ec8bf0`. Il sert à
  retrouver un événement pour le modifier ou le supprimer.

Les exemples viennent de la *situation concrète* que j'ai écrite pour tester
l'agent : la semaine inventée de Noah, un élève de troisième année au collège,
du lundi 09.11 au dimanche 15.11.2026. Ses onze notes, leur numéro et la date de leurs
tests se trouvent dans la section {ref}`onze-notes`. Certaines viennent de mon propre
agenda ; les autres sont inventées pour tester d'autres cas, comme une modification ou une
suppression.

Les appels sont reconstitués à partir du code et de mon journal de travail, et
les uid sont raccourcis (`…`). Ils sont écrits comme dans l'interpréteur Python :
`>>>` précède ce que l'on tape, `...` en début de ligne annonce la suite d'un appel
trop long, et le résultat vient en dessous. Ce sont donc les appels que fait le code, et non le texte écrit par
le LLM. Le code y ajoute ce que le LLM ne donne pas : la date de la note et
`HORAIRE_FICTIF`, le fichier de l'horaire fictif. La fonction `moment` transforme un
moment écrit par le LLM en une date et une heure que Python comprend.

Les notes sont citées telles que l'étudiant les a tapées, fautes comprises
(« lanniv » pour « l'anniv », « c a » pour « c'est à ») : on note vite, sans
se relire, et l'agent doit comprendre quand même.

### `resolve_date`

**Rôle.** Trouver la date exacte d'un jour donné par son numéro, avec ou sans
mois (« le 24 », « le 22 janvier »), ou par une durée (« dans trois semaines »).
Le LLM n'a ainsi pas à calculer lui-même la date.

**Paramètres donnés par le LLM.** Soit `numero`, avec ou sans `mois`, soit
`dans_jours`.

- `numero` (nombre entier de 1 à 31) : le numéro du jour dans le mois.
- `mois` (nombre entier de 1 à 12, facultatif) : le mois, si la note le nomme.
- `dans_jours` (nombre entier) : la durée à partir d'aujourd'hui, en jours.

La date du jour n'est pas donnée par le LLM : c'est le code qui fournit la date
où la note a été écrite.

**Résultat.** Le prochain jour qui convient, aujourd'hui compris, avec
son jour de la semaine : `{"date": "AAAA-MM-JJ", "jour": "mardi"}`. Sans mois, si ce numéro est déjà passé dans le mois en cours, l'outil cherche dans le
mois suivant ; il saute les mois qui n'ont pas ce numéro (novembre n'a pas
de 31). Avec un mois, si ce jour est déjà passé cette année, il prend l'année suivante.

**Limites.**

- L'outil ne comprend pas les jours de la semaine. Pour « ce soir », « demain »,
  « dimanche » ou « lundi pro » (« lundi prochain »), le LLM lit la date dans le
  calendrier que le code écrit dans le *prompt* système : le jour de la note et les 14
  jours suivants.
- Il ne connaît pas l'année : une date écrite avec son année n'est pas prévue.
- Un numéro ou un mois impossible provoque une erreur, comme un jour qui n'existe pas
  (« le 31 avril »).

Le mois, la durée et le calendrier ont été ajoutés le 21.12.2026, après des erreurs
décrites dans le chapitre {doc}`choix`.

**Exemple : note n° 2** (« lundi 24, maths éval », écrite le lundi 09.11 à
12 h 40).

```python
>>> resolve_date(24, date(2026, 11, 9))
{'date': '2026-11-24', 'jour': 'mardi'}
```

Le 24.11 est un mardi, pas un lundi : la note se contredit, donc l'agent pose
une question à l'étudiant au lieu de deviner.

### `get_timetable`

**Rôle.** Donner les cours de l'étudiant pour un jour précis, par exemple pour
citer les heures d'un cours dans une question ou pour placer une évaluation
sur les heures du cours.

**Paramètre donné par le LLM.**

- `date` (texte, format `AAAA-MM-JJ`) : le jour voulu.

**Résultat.** La liste des cours du jour, triés par heure, en heure suisse :
`[{"debut": "HH:MM", "fin": "HH:MM", "cours": "..."}, …]`. La liste est vide
s'il n'y a aucun cours ce jour-là.

**Limites.**

- L'horaire fictif ne couvre que la semaine du 23 au 27.11.2026 : pour tout
  autre jour, l'outil renvoie une liste vide, comme si la journée était libre.
- Les événements d'une journée entière (jours fériés, vacances) sont ignorés :
  l'agent ne les voit pas.
- L'outil donne un seul jour à la fois : pour trouver le prochain cours d'une
  branche, l'agent doit l'appeler jour après jour.
- Mon vrai horaire est téléchargé à la main : il ne se met pas à jour tout seul
  quand l'école le change.

**Exemple : note n° 2.**

```python
>>> get_timetable(date(2026, 11, 24), HORAIRE_FICTIF)
[{'debut': '08:15', 'fin': '09:50', 'cours': 'Maths'},
 {'debut': '10:10', 'fin': '10:55', 'cours': 'Anglais'},
 {'debut': '13:30', 'fin': '15:05', 'cours': 'Histoire'}]
```

Grâce à ce résultat, l'agent sait que le cours de maths du mardi 24 a lieu
de 8 h 15 à 9 h 50. Une fois le jour confirmé par l'étudiant (« c'est bien le
mardi 24 ? »), il peut placer l'évaluation sur ces heures.

### `list_events`

**Rôle.** Donner les événements de l'agenda entre deux moments, pour voir ce qui
est déjà prévu et pour trouver l'uid d'un événement avant de le modifier ou de
le supprimer.

**Paramètres donnés par le LLM.**

- `debut` (moment) : le début de la période.
- `fin` (moment) : la fin de la période.

**Résultat.** La liste des événements, triés par début, en heure suisse :
`[{"titre": "...", "debut": "AAAA-MM-JJ HH:MM", "fin": "AAAA-MM-JJ HH:MM",
"uid": "..."}, …]`.

**Limites.**

- C'est le LLM qui choisit la période. Si la note ne dit pas quand a lieu
  l'événement, le *prompt* système lui demande de chercher sur les 14 prochains jours : un
  événement plus lointain n'est pas trouvé.
- L'outil ne lit que le calendrier « Agenda TM ».
- Un événement d'une journée entière, qui n'a pas d'heure, ferait échouer
  l'outil : le LLM recevrait une erreur au lieu de la liste. Cela toucherait
  aussi `check_conflicts`, qui utilise `list_events`. « Agenda TM » n'en
  contient pas, mais un vrai agenda en aurait.

**Exemple : note n° 10** (« lanniv est annulé », écrite le dimanche 15.11 à
11 h).

```python
>>> list_events(moment("2026-11-15T11:00"), moment("2026-11-29T11:00"))
[{'titre': 'Anniversaire de Léo', 'debut': '2026-11-15 14:00',
  'fin': '2026-11-15 18:00', 'uid': '…'},
 {'titre': 'Évaluation de maths', 'debut': '2026-11-24 08:15',
  'fin': '2026-11-24 09:50', 'uid': '…'}]
```

L'agent a choisi seul « Anniversaire de Léo » parmi les deux événements, puis
a utilisé son uid pour le supprimer avec `delete_event`.

### `check_conflicts`

**Rôle.** Dire si un créneau est libre, avant de créer ou de déplacer un
événement. L'outil regarde à la fois les cours de l'horaire et les événements de
l'agenda.

**Paramètres donnés par le LLM.**

- `debut` (moment) : le début du créneau.
- `fin` (moment) : la fin du créneau, le même jour que le début. Pour un déplacement, elle
  est facultative : sans elle, le code garde la durée de l'événement.
- `ignorer_uid` (texte, facultatif) : seulement pour un déplacement, l'uid de
  l'événement qu'on déplace, pour qu'il ne soit pas compté comme un conflit
  avec lui-même.

**Résultat.** La liste des cours et des événements qui chevauchent le créneau ;
une liste vide veut dire que le créneau est libre. Chaque conflit a la forme
`{"type": "cours" ou "événement", "titre": "...", "debut": "...", "fin": "..."}`,
avec les heures au format `HH:MM` pour un cours et `AAAA-MM-JJ HH:MM` pour un
événement.
Deux créneaux se chevauchent quand chacun commence avant que l'autre finisse :
un événement qui finit à 9 h 50 ne gêne donc pas un événement qui commence à
9 h 50.

**Limites.**

- L'outil ne regarde que le jour du début : pour un créneau qui passe minuit, il
  peut répondre « libre » alors qu'il y a un conflit le lendemain.
- Il ne sait pas qu'une évaluation a lieu pendant le cours de sa branche : il
  signale ce cours comme un conflit. C'est le *prompt* système qui dit au LLM de
  ne pas en tenir compte.
- Il ne propose pas de créneau libre : il ne fait que vérifier celui qu'on lui
  donne.

**Exemple : note n° 5** (« le foot de demain c a 19h », écrite le mercredi
11.11 à 19 h 30). Lors du test du 13.12.2026, l'agent a d'abord deviné une durée d'une
heure :

```python
>>> check_conflicts(moment("2026-11-12T19:00"), moment("2026-11-12T20:00"),
...                 horaire=HORAIRE_FICTIF)
[{'type': 'événement', 'titre': 'Entraînement de foot',
  'debut': '2026-11-12 18:00', 'fin': '2026-11-12 19:30'}]
```

Le seul conflit est l'entraînement lui-même. L'agent a alors appelé
`list_events` pour connaître son uid et sa vraie durée, puis il a vérifié de
nouveau en ignorant l'entraînement. Depuis le 21.12.2026, il n'a plus à s'occuper de la
fin, que le code calcule (ici, 20 h 30) :

```python
>>> check_conflicts(moment("2026-11-12T19:00"), ignorer_uid="…",
...                 horaire=HORAIRE_FICTIF)
[]
```

### `create_event`

**Rôle.** Ajouter un événement dans l'agenda, après l'accord de l'étudiant.

**Paramètres donnés par le LLM.**

- `titre` (texte) : un titre court.
- `debut` (moment) : le début de l'événement.
- `fin` (moment) : la fin de l'événement.

**Résultat.** `{"cree": "titre", "uid": "..."}`.

**Limites.**

- L'outil ne vérifie ni les doublons ni les conflits. Le 09.12.2026, en
  l'appelant à la main, j'ai ainsi créé trois fois la même évaluation sans
  aucun message d'erreur. C'est au LLM d'appeler `check_conflicts` avant, comme
  le demande le *prompt* système.
- Il ne vérifie pas non plus que la fin vient après le début.

**Exemple : note n° 2**, après la réponse « ah oui mardi » et l'accord de
l'étudiant (`o`).

```python
>>> create_event("Évaluation de maths", moment("2026-11-24T08:15"),
...              moment("2026-11-24T09:50"))
{'cree': 'Évaluation de maths', 'uid': '…'}
```

### `update_event`

**Rôle.** Modifier un événement de l'agenda, retrouvé par son uid, après
l'accord de l'étudiant.

**Paramètres donnés par le LLM.**

- `uid` (texte) : l'uid de l'événement, trouvé avec `list_events`.
- `titre` (texte, facultatif) : le nouveau titre.
- `debut` (moment, facultatif) : le nouveau début.
- `fin` (moment, facultatif) : la nouvelle fin.

Seuls les paramètres donnés par le LLM changent. S'il ne donne qu'un nouveau
début, l'outil garde la même durée et calcule la nouvelle fin.

**Résultat.** `{"modifie": "titre", "uid": "..."}`.

**Limites.**

- Il faut d'abord trouver l'uid avec `list_events`.
- Comme `create_event`, l'outil ne vérifie ni les conflits ni l'ordre du début
  et de la fin.

**Exemple : note n° 5**, après l'accord de l'étudiant (`o`).

```python
>>> update_event("…", debut=moment("2026-11-12T19:00"))
{'modifie': 'Entraînement de foot', 'uid': '…'}
```

### `delete_event`

**Rôle.** Supprimer un événement de l'agenda, retrouvé par son uid, après
l'accord de l'étudiant.

**Paramètre donné par le LLM.**

- `uid` (texte) : l'uid de l'événement, trouvé avec `list_events`.

**Résultat.** `{"supprime": "titre", "uid": "..."}`. L'outil lit le titre
avant de supprimer l'événement : après, il n'existe plus.

**Limites.**

- La suppression est définitive : l'agent n'a aucun outil pour l'annuler.

**Exemple : note n° 10**, après l'accord de l'étudiant (`o`).

```python
>>> delete_event("…")
{'supprime': 'Anniversaire de Léo', 'uid': '…'}
```

## Installer et lancer l'agent

Ces instructions permettent de faire tourner l'agent sur un autre ordinateur.
Toutes les commandes se tapent dans un terminal, depuis le dossier du dépôt
`tm`, sauf l'installation de `uv` et `git clone`, qui viennent avant : `git clone` se
tape dans le dossier où l'on veut ranger le dépôt. Elles sont les mêmes sur tous les systèmes, sauf pour ranger les clés
(étapes 2 et 4).

### Ce qu'il faut

- macOS, Linux, ou Windows avec WSL (le sous-système Linux de Windows). Sous
  Windows, toutes les commandes se tapent dans le terminal d'Ubuntu de WSL, et
  le dépôt se range dans le dossier Linux (`~`), pas dans `/mnt/c`.
- L'outil `uv` {cite}`uv`, qui installe la bonne version de Python et les
  bibliothèques du projet. La même commande l'installe sur macOS et sur
  Linux/WSL :

  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```

  Ouvrir ensuite un nouveau terminal : l'ancien ne connaît pas encore la commande
  `uv`.

- Git, un accès au dépôt privé `thiagoldz/tm` sur GitHub et une clé SSH enregistrée
  dans son compte GitHub, que la commande `git clone` ci-dessous utilise.
- Une clé de l'API d'OpenAI, sur un compte qui a un peu de crédit : une note
  a coûté au plus 0,0023 dollar lors de mes tests.
- Pour écrire à l'agent depuis un téléphone (facultatif) : l'application Telegram
  et un compte Telegram. Sans eux, l'agent fonctionne entièrement dans le
  terminal.

### Installer (une seule fois)

L'installation compte quatre étapes ; la dernière est facultative. Quand une étape
dépend du système, ne suivre que la partie du sien : macOS, ou Linux et WSL.

#### Étape 1 : récupérer le dépôt et les bibliothèques

Taper ces commandes l'une après l'autre :

```bash
git clone git@github.com:thiagoldz/tm.git
cd tm
uv venv --python 3.14
uv pip install -r code/requirements.txt
```

`uv venv` crée un environnement Python propre au projet (le dossier `.venv`).
La dernière commande y installe les cinq bibliothèques de l'agent, listées avec
leur version dans `code/requirements.txt` : `openai`, `caldav`, `icalendar`,
`radicale` et `requests`. Radicale, le serveur d'agenda, est donc installé ici : il
n'y a rien d'autre à télécharger. Il se lance à l'étape 3.

#### Étape 2 : donner la clé d'OpenAI à l'agent

L'agent lit la clé dans la variable d'environnement `OPENAI_API_KEY`. Sans elle, il
s'arrête avec le message « Clé absente ».

##### Étape 2, sous macOS

La clé est rangée dans le trousseau de macOS, et chaque nouveau terminal la lit.

1. Copier la clé, depuis le site d'OpenAI ou une copie de secours.
2. La ranger dans le trousseau :

   ```bash
   security add-generic-password -U -s tm-openai \
     -a tm-mac -w "$(pbpaste)"
   ```

3. Vider le presse-papiers :

   ```bash
   pbcopy < /dev/null
   ```

4. Demander au Terminal de lire la clé à chaque ouverture (une seule ligne) :

   ```bash
   echo 'export OPENAI_API_KEY="$(security find-generic-password -s tm-openai -a tm-mac -w)"' >> ~/.zshrc
   ```

5. Ouvrir un nouveau terminal et retourner dans le dossier `tm`.

À l'action 2, `"$(pbpaste)"` colle le contenu du presse-papiers : la clé n'est ni
tapée, ni affichée, ni écrite dans un fichier du dépôt. `-U` remplace la clé si elle
est déjà rangée. La saisie cachée de macOS (`-w` sans rien après) ne convient pas :
elle coupe la clé[^cle-coupee].

##### Étape 2, sous Linux et WSL

La clé est rangée dans `pass`, un gestionnaire de mots de passe pour le terminal. Il la
garde chiffrée, comme le trousseau de macOS.

1. Installer `pass` (sous Ubuntu) :

   ```bash
   sudo apt install pass
   ```

2. Créer la clé de chiffrement de `pass`. La première commande indique à `gpg` le
   terminal où demander le mot de passe : sans elle, la création échoue avec l'erreur
   « Timeout ». Répondre `y`, puis choisir un mot de passe et le retenir.

   ```bash
   export GPG_TTY=$(tty)
   gpg --quick-generate-key agent-tm
   ```

3. Dire à `pass` de l'utiliser :

   ```bash
   pass init agent-tm
   ```

4. Copier la clé d'OpenAI, taper cette commande, puis coller la clé deux fois, avec
   Entrée après chaque fois (rien ne s'affiche) :

   ```bash
   pass insert tm/openai
   ```

5. Dans chaque terminal où l'on lance l'agent, lire la clé. `pass` demande alors le
   mot de passe choisi à l'action 2, et s'en souvient quelques minutes.

   ```bash
   export OPENAI_API_KEY="$(pass show tm/openai)"
   ```

`export` transmet la clé aux programmes lancés dans ce terminal : sans lui, l'agent ne
la verrait pas. Les actions 1 à 4 se font une seule fois, la dernière dans chaque nouveau
terminal.

Pour un simple essai, on peut se passer de `pass` : taper la commande ci-dessous, coller
la clé, puis appuyer sur Entrée. La clé n'est écrite nulle part et disparaît avec le
terminal.

```bash
read -rs OPENAI_API_KEY && export OPENAI_API_KEY
```

##### Étape 2, vérification

Sur tous les systèmes, dans le terminal où l'on lancera l'agent :

```bash
[ -n "$(printenv OPENAI_API_KEY)" ] && echo "clé présente"
```

Si rien ne s'affiche, la clé manque : recommencer l'étape 2.

#### Étape 3 : créer le calendrier « Agenda TM »

1. Ouvrir un deuxième terminal, aller dans le dossier `tm` et lancer Radicale :

   ```bash
   uv run python -m radicale --config code/radicale/config
   ```

2. Attendre la ligne « Radicale server ready » et laisser ce terminal ouvert.
3. Ouvrir <http://localhost:5232> dans un navigateur. La page est en anglais.
4. Se connecter : un nom au choix dans « Username », n'importe quel mot de passe, puis
   « Next ». Le mot de passe doit être rempli, mais Radicale ne le vérifie pas dans
   cette configuration.
5. Cliquer sur le bouton vert « + » en bas à droite (« Create a new addressbook or
   calendar ») et créer un calendrier de type « Calendar », avec le titre
   « Agenda TM ».
6. Sous le calendrier, copier la première des deux adresses avec son bouton de copie.
   Elle a la forme `http://localhost:5232/<nom>/<identifiant>/`. La seconde,
   « Read-only free/busy calendar », ne convient pas : elle ne montre que les moments
   occupés.
7. Ouvrir le fichier `code/outils/agenda.py`, remplacer l'adresse de la ligne
   `URL = "…"` par celle qui vient d'être copiée, puis enregistrer.

Si l'adresse est fausse, l'erreur « 404 Not Found » s'affiche au moment de s'en servir.

#### Étape 4 : relier l'agent à Telegram (facultatif)

L'agent a besoin de deux valeurs : le *token* du bot, qui lui sert de mot de passe
(rien à voir avec les *tokens* de texte du LLM), et le `chat_id`, qui dit à quelle
conversation il doit répondre. Il les lit dans les variables d'environnement
`TELEGRAM_BOT_TOKEN` et `TELEGRAM_CHAT_ID`.

##### Étape 4, créer le bot

Dans Telegram, les bots se créent en écrivant à un autre bot, `@BotFather`.

1. Lui envoyer `/newbot`, puis choisir un nom (le mien s'appelle « Agenda TM ») et un
   nom d'utilisateur, qui doit se terminer par `bot`.
2. BotFather répond avec le *token*, de la forme `123456789:AAH…`. Le garder secret :
   celui qui le possède contrôle le bot. S'il a fuité, la commande `/token` permet d'en
   créer un nouveau.
3. Envoyer `/setjoingroups`, choisir le bot, puis « Disable » : personne ne pourra
   l'ajouter à un groupe.

##### Étape 4, donner le *token* sous macOS

1. Copier le *token*, puis le ranger dans le trousseau :

   ```bash
   security add-generic-password -U -s tm-telegram \
     -a tm-mac -w "$(pbpaste)"
   ```

2. Vider le presse-papiers :

   ```bash
   pbcopy < /dev/null
   ```

3. Demander au Terminal de le lire à chaque ouverture (une seule ligne) :

   ```bash
   echo 'export TELEGRAM_BOT_TOKEN="$(security find-generic-password -s tm-telegram -a tm-mac -w)"' >> ~/.zshrc
   ```

4. Ouvrir un nouveau terminal et retourner dans le dossier `tm`.

##### Étape 4, donner le *token* sous Linux et WSL

1. Copier le *token*, puis le ranger dans `pass`, en le collant deux fois :

   ```bash
   pass insert tm/telegram
   ```

2. Dans chaque terminal où l'on lance l'agent, le lire :

   ```bash
   export TELEGRAM_BOT_TOKEN="$(pass show tm/telegram)"
   ```

##### Étape 4, trouver et donner le `chat_id`

1. Sur le téléphone, ouvrir la conversation avec le bot et appuyer sur « Démarrer ».
   Telegram envoie alors au bot le message `/start`, que l'agent ne prendra pas pour
   une note.
2. Dans le terminal qui a le *token*, demander à Telegram ce que le bot a reçu :

   ```bash
   curl -s "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/getUpdates"
   ```

3. Dans la réponse, repérer le nombre qui suit `"chat":{"id":` : c'est le `chat_id`.
   Si la liste est vide (`"result":[]`), envoyer `/start` au bot et recommencer.
4. Donner ce nombre à l'agent, à la place de `123456789` :

   ```bash
   export TELEGRAM_CHAT_ID="123456789"
   ```

5. Pour ne pas le redonner à chaque fois, ajouter cette même ligne à la fin de
   `~/.zshrc` (macOS) ou de `~/.bashrc` (Linux et WSL). Le `chat_id` n'est pas un mot de
   passe : il peut être écrit en clair.

### Utiliser l'agent

L'agent a besoin de deux terminaux, tous deux dans le dossier `tm` : un pour Radicale,
un pour l'agent. Sous Linux et WSL, le second est celui où l'on a donné la clé. Un
troisième terminal peut afficher l'agenda en direct (étape 5).

#### Étape 1 : lancer Radicale

Dans le premier terminal, sauf si Radicale tourne déjà depuis l'installation :

```bash
uv run python -m radicale --config code/radicale/config
```

Radicale affiche beaucoup de lignes sur ses réglages ; il est prêt quand s'affiche
« Radicale server ready ». Le laisser tourner pendant toute l'utilisation de l'agent. Il
ajoute quelques lignes chaque fois que l'agent lit ou écrit dans l'agenda.
L'avertissement « No user authentication is selected » est normal : il vient du réglage
sans mot de passe décrit dans la section « Radicale et CalDAV ». Pour arrêter Radicale,
appuyer en même temps sur `Ctrl` et `C`.

#### Étape 2 : préparer l'agenda de test

Cette étape est facultative, mais nécessaire pour l'exemple de l'étape 3. Dans le
second terminal :

```bash
uv run python code/agent/etat-depart.py
```

**Attention :** ce script supprime tous les événements de novembre 2026 dans
« Agenda TM », sans demander d'accord. Il crée ensuite les événements de départ de la
situation concrète : deux entraînements de foot (mardi 10.11 et jeudi 12.11, de 18 h à
19 h 30) et l'anniversaire de Léo[^leo] (dimanche 15.11, de 14 h à 18 h).

#### Étape 3 : lancer l'agent dans le terminal

Donner la note, puis le moment où elle a été écrite, au format `AAAA-MM-JJTHH:MM` :

```bash
uv run python code/agent/agent.py "lanniv est annulé" 2026-11-15T11:00
```

Cet exemple est la note n° 10 de la situation concrète, écrite le dimanche 15.11 à
11 h. Lors de mes tests, l'agent a trouvé l'anniversaire de Léo, créé à l'étape 2, et a
demandé mon accord pour le supprimer. Taper `o` pour accepter, puis `fin` pour terminer.

Le moment sert de « maintenant » à l'agent : c'est par rapport à lui qu'il interprète
« demain » ou « le 24 ». Sans moment, l'agent prend le jeudi 12.11.2026 à 9 h 52. Sans
note ni moment, il traite la note n° 6, écrite à ce moment-là (« commentaires composés
de français jeudi 27 »).

#### Étape 4 : ou lancer l'agent sur Telegram

Radicale doit tourner, comme à l'étape 1. Donner seulement le moment, qui vaut pour
toutes les notes reçues :

```bash
uv run python code/agent/telegram.py 2026-11-09T12:40
```

1. Le bot envoie « Agent prêt. Envoie-moi une note. » sur le téléphone.
2. Lui écrire une note, par exemple « lundi 24, maths éval » (la note n° 2, écrite le
   lundi 09.11 à 12 h 40), et répondre à ses questions dans la conversation.
3. Terminer avec le bouton « Terminer » ou le message « fin ». On peut ensuite envoyer
   une nouvelle note.
4. Arrêter le programme avec `Ctrl` et `C` dans le terminal.

Sans moment, l'agent prend l'heure d'envoi de chaque message : c'est le réglage prévu
pour l'usage réel, mais l'horaire fictif ne couvre que la semaine du 23 au 27.11.2026.

#### Étape 5 : afficher l'agenda en direct (facultatif)

La page décrite dans la section {ref}`agenda-en-direct` peut rester ouverte pendant que
l'agent travaille. Dans un autre terminal, toujours dans le dossier `tm` :

```bash
uv run python code/agenda-web/serveur.py
```

1. Le navigateur s'ouvre sur la semaine du 23.11.2026, celle de l'horaire fictif. S'il ne
   s'ouvre pas, aller à l'adresse que le terminal affiche après `[page]`.
2. Vérifier que « En direct » est écrit en vert, en bas à droite.
3. Envoyer une note à l'agent, dans le terminal ou sur Telegram, et accepter l'écriture :
   le changement s'affiche dans la page.
4. Changer de semaine avec les deux flèches en haut à droite, ou avec les flèches gauche
   et droite du clavier.
5. Arrêter le programme avec `Ctrl` et `C` dans le terminal.

Pour ouvrir une autre semaine, ajouter une de ses dates. Celle-ci montre les événements
de départ créés à l'étape 2 :

```bash
uv run python code/agenda-web/serveur.py 2026-11-09
```

Si Radicale ne tourne pas encore, ce programme le lance aussi, et l'étape 1 devient
inutile. Dans ce cas, il l'arrête en s'arrêtant : laisser la page tourner tant que l'agent
travaille. Une ou deux lignes « lecture impossible » peuvent apparaître au démarrage, le
temps que Radicale soit prêt. Si la page affiche « Agenda injoignable », Radicale est
arrêté : elle se remet à jour toute seule dès qu'il est relancé.

### Ce qui s'affiche

| Ligne affichée | Ce qu'elle veut dire |
| -------------- | -------------------- |
| `[tour 1] … tokens en entrée, … en sortie` | Un appel au LLM, avec sa taille |
| `[outil] check_conflicts({…}) → […]` | Un outil appelé par le LLM, avec ses arguments et son résultat |
| `>>> L'agent veut SUPPRIMER « … » le …, de … à ….` puis `>>> D'accord ?` et `Toi (o = Oui, n = Non) :` | Une écriture qui attend l'accord (CRÉER, MODIFIER ou SUPPRIMER ; MODIFIER ajoute ce qui change) : taper `o` pour accepter, autre chose pour refuser |
| `[outil] delete_event({…}) → Refusé par l'étudiant : rien n'a été écrit dans l'agenda.` | Après un refus : l'agenda n'a pas changé, et le LLM reçoit ce message |
| `Agent : …` puis `Toi (fin = Terminer) :` | La réponse de l'agent : on peut lui répondre, ou taper `fin` (ou seulement Entrée) pour finir |
| `Arrêt : trop de tours.` | Le LLM a été appelé douze fois sans finir : le code arrête l'agent |
| `[total] … tokens en entrée + … en sortie`, puis le prix en dollars | La taille et le prix de toute la conversation |

Avec `telegram.py`, les questions de l'agent s'affichent sur le téléphone. Le
terminal montre toujours les appels au LLM et aux outils, avec quelques lignes en
plus :

| Ligne affichée | Ce qu'elle veut dire |
| -------------- | -------------------- |
| `[telegram] en attente des notes` | Le programme est prêt |
| `[telegram] note : … (écrite le …)` | Une note reçue, avec le moment que l'agent prend comme « maintenant » |
| `[telegram] réponse : …` | Ma réponse à une question, tapée ou donnée par un bouton |
| `[telegram] ignoré : chat_id … inconnu` | Quelqu'un d'autre a écrit au bot : son message n'est pas traité |
| `[telegram] ignoré : « … », envoyé avant la question` ou `bouton « … » d'une ancienne question` | Une réponse qui ne concerne pas la question en cours : elle ne compte pas |
| `[telegram] pas de réponse (…), nouvel essai dans 5 s` | Telegram est injoignable, par exemple sans Internet, ou refuse le *token* : le programme réessaie tout seul |
| `[openai] pas de réponse du LLM (…)` | OpenAI est injoignable ou refuse la clé : la note est abandonnée, le bot le dit, et le programme attend la note suivante |

### Limites de cette version

- Au 19.12.2026, l'installation est testée sous macOS et sous Linux (Ubuntu 26.10, dans
  une machine virtuelle ; l'agent dans le terminal, sans Telegram), pas encore sous WSL.
- L'adresse du calendrier est écrite dans le code : il faut la changer à la
  main dans `code/outils/agenda.py` (étape 3 de l'installation).
- La page de l'agenda en direct n'est testée que sous macOS. Elle n'affiche que les
  événements du 01.08.2026 au 31.07.2027 et, comme `list_events`, elle ne sait pas lire un
  événement d'une journée entière.
- L'agent travaille avec une date fictive (le moment donné en ligne de commande)
  et l'horaire fictif de la semaine du 23 au 27.11.2026.
- Dans le terminal, il traite une seule note par lancement. Sur Telegram, il traite les
  notes l'une après l'autre et ne garde aucun souvenir des notes précédentes. Il
  faut finir une conversation avant d'envoyer une nouvelle note : sinon, elle est
  prise pour une réponse, ou ignorée si elle précède la question.
- Sur Telegram, il ne lit que le texte : les photos et les messages vocaux sont
  ignorés.
- L'agent ne répond que si mon Mac est allumé et connecté à Internet, et le programme
  lancé. Pendant une coupure, le bot ne peut pas prévenir, puisque c'est le programme
  qui écrit à sa place ; au retour du réseau, il le signale si un message est arrivé
  entre-temps. Telegram garde les messages non lus 24 heures au plus
  {cite}`telegram_bot_api` : une note plus ancienne est perdue pour l'agent. Si
  plusieurs notes attendent, il traite la première et signale les autres comme non
  prises en compte : il faut les renvoyer.

[^json]: JSON est une façon standard d'écrire des données sous forme de texte, avec le nom de chaque donnée suivi de sa valeur.

[^cout]: Mon programme calcule ces prix au tarif normal. OpenAI garde pourtant en mémoire (*cache*) le début des conversations d'au moins 1 024 *tokens* : le relire coûte dix fois moins cher, mais l'y écrire coûte un quart de plus {cite}`openai_cache`. La facture réelle peut donc être un peu différente.

[^cle-coupee]: Le 09.12.2026, cette saisie n'a gardé que les 128 premiers caractères de ma clé, qui en compte environ 165. OpenAI a répondu par l'erreur « Incorrect API key ».

[^leo]: Dans la semaine de Noah, c'est la note n° 9 qui crée cet anniversaire. Le script l'ajoute d'avance pour que la note n° 10, qui le supprime, puisse être testée seule. Pour tester la note n° 9, il faut au contraire l'effacer d'abord.
