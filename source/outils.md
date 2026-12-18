# Les outils de l'agent

Mon agent dispose de sept outils. Le LLM (grand modèle de langage, *large language model*) lit la note de
l'étudiant, comprend ce
qu'elle demande et choisit l'outil à appeler. Le code de l'outil fait alors le
travail concret (calculer une date, lire l'horaire ou l'agenda, écrire dans
l'agenda), puis renvoie le résultat au LLM. Ce chapitre présente
d'abord les technologies sur lesquelles reposent les outils, puis documente
chaque outil, et explique enfin comment installer et lancer l'agent. La boucle
complète de l'agent est décrite dans le chapitre {doc}`architecture`, et le
partage du travail entre le LLM et le code est justifié dans le chapitre
{doc}`choix`.

## Fonctionnement des outils

```{figure} figures/outils-vue-ensemble.*
:name: fig-outils-vue-ensemble
:width: 100%

Vue d'ensemble : l'étudiant, le code de l'agent, le LLM, les sept outils et
les données qu'ils utilisent.
```

```{tabularcolumns} \Y{0.24}\Y{0.38}\Y{0.20}\Y{0.18}
```

| Outil             | Ce qu'il fait                                                 | Données utilisées          | Modifie l'agenda ? |
| ----------------- | ------------------------------------------------------------- | -------------------------- | ------------------ |
| `resolve_date`    | Trouve la date exacte d'un jour donné par son numéro (« le 27 ») | aucune (calcul)            | non                |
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
   *prompt* système, qui donne aussi la date et l'heure de la note) et la
   description de chaque outil : son nom, ce qu'il fait et les paramètres qu'il
   attend. Ces descriptions se trouvent dans le fichier
   `code/agent/descriptions.py` ; le LLM ne voit jamais le code des outils.
2. Au lieu de répondre par du texte, le LLM peut demander un outil. Il renvoie
   alors le nom de l'outil et ses arguments au format JSON, par exemple
   `resolve_date` avec `{"numero": 27}`.
3. Le code de l'agent lance la fonction Python qui correspond, puis renvoie son
   résultat au LLM, par exemple `{"date": "2026-11-27", "jour": "vendredi"}`.
4. Avec ce résultat, le LLM demande un autre outil ou répond à l'étudiant, par
   exemple pour lui poser une question. L'étudiant peut alors lui répondre dans
   le Terminal ; une réponse vide (la touche Entrée seule) termine la
   conversation. Après douze appels au LLM, le code arrête l'agent dans tous
   les cas.

Le LLM décide donc **quel** outil utiliser et avec quels arguments, mais c'est
toujours le code qui l'exécute. Les descriptions sont dans un fichier à part
pour que la future version souveraine de l'agent utilise exactement les mêmes.

La clé de l'API, qui identifie mon compte OpenAI et sert à facturer les appels,
est lue dans la variable d'environnement `OPENAI_API_KEY`, comme dans les
labos : le même code fonctionne sous macOS, Linux et Windows (avec WSL). Sur
mon Mac, la clé est rangée dans le trousseau de macOS, et le Terminal la place
dans cette variable à son ouverture. Elle n'apparaît ni dans le code ni dans le
dépôt GitHub.

Les descriptions des sept outils sont renvoyées au LLM à chaque appel, avec
toute la conversation (le *prompt* système, la note, les appels d'outils et leurs
résultats), ce qui alourdit chaque requête. Lors de mes tests du 12.12.2026, une note demandait environ
6 600 *tokens* (les morceaux de texte que traite un LLM) en entrée et 165 en
sortie. Au tarif de `gpt-6-luna` relevé le 09.12.2026 (0,10 dollar par million de *tokens* en entrée, 0,50 dollar en sortie), une note a coûté entre 0,0005 et
0,001 dollar lors de mes tests du 13.12.2026, selon le nombre d'appels au LLM.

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
tard de Radicale à un autre agenda CalDAV, comme celui d'Infomaniak, ne devrait demander de changer que la
connexion au calendrier, au début de `code/outils/agenda.py` (l'adresse et les
identifiants, avec un vrai mot de passe à ranger en sécurité), pas les
fonctions des outils.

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
faire et attend la réponse de l'étudiant dans le Terminal, par exemple :

```text
>>> L'agent veut CRÉER « Révision de chimie » du 2026-11-25T14:00 au 2026-11-25T15:00.
>>> D'accord ? (o/n)
```

Pour une modification ou une suppression, le message donne le titre de
l'événement, et pas seulement son identifiant, qui ne dirait rien à
l'étudiant. Toute réponse autre que `o` est un refus, même « oui » : rien
n'est écrit, et le
LLM reçoit le message « Refusé par l'étudiant : rien n'a été écrit dans
l'agenda. »

Ce contrôle par l'humain (*human in the loop*) se trouve dans le code, dans la
fonction `lancer_outil` du fichier `agent.py`, et pas seulement dans le *prompt* système : même
si le LLM ignorait la consigne, aucune écriture ne passerait sans l'accord de
l'étudiant. Les quatre autres outils ne demandent pas d'accord, car ils
n'écrivent rien dans l'agenda.

### Pourquoi ces outils

```{admonition} À rédiger par Thiago
:class: warning

Ma réflexion personnelle : pourquoi j'ai choisi ces outils et ces technologies
(l'API d'OpenAI, Radicale et CalDAV, l'horaire en `.ics`, la confirmation
avant écriture), et ce que j'ai essayé ou écarté.
```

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
du lundi 09.11 au dimanche 15.11.2026. Pendant cette semaine, il tape onze
notes rapides pour l'agent, numérotées de 1 à 11. Certaines viennent de mon
propre agenda, recopiées mot pour mot ; les autres sont inventées pour tester
d'autres cas (conflit, modification, suppression). J'ai utilisé les notes
n° 2, n° 5 et n° 10 lors de mes tests du 13.12.2026.

Les appels sont reconstitués à partir du code et de mon journal de travail, et
les uid sont raccourcis (`…`).
Les notes sont citées telles que l'étudiant les a tapées, fautes comprises
(« lanniv » pour « l'anniv », « c a » pour « c'est à ») : on note vite, sans
se relire, et l'agent doit comprendre quand même.

### `resolve_date`

**Rôle.** Trouver la date exacte d'un jour donné seulement par son numéro,
comme « le 24 ». Le LLM n'a ainsi pas à calculer lui-même la date d'un numéro
de jour.

**Paramètre donné par le LLM.**

- `numero` (nombre entier de 1 à 31) : le numéro du jour dans le mois.

La date du jour n'est pas donnée par le LLM : c'est le code qui fournit la date
où la note a été écrite.

**Résultat.** Le prochain jour qui porte ce numéro, aujourd'hui compris, avec
son jour de la semaine : `{"date": "AAAA-MM-JJ", "jour": "mardi"}`. Si ce numéro est déjà passé dans le mois en cours, l'outil cherche dans le
mois suivant ; il saute les mois qui n'ont pas ce numéro (novembre n'a pas
de 31).

