# ADR 002 — Dispatch par regex en V0, LLM en V1

Statut : accepté — 2026-06-30

## Contexte

Le cahier des charges V0 précise que ce n'est **pas** le LLM qui choisit l'outil :
le mapping question → outil se fait par **regex Python**, et la question doit
contenir explicitement le nom de l'outil et ses paramètres.

## Décision

Définir une petite **grammaire de commandes** explicite, parsée par regex dans
`app/services/command_parser.py`, qui produit un objet `Command` :

```
plan from <O> to <D> stops <c1,c2> detour <min>
route from <O> to <D>
places <catégorie> near <lieu>
geocode <lieu>
```

Le `ToolDispatcher` consomme une `Command` (peu importe son origine) et exécute
l'outil correspondant.

## Conséquences

- **Frontière nette** entre « comprendre la demande » (parser) et « agir »
  (dispatcher + services). Le parser est purement testable, sans réseau.
- **Robustesse** : catégories normalisées via une table de synonymes (FR/EN),
  erreurs explicites (`CommandParseError` → HTTP 400).

## Évolution V1

Le LLM remplacera (ou précédera) `parse_command` : il produira la même
`Command` à partir d'une phrase libre du type
« Je vais de Paris à Lyon, je veux une station-service et un resto avec moins de
20 min de détour ». Le reste du système (dispatcher, planner, API, frontend) ne
change pas. C'est précisément l'intérêt d'avoir isolé l'étape d'analyse.
