# Introduction

## Présentation du projet

Un étudiant doit régulièrement mettre son agenda à jour : une évaluation annoncée en classe, un devoir à rendre, un rendez-vous chez le dentiste. Il faut noter chaque information au bon endroit, la comparer à l'horaire de cours, puis s'organiser en conséquence. Je fais ce travail à la main plusieurs fois par semaine.

Ce travail de maturité présente un agent IA qui s'en charge. L'étudiant écrit une note rapide, par exemple « lundi 24, maths éval », dans le terminal de son ordinateur ou dans la messagerie Telegram. L'agent lit la note, consulte l'agenda et l'horaire de cours, pose une question si une information manque, puis propose un événement. Il n'écrit rien dans l'agenda sans l'accord de l'étudiant.

Quatre mots reviennent dans tout le document :

- **LLM** (*large language model*, grand modèle de langage) : le modèle d'IA qui lit la note et rédige les réponses.
- **Outil** : une fonction du code que le LLM peut demander à utiliser, par exemple pour calculer une date ou lire l'agenda.
- **Agent** : un programme dans lequel le LLM choisit lui-même, étape par étape, les outils dont il a besoin pour accomplir une tâche.
- **API** (*application programming interface*, interface de programmation) : le moyen par lequel un programme en utilise un autre. Mon agent interroge ainsi, par Internet, un LLM d'OpenAI.

D'autres assistants d'agenda à IA existent déjà ; le chapitre {doc}`motivation` en compare deux avec mon agent. L'intérêt de ce travail se trouve surtout dans la question qu'il pose.

## Objectifs du travail

Cette question est la suivante :

> **Un agent de planification avec un LLM souverain peut-il transformer les notes d'un étudiant en événements, puis proposer des créneaux adaptés à son agenda, et à quel point sa justesse, son temps de réponse et son coût sont-ils comparables à ceux d'un LLM fermé ?**

Un LLM est *souverain* si son utilisateur garde le contrôle : il sait où ses données sont traitées et quelle loi s'y applique, et il peut changer d'hébergeur en gardant le même LLM. Un LLM *fermé*, comme ceux d'OpenAI, ne fonctionne que chez les fournisseurs choisis par l'entreprise qui l'a créé.

Pour répondre à cette question, je construis l'agent en plusieurs étapes, que j'appelle des *paliers* : gérer l'agenda à partir d'une note, recevoir les notes du téléphone, proposer des créneaux de révision, puis remplacer le LLM fermé par un modèle souverain. Dans cette version intermédiaire, les deux premiers fonctionnent, avec un agenda de test et un horaire de cours fictif. Les deux autres viendront ensuite, et la version finale contiendra la comparaison et la conclusion. La section {ref}`progression` présente tous les paliers et leur état.

## Technologies et prérequis

L'agent est écrit en Python. Il enregistre les événements dans Radicale, un petit serveur d'agenda qui tourne sur l'ordinateur et s'installe avec les bibliothèques de l'agent. Il lit l'horaire de cours dans un fichier au format iCalendar. Le chapitre {doc}`choix` justifie ces choix.

Pour lancer l'agent, il faut un ordinateur sous macOS, Linux ou Windows (avec WSL, le sous-système Linux de Windows), une connexion à Internet et une clé de l'API d'OpenAI. Telegram est facultatif. Il suffit de savoir taper des commandes dans un terminal : le chapitre {doc}`outils` contient un guide d'installation par étapes. Pour comprendre le code, des bases en Python sont nécessaires ; les notions propres aux agents IA sont expliquées au fil du texte.

## Organisation du document

Le chapitre {doc}`motivation` présente la tâche à automatiser, les solutions existantes, les critères de réussite et mes raisons de choisir ce sujet. Le chapitre {doc}`architecture` montre comment l'agent traite une note, du premier message à l'événement dans l'agenda. Le chapitre {doc}`choix` explique pourquoi j'ai retenu ces technologies et comment le travail est partagé entre le LLM et le code. Le chapitre {doc}`outils` documente les sept outils de l'agent, puis son installation. Enfin, le chapitre {doc}`usage-ia` précise ce que l'IA a fait dans ce travail et ce que j'ai fait moi-même.