**Limites.**

- L'outil ne comprend qu'un numéro de jour. Pour « aujourd'hui », « ce soir » et
  « demain », c'est le *prompt* système qui donne les dates, calculées par le
  code. Les autres expressions (« dimanche », « lundi pro », « dans deux
  semaines ») ne passent par aucun outil : le LLM calcule lui-même la date, à
  partir de celle du jour.
- Un numéro en dehors de 1 à 31 provoque une erreur.

**Exemple : note n° 2** (« lundi 24, maths éval », écrite le lundi 09.11 à
12 h 40).

```text
resolve_date({"numero": 24})
→ {"date": "2026-11-24", "jour": "mardi"}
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
  autre jour, l'outil renvoie une liste vide.
- Les événements d'une journée entière (jours fériés, vacances) sont ignorés :
  l'agent ne les voit pas.
- L'outil donne un seul jour à la fois : pour trouver le prochain cours d'une
  branche, l'agent doit l'appeler jour après jour.
- Mon vrai horaire est téléchargé à la main : il ne se met pas à jour tout seul
  quand l'école le change.

**Exemple : note n° 2.**

```text
get_timetable({"date": "2026-11-24"})
→ [{"debut": "08:15", "fin": "09:50", "cours": "Maths"},
   {"debut": "10:10", "fin": "10:55", "cours": "Anglais"},
   {"debut": "13:30", "fin": "15:05", "cours": "Histoire"}]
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

