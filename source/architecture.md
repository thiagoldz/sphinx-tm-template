# Fonctionnement et architecture de l'agent

Ce chapitre décrit comment l'agent fonctionne, de la note de l'étudiant à l'événement dans l'agenda. Il suit d'abord le trajet d'une note, présente ensuite les composants de l'agent, puis explique la boucle qui les relie, avec une note suivie du début à la fin. Les raisons de cette construction se trouvent dans le chapitre {doc}`choix` ; les outils, Telegram et l'installation sont décrits dans le chapitre {doc}`outils`. Les fichiers cités sont ceux des dossiers `code/agent/` et `code/outils/` du dépôt `tm`[^depot], et les notes numérotées sont celles de la section {ref}`onze-notes`.

## Vue d'ensemble

### Un chemin qui n'est pas écrit d'avance

Dans un programme ordinaire, le développeur fixe l'ordre des étapes. Mon agent n'a pas d'ordre fixe : aucune ligne du code ne dit qu'il faut d'abord chercher la date, puis lire l'horaire. Le code offre sept outils au LLM, et c'est le LLM qui choisit, à chaque étape, l'outil suivant, d'après ce qu'il vient d'apprendre. C'est ce qui distingue un agent d'un *workflow*, un programme qui utilise aussi un LLM, mais dont le développeur a fixé les étapes {cite}`freecodecamp_agents`. Le *prompt* système donne bien quelques règles d'ordre, comme vérifier le créneau avant d'écrire ; ce sont toutefois des consignes, et non un chemin imposé par le code.

Le nombre d'étapes dépend donc de la note. Lors de mes tests du 13.12.2026, « lanniv est annulé » (note n° 10) a demandé trois appels au LLM. « lundi 24, maths éval » (note n° 2) en a demandé six, parce qu'il fallait trouver la date, lire l'horaire et poser une question. Le code garde cependant le contrôle sur trois points : le LLM ne dispose que de ces sept outils, il ne peut rien écrire dans l'agenda sans l'accord de l'étudiant, et il est arrêté après douze appels.

### Le trajet d'une note