```text
list_events({"debut": "2026-11-15T11:00", "fin": "2026-11-29T11:00"})
→ [{"titre": "Anniversaire de Léo", "debut": "2026-11-15 14:00",
    "fin": "2026-11-15 18:00", "uid": "…"},
   {"titre": "Évaluation de maths", "debut": "2026-11-24 08:15",
    "fin": "2026-11-24 09:50", "uid": "…"}]
```

L'agent a choisi seul « Anniversaire de Léo » parmi les deux événements, puis
a utilisé son uid pour le supprimer avec `delete_event`.

### `check_conflicts`

**Rôle.** Dire si un créneau est libre, avant de créer ou de déplacer un
événement. L'outil regarde à la fois les cours de l'horaire et les événements de
l'agenda.

**Paramètres donnés par le LLM.**

- `debut` (moment) : le début du créneau.
- `fin` (moment) : la fin du créneau, le même jour que le début.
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

- L'outil ne regarde que le jour du début : un créneau qui passe minuit n'est
  pas vérifié correctement.
- Il ne sait pas qu'une évaluation a lieu pendant le cours de sa branche : il
  signale ce cours comme un conflit. C'est le *prompt* système qui dit au LLM de
  ne pas en tenir compte.
- Il ne propose pas de créneau libre : il ne fait que vérifier celui qu'on lui
  donne.

**Exemple : note n° 5** (« le foot de demain c a 19h », écrite le mercredi
11.11 à 19 h 30). L'agent devine d'abord une durée d'une heure :

```text
check_conflicts({"debut": "2026-11-12T19:00", "fin": "2026-11-12T20:00"})
→ [{"type": "événement", "titre": "Entraînement de foot",
    "debut": "2026-11-12 18:00", "fin": "2026-11-12 19:30"}]
```

Le seul conflit est l'entraînement lui-même. L'agent appelle alors
`list_events` pour connaître son uid, puis vérifie de
nouveau en ignorant l'entraînement :

```text
check_conflicts({"debut": "2026-11-12T19:00", "fin": "2026-11-12T20:30",
                 "ignorer_uid": "…"})
→ []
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

```text
create_event({"titre": "Évaluation de maths", "debut": "2026-11-24T08:15",
              "fin": "2026-11-24T09:50"})
→ {"cree": "Évaluation de maths", "uid": "…"}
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

```text
update_event({"uid": "…", "debut": "2026-11-12T19:00", "fin": "2026-11-12T20:30"})
→ {"modifie": "Entraînement de foot", "uid": "…"}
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

```text
delete_event({"uid": "…"})
→ {"supprime": "Anniversaire de Léo", "uid": "…"}
```

## Installer et lancer l'agent

Ces instructions permettent de faire tourner l'agent sur un autre ordinateur.
Toutes les commandes se tapent dans un terminal, depuis le dossier du dépôt
`tm`, sauf `git clone`, qui se tape dans le dossier où l'on veut ranger le
dépôt. Elles sont les mêmes sur tous les systèmes, sauf à l'étape 2.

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

- Git et un accès au dépôt privé `thiagoldz/tm` sur GitHub.
- Une clé de l'API d'OpenAI, sur un compte qui a un peu de crédit : une note
  a coûté au plus un millième de dollar lors de mes tests.

### Installer (une seule fois)

**1. Récupérer le dépôt et installer les bibliothèques.**

```bash
git clone git@github.com:thiagoldz/tm.git
cd tm
uv venv --python 3.14
uv pip install -r code/requirements.txt
```

`uv venv` crée un environnement Python propre au projet (le dossier `.venv`),
puis la dernière commande y installe les quatre bibliothèques de l'agent,
listées avec leur version dans `code/requirements.txt` : `openai`, `caldav`,
`icalendar` et `radicale`.

**2. Donner la clé de l'API à l'agent.** L'agent lit la clé dans la variable
d'environnement `OPENAI_API_KEY`. Sans elle, il s'arrête avec le message
« Clé absente ».

*Sous macOS.* Ranger la clé dans le trousseau de macOS : copier la clé (depuis
le site d'OpenAI ou une copie de secours), puis taper :

```bash
security add-generic-password -U -s tm-openai -a tm-mac -w "$(pbpaste)"
```

`"$(pbpaste)"` colle le contenu du presse-papiers : la clé n'est ni tapée dans
la commande, ni affichée, ni écrite dans un fichier du dépôt. `-U` remplace la
clé si elle est déjà rangée. On la retrouve grâce aux deux noms
`tm-openai` et `tm-mac`. La saisie cachée de macOS (`-w` sans rien après) ne
convient pas : elle ne garde que les 128 premiers caractères, alors qu'une clé
d'OpenAI en compte environ 165. Le 09.12.2026, elle m'a valu une erreur
« Incorrect API key ».

Une fois la clé rangée, vider le presse-papiers :

```bash
pbcopy < /dev/null
```

Enfin, demander au Terminal de placer la clé dans la variable à chaque
ouverture, puis ouvrir un nouveau terminal :

```bash
echo 'export OPENAI_API_KEY="$(security find-generic-password -s tm-openai -a tm-mac -w)"' >> ~/.zshrc
```

*Sous Linux ou WSL.* Deux possibilités :

- **à chaque fois** : taper `read -rs OPENAI_API_KEY`, coller la clé (rien ne
  s'affiche), appuyer sur Entrée, puis taper `export OPENAI_API_KEY`. La clé
  n'est écrite nulle part, mais il faut le refaire dans chaque nouveau terminal
  où l'on lance l'agent ;
- **une fois pour toutes** : ajouter la ligne `export OPENAI_API_KEY="…"`, avec
  la clé entre les guillemets, à la fin du fichier `~/.bashrc`, puis ouvrir un
  nouveau terminal. C'est plus pratique, mais la clé est alors écrite en clair
  dans ce fichier.

Pour vérifier, sur tous les systèmes, que la variable est remplie (la clé ne
s'affiche pas) :

```bash
[ -n "$OPENAI_API_KEY" ] && echo "clé présente" || echo "clé absente"
```

**3. Créer le calendrier « Agenda TM ».** Lancer Radicale (étape 1 de la partie
suivante), puis ouvrir <http://localhost:5232> dans un navigateur. La page de
Radicale est en anglais :

- se connecter avec un nom d'utilisateur au choix dans « Username » et
  n'importe quel mot de passe, puis cliquer sur « Next » : le champ du mot de passe doit
  être rempli, mais Radicale ne le vérifie pas dans cette configuration ;
- cliquer sur le bouton vert « + » en bas à droite (« Create a new addressbook
  or calendar »), puis créer un calendrier de type « Calendar » avec le titre
  « Agenda TM » ;
- sous le calendrier, Radicale affiche deux adresses : copier la première avec
  son bouton de copie (la seconde, « Read-only free/busy calendar », ne montre
  que les moments occupés). Le bouton copie l'adresse complète, de la forme
  `http://localhost:5232/<nom>/<identifiant>/`, alors que le champ n'en montre
  que le début ;