Le [schéma du chapitre « Les outils de l'agent »](#fig-outils-vue-ensemble) montre les parties de l'agent et ce qu'elles échangent. Le tableau ci-dessous suit une note dans l'ordre, avec la fonction qui s'occupe de chaque étape.

```{list-table} Le trajet d'une note jusqu'à l'agenda
:header-rows: 1
:widths: 24 38 38

* - Étape
  - Terminal (fichier `agent.py`)
  - Telegram (fichier `telegram.py`)
* - 1\. La note arrive
  - la commande tapée contient la note et le moment où elle a été écrite
  - la fonction `attendre_reponse` reçoit le message et vérifie qui l'envoie
* - 2\. La conversation commence
  - la fonction `run_agent` reçoit la note et son moment
  - la même fonction reçoit en plus la fonction `demander` (étape 5)
* - 3\. Le LLM décide de la suite
  - le code appelle l'API d'OpenAI
  - identique
* - 4\. Le code lance l'outil choisi
  - la fonction `lancer_outil`
  - identique
* - 5\. L'agent parle à l'étudiant
  - la fonction `demander_terminal` affiche le texte et attend une réponse au clavier
  - la fonction `demander` envoie un message avec des boutons et attend la réponse
* - 6\. L'agenda change
  - un des trois outils d'écriture, par exemple `create_event`
  - identique
* - 7\. La conversation se termine
  - le programme s'arrête
  - le programme attend la note suivante
```

Les étapes 3 à 6 forment la boucle décrite plus bas : elles se répètent autant de fois qu'il le faut. L'étape 6 n'a lieu que si l'étudiant accepte l'écriture.

Ce tableau montre surtout ce qui ne change pas. Entre le terminal et Telegram, seules diffèrent l'arrivée de la note, la manière de parler à l'étudiant et la fin. Le LLM, la boucle et les outils ignorent par où la note est passée.

## Composants

D'après le cours de freeCodeCamp que j'ai suivi, tout agent est fait des cinq mêmes composants {cite}`freecodecamp_agents`. Le tableau suivant donne le nom de chacun dans mon code ; sauf pour les outils, tout est dans le fichier `agent.py`. Chaque composant est ensuite expliqué, le plus souvent avec un extrait du code.

```{list-table} Les cinq composants de l'agent
:header-rows: 1
:widths: 16 26 23 35

* - Composant
  - Son rôle
  - Dans mon agent
  - Nom dans le code
* - Le modèle
  - lire la conversation et décider de la suite
  - `gpt-6-luna`, par l'API d'OpenAI
  - les variables `MODELE` et `client`
* - Le *prompt* système
  - donner les règles à suivre et la date
  - un texte refait pour chaque note
  - la fonction `system_prompt`
* - Les outils
  - calculer, lire et écrire à la place du LLM
  - sept fonctions Python et leurs descriptions
  - le fichier `descriptions.py` et le dossier `outils`
* - La mémoire
  - garder ce qui s'est dit depuis le début de la note
  - une liste de messages
  - la liste `messages`
* - L'orchestration
  - relier les quatre autres
  - une boucle de douze tours au plus
  - les fonctions `run_agent` et `lancer_outil`
```

### Le modèle

Le LLM n'est appelé qu'à un seul endroit du code :

```python
reponse = client.chat.completions.create(
    model=MODELE, messages=messages, tools=TOOLS, reasoning_effort="none"
)
msg = reponse.choices[0].message
```

Les quatre paramètres disent tout ce que le LLM reçoit : le nom du modèle, la conversation complète, les descriptions des outils et un réglage qui désactive sa réflexion (le chapitre {doc}`choix` explique pourquoi). En retour, `msg` contient soit du texte (`msg.content`), soit une ou plusieurs demandes d'outils (`msg.tool_calls`). Si le LLM donne les deux, la boucle s'occupe des outils et le texte n'est pas montré à l'étudiant.

Passer à un modèle open source toucherait donc surtout cette partie du code, à condition que le fournisseur choisi accepte le même format d'appel. La boucle resterait la même ; il faudrait peut-être adapter le *prompt* système, voire ajouter des outils, si le modèle était moins performant.

### Le *prompt* système

La fonction `system_prompt` écrit la consigne générale que le LLM reçoit au début de chaque note. Ses règles portent sur sept points.

```{list-table} Ce que demande le *prompt* système
:header-rows: 1
:widths: 24 76

* - Sujet
  - Consigne donnée au LLM
* - Rôle
  - comprendre les notes rapides d'un étudiant et répondre en français
* - Dates
  - ne jamais les calculer : appeler l'outil `resolve_date` ou lire la liste des 14 prochains jours, écrite à la fin du *prompt* ; si aucun des deux ne convient, demander la date
* - Heures
  - pour un nouvel événement, demander l'heure si ni la note ni l'horaire ne la donne ; pour un déplacement, laisser le code garder la durée
* - Contradictions
  - poser une question courte, après avoir lu l'horaire des jours possibles
* - Conflits
  - vérifier le créneau avant de créer ou de déplacer un événement ; une évaluation pendant le cours de sa branche n'est pas un conflit
* - Recherche d'un événement
  - trouver son identifiant (l'uid) avec l'outil `list_events` avant de le modifier ou de le supprimer, sur les 14 prochains jours si la note ne dit pas quand il a lieu
* - Accord
  - ne pas demander la permission, puisque le code s'en charge ; après un refus, demander ce qu'il faut changer
```

Le code ajoute à la fin l'heure et le calendrier, calculés à partir du moment de la note. En voici un extrait pour la note n° 2, écrite le lundi 09.11.2026 à 12 h 40 (`[…]` remplace ce qui est coupé) :

```python
>>> print(system_prompt(datetime(2026, 11, 9, 12, 40)))
Tu es l'agent de planification d'un étudiant de collège.
[…]
Il est 12:40. Calendrier des prochains jours […]
- lundi 2026-11-09 (aujourd'hui)
- mardi 2026-11-10 (demain)
- mercredi 2026-11-11
[…]
```

### Les outils

Chaque outil existe en deux morceaux. Le premier est sa description, dans le fichier `descriptions.py` : c'est tout ce que le LLM connaît de lui. Voici celle de l'outil `get_timetable`, qui lit l'horaire de cours, un peu raccourcie :

```python
{
    "name": "get_timetable",
    "description": "Donne les cours de l'étudiant pour un jour […]",
    "parameters": {
        "type": "object",
        "properties": {
            "date": {"type": "string",
                     "description": "Le jour, au format AAAA-MM-JJ […]"},
        },
        "required": ["date"],
    },
}
```

Le second morceau est la fonction Python du dossier `code/outils/`, que le LLM ne voit pas. Entre les deux, la fonction `lancer_outil` fait la traduction. Elle transforme les textes du LLM en dates Python, ajoute ce qu'il n'a pas à fournir (la date du jour et le fichier de l'horaire fictif), lance la fonction, puis renvoie le résultat sous forme de texte. Une erreur devient elle aussi un texte, que le LLM peut lire pour corriger sa demande :

```python
>>> lancer_outil("resolve_date", {"numero": 24},
...              date(2026, 11, 9), demander_terminal)
'{"date": "2026-11-24", "jour": "mardi"}'
>>> lancer_outil("resolve_date", {"numero": 45},
...              date(2026, 11, 9), demander_terminal)
'Erreur : le numéro doit aller de 1 à 31'
```

Ajouter un outil, comme la recherche de créneaux libres prévue au palier 3, demande ainsi trois ajouts : une fonction, une description et quelques lignes dans `lancer_outil`. La boucle, elle, ne change pas.

### La mémoire

L'API d'OpenAI, telle que l'agent l'utilise, ne transmet rien au LLM d'un appel à l'autre : il ne sait que ce que le code lui renvoie[^journaux]. La mémoire de l'agent est donc une simple liste Python, `messages`, envoyée en entier à chaque tour. Chaque message y porte un rôle, qui dit de qui il vient.

```{list-table} Les quatre rôles d'un message
:header-rows: 1
:widths: 16 24 60

* - Rôle
  - Qui l'écrit
  - Ce qu'il contient
* - `system`
  - le code
  - le *prompt* système, une seule fois, au début
* - `user`
  - l'étudiant
  - la note, puis ses réponses aux questions de l'agent
* - `assistant`
  - le LLM
  - un texte pour l'étudiant ou une demande d'outil
* - `tool`
  - le code
  - le résultat d'un outil, avec le numéro de la demande à laquelle il répond (`tool_call_id`)
```

L'accord de l'étudiant n'y apparaît pas. Son « o » ou son refus s'adresse au code, qui agit en conséquence ; le LLM en voit seulement l'effet, un événement écrit ou un refus.

À la fin de la note, la liste disparaît. Ce qui doit durer se trouve dans l'agenda, que l'agent relit au besoin.

### L'orchestration

Deux fonctions relient ces composants. La fonction `run_agent` contient la boucle, décrite dans la section suivante. La fonction `lancer_outil` exécute les demandes du LLM, et c'est elle qui protège l'agenda, dès ses premières lignes :

```python
if nom in OUTILS_ECRITURE and not demander_accord(nom, args, demander):
    return "Refusé par l'étudiant : rien n'a été écrit dans l'agenda."
```

L'ensemble `OUTILS_ECRITURE` contient les noms des trois outils qui modifient l'agenda. Pour ceux-là, sans accord, la fonction s'arrête ici : l'appel à l'outil se trouve plus bas et n'est jamais atteint. Le LLM n'a aucun moyen de contourner ces lignes, puisqu'il ne peut agir que par `lancer_outil`.

## La boucle de l'agent

### Un tour de boucle

Un tour commence par un appel au LLM. Il se termine quand le code ajoute à la conversation le résultat d'un outil ou la réponse de l'étudiant. Le [schéma de la boucle](#fig-boucle-agent) en montre toutes les étapes.

Après chaque appel, le code ajoute la réponse du LLM à la conversation, puis regarde ce qu'elle contient. Trois cas sont possibles :

- **Un outil qui ne modifie rien.** Le code le lance aussitôt et ajoute son résultat à la conversation.
- **Un outil d'écriture.** Le code demande d'abord l'accord de l'étudiant. S'il accepte, l'agenda est modifié et le résultat rejoint la conversation ; sinon, c'est le message de refus.
- **Du texte.** Le code le montre à l'étudiant et attend. S'il répond, sa réponse rejoint la conversation ; s'il écrit « fin », tout s'arrête.

```{figure} figures/boucle-agent.*
:name: fig-boucle-agent
:width: 100%

La boucle de l'agent. Les outils « de lecture » sont les quatre qui ne modifient
rien, `resolve_date` compris.
```

Dans le troisième cas, le code ne cherche pas à savoir si le LLM pose une question ou annonce qu'il a terminé : il laisse toujours l'étudiant répondre. Ma première version s'arrêtait au contraire dès que le LLM écrivait du texte, comme dans les labos du séminaire. L'agent posait alors une question à laquelle on ne pouvait pas répondre. J'ai ajouté ce dialogue le 13.12.2026.

L'extrait suivant est la fonction `run_agent`, simplifiée : j'ai retiré l'affichage, le compteur de *tokens* et le traitement des arguments mal écrits.

```python
messages = [
    {"role": "system", "content": system_prompt(maintenant)},
    {"role": "user", "content": note},
]
for tour in range(1, max_tours + 1):          # douze tours au plus
    reponse = client.chat.completions.create(
        model=MODELE, messages=messages, tools=TOOLS,
        reasoning_effort="none",
    )
    msg = reponse.choices[0].message
    messages.append(msg)

    if not msg.tool_calls:                    # du texte pour l'étudiant
        texte = demander(f"Agent : {msg.content}", {"fin": "Terminer"})
        if texte.strip().lower() in ("", "fin"):
            return msg.content
        messages.append({"role": "user", "content": texte})
        continue                              # tour suivant

    for tc in msg.tool_calls:                 # un ou plusieurs outils
        args = json.loads(tc.function.arguments)
        resultat = lancer_outil(tc.function.name, args,
                                maintenant.date(), demander)
        messages.append(
            {"role": "tool", "tool_call_id": tc.id, "content": resultat}
        )
print("Arrêt : trop de tours.")
```

Dans cet extrait, `demander` est la fonction qui parle à l'étudiant : elle lui montre un texte et renvoie sa réponse. `run_agent` la reçoit au lancement. Dans le terminal, c'est la fonction `demander_terminal`, qui lit le clavier avec `input()` ; sur Telegram, c'est la fonction `demander` du fichier `telegram.py`, qui envoie un message et attend la réponse.

La seconde boucle `for`, à l'intérieur de la première, sert quand le LLM demande plusieurs outils à la fois : le code les lance l'un après l'autre avant de le rappeler. Sur Telegram, une troisième boucle entoure le tout, avec une note à chaque passage.

### Une note suivie tour par tour

Voici ce qui s'est passé le 23.12.2026 dans le terminal avec la note n° 2, « lundi 24, maths éval », écrite le lundi 09.11.2026 à 12 h 40. Pour novembre 2026, l'agenda ne contenait que les trois événements de départ de mes tests : deux entraînements de foot (les 10 et 12.11) et l'anniversaire de Léo (le 15.11). Rien n'y était prévu le 24. La dernière colonne donne le nombre de *tokens* (les morceaux de texte que traite un LLM) envoyés à chaque tour.

```{list-table} La note n° 2, tour par tour
:header-rows: 1
:widths: 8 30 42 20

* - Tour
  - Le LLM répond
  - Le code
  - *Tokens* envoyés
* - 1
  - `resolve_date`, pour le numéro 24
  - calcule la date : mardi 24.11.2026
  - 1 754
* - 2
  - `get_timetable`, pour le 24.11
  - lit l'horaire fictif : maths de 8 h 15 à 9 h 50, puis deux autres cours
  - 1 800
* - 3
  - une question
  - la montre à l'étudiant, qui répond « ah oui mardi »
  - 1 909
* - 4
  - `check_conflicts`, de 8 h 15 à 9 h 50
  - trouve le cours de maths
  - 1 977
* - 5
  - `create_event`, « Évaluation de maths »
  - demande l'accord, reçoit « o » et écrit dans l'agenda
  - 2 062
* - 6
  - « L'évaluation de maths est ajoutée […] »
  - montre le texte à l'étudiant, qui répond « fin »
  - 2 155
```

Les exemples qui suivent montrent les fonctions Python lancées à chaque tour et leur résultat, coupé à la ligne quand il est trop long. `HORAIRE_FICTIF` désigne le fichier de l'horaire fictif, et la fonction `moment` transforme le texte écrit par le LLM en une date et une heure que Python comprend.

**Tours 1 et 2 : le LLM cherche ce qui lui manque.** Il ne calcule pas la date, il la demande. Le résultat contredit la note, puisque le 24 est un mardi. Le LLM lit donc l'horaire de ce jour avant de poser sa question.

```python
>>> resolve_date(24, date(2026, 11, 9))
{'date': '2026-11-24', 'jour': 'mardi'}
>>> get_timetable(date(2026, 11, 24), HORAIRE_FICTIF)
[{'debut': '08:15', 'fin': '09:50', 'cours': 'Maths'},
 {'debut': '10:10', 'fin': '10:55', 'cours': 'Anglais'},
 {'debut': '13:30', 'fin': '15:05', 'cours': 'Histoire'}]
```

**Tour 3 : la question à l'étudiant.** Le LLM ne demande aucun outil ; il écrit :

> Le 24 novembre 2026 tombe un mardi, pas un lundi. Voulais-tu dire lundi 23 novembre ou mardi 24 novembre pour l'évaluation de maths ? Le cours de maths a lieu mardi de 8 h 15 à 9 h 50.

La question est utile, mais incomplète. Le *prompt* demande de lire l'horaire de tous les jours possibles, et le LLM n'a lu que celui du mardi. Il ne signale donc pas que, dans l'horaire fictif, le lundi 23 a lui aussi un cours de maths, aux mêmes heures. La réponse de l'étudiant, « ah oui mardi », rejoint la conversation avec le rôle `user`, comme la note. Le LLM comprend ces trois mots parce qu'il reçoit de nouveau tout ce qui précède.

**Tour 4 : la vérification du créneau.** L'outil trouve un chevauchement :

```python
>>> check_conflicts(moment("2026-11-24T08:15"), moment("2026-11-24T09:50"),
...                 horaire=HORAIRE_FICTIF)
[{'type': 'cours', 'titre': 'Maths', 'debut': '08:15', 'fin': '09:50'}]
```

Le LLM le laisse passer, car le *prompt* lui dit qu'une évaluation a lieu pendant le cours de sa branche.

**Tour 5 : l'accord.** Le LLM demande `create_event`, mais rien n'est encore écrit : `lancer_outil` affiche la demande et attend. Ici, l'étudiant répond au code, et non au LLM. Après « o », la fonction est lancée :

```python
>>> create_event("Évaluation de maths", moment("2026-11-24T08:15"),
...              moment("2026-11-24T09:50"))
{'cree': 'Évaluation de maths', 'uid': '0fa17589-…'}
```

Après un refus, l'agent ne se serait pas arrêté : le LLM aurait reçu le message de refus à la place de ce résultat, et le tour suivant aurait commencé.

**Tour 6 : la conclusion.** Le LLM annonce que l'évaluation est ajoutée. L'étudiant pourrait encore demander un changement ; il écrit « fin ». La conversation compte alors treize messages : le *prompt* système, la note, la réponse de l'étudiant, six messages du LLM et quatre résultats d'outils.

Cette note a demandé 11 657 *tokens* en entrée et 216 en sortie, soit 0,0013 dollar. La dernière colonne du tableau montre d'où vient ce total. Le *prompt* système, les descriptions des outils et la note comptent déjà 1 754 *tokens* au premier tour, et ils sont renvoyés à chacun des six appels : à eux seuls, ils représentent environ 90 % de l'entrée. La suite de la conversation n'ajoute qu'environ 1 100 *tokens* sur les six tours.

### Comment la boucle s'arrête

La boucle peut s'arrêter de trois manières.

```{list-table} Les trois manières d'arrêter la boucle
:header-rows: 1
:widths: 22 39 39

* - Cause
  - Dans le terminal
  - Sur Telegram
* - L'étudiant termine
  - il écrit « fin » ou appuie seulement sur Entrée ; le programme affiche le coût et s'arrête
  - il écrit « fin » ou appuie sur « Terminer » ; le bot attend la note suivante
* - Douze tours ont passé
  - le programme affiche « Arrêt : trop de tours. »
  - le bot le dit et conseille de regarder l'agenda, puis attend la note suivante
* - OpenAI ne répond pas
  - le programme s'arrête avec une erreur
  - le bot le dit, abandonne la note et attend la suivante
```

Une erreur dans un outil, en revanche, n'arrête rien : elle est renvoyée au LLM comme un résultat.

La limite de douze tours compte les appels au LLM, y compris ceux qui aboutissent à une question, et non les outils. Le code ne traite pas le douzième tour à part. Si le LLM y demande une écriture et que l'étudiant l'accepte, l'événement est bien écrit, mais le LLM n'en reçoit jamais le résultat et ne peut pas le confirmer. C'est pourquoi le bot conseille alors de regarder l'agenda. De même, une réponse donnée à une question du douzième tour n'est plus envoyée au LLM. Les notes réussies que j'ai relevées ont demandé dix tours au plus ; la limite, elle, a servi le 19.12.2026, pendant la coupure d'Internet décrite dans le chapitre {doc}`outils`.

[^depot]: Un dépôt (*repository*) est le dossier d'un projet dont le logiciel Git garde tout l'historique. Celui-ci, qui contient le code de l'agent et mon journal de travail, est privé.

[^journaux]: Il s'agit de la mémoire du LLM. OpenAI, de son côté, conserve en général les échanges jusqu'à 30 jours pour repérer les abus {cite}`openai_donnees`.