- coller cette adresse à la place de celle de la ligne `URL = ...` du fichier
  `code/outils/agenda.py`.

### Utiliser l'agent

**1. Lancer Radicale** dans un terminal à part, et le laisser tourner
pendant toute l'utilisation de l'agent :

```bash
uv run python -m radicale --config code/radicale/config
```

Au lancement, Radicale affiche beaucoup de lignes sur ses réglages ; il est
prêt quand s'affiche « Radicale server ready ». Ensuite, il ajoute quelques
lignes chaque fois que l'agent lit ou écrit dans l'agenda. L'avertissement « No user
authentication is selected » est normal : il vient du réglage sans mot de passe
décrit dans la section « Radicale et CalDAV ». Pour arrêter Radicale, appuyer en
même temps sur `Ctrl` et `C`.

**2. Remettre l'agenda dans l'état de départ** (facultatif), dans un autre
onglet :

```bash
uv run python code/agent/etat-depart.py
```

Ce script prépare les tests de la situation concrète. **Attention :** il
supprime tous les événements de novembre 2026 dans « Agenda TM », sans
demander d'accord, puis crée les deux entraînements de foot (mardi 10.11 et
jeudi 12.11, de 18 h à 19 h 30) et l'anniversaire de Léo (dimanche 15.11, de
14 h à 18 h).

**3. Lancer l'agent** avec une note, puis le moment où elle a été écrite, au
format `AAAA-MM-JJTHH:MM` :

```bash
uv run python code/agent/agent.py "lanniv est annulé" 2026-11-15T11:00
```

Cet exemple est la note n° 10 de la situation concrète, écrite le dimanche
15.11 à 11 h. Lors de mon test du 13.12.2026, l'agent a trouvé l'anniversaire
de Léo, créé par l'étape 2, et a demandé mon accord pour le supprimer.

Le moment sert de « maintenant » à l'agent : c'est par rapport à ce moment qu'il interprète « demain » ou « le 24 ». Lancé
sans note ni moment, l'agent traite la
note n° 6 de la situation concrète (« commentaires composés de français
jeudi 27 »), écrite le jeudi 12.11 à 9 h 52. Avec une note mais sans
moment, l'agent prend ce même jeudi 12.11 à 9 h 52 comme « maintenant ».

### Ce qui s'affiche

| Ligne affichée | Ce qu'elle veut dire |
| -------------- | -------------------- |
| `[tour 1] … tokens en entrée, … en sortie` | Un appel au LLM, avec sa taille |
| `[outil] check_conflicts({…}) → […]` | Un outil appelé par le LLM, avec ses arguments et son résultat |
| `>>> L'agent veut SUPPRIMER « … ».` puis `>>> D'accord ? (o/n)` | Une écriture qui attend l'accord (CRÉER, MODIFIER ou SUPPRIMER) : taper `o` pour accepter, autre chose pour refuser |
| `[outil] delete_event({…}) → Refusé par l'étudiant : rien n'a été écrit dans l'agenda.` | Après un refus : l'agenda n'a pas changé, et le LLM reçoit ce message |
| `Agent : …` puis `Toi (Entrée = fin) :` | La réponse de l'agent : on peut lui répondre, ou appuyer sur Entrée pour finir |
| `Arrêt : trop de tours.` | Le LLM a été appelé douze fois sans finir : le code arrête l'agent |
| `[total] … tokens en entrée + … en sortie`, puis le prix en dollars | La taille et le prix de toute la conversation |

### Limites de cette version

- L'adresse du calendrier est écrite dans le code : il faut la changer à la
  main dans `code/outils/agenda.py` (étape 3 de l'installation).
- L'agent traite une seule note par lancement, avec une date fictive (le moment
  donné en ligne de commande) et l'horaire fictif de la semaine du 23 au
  27.11.2026.
- Il n'y a pas encore de fenêtre de discussion : tout se passe dans le
  Terminal.
