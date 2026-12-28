# Data format

One JSON file per kind of INI file in `data/files/<id>.json`; the ids and the paths they stand for are in
`data/filetypes.json`. Keys that several sections share are in `data/common/<id>.json`.

## File

```json
{
  "id": "weaponmoddb",
  "title":   {"en": "Weapon modifiers", "de": "Waffen-Modifikatoren"},
  "summary": {"en": "What the file is for.", "de": "Wozu die Datei dient."},
  "found":   {"en": "How the game finds it.", "de": "Wie das Spiel sie findet."},
  "sections": [ ... ]
}
```

## Section

| Field | |
|---|---|
| `name` | section name as usually written |
| `aliases` | other section names with exactly the same keys |
| `summary` | what one section describes |
| `order` | only if the order of keys or sections matters to the game: what has to come before what |
| `include` | list of ids from `data/common` whose keys are valid here too |
| `keys` | list of keys, in the order one would write them |
| `example` | short, made-up example. Never text copied from the game files |
| `status` | `ignored` if the game never reads the section |

## Key

| Field | |
|---|---|
| `name` | as usually written. `*` stands for free names (then `label` says what they are) |
| `aliases` | other spellings the game reads into the same field, or numbered variants (`ship_sml_02`) |
| `summary` | what the key does, for a modder |
| `values` | the comma separated values in their order, see below. Leave out if the value is not read |
| `list` | `true` if the last value may be repeated on the same line any number of times |
| `repeat` | what several lines with this key do: `append` (all count), `last` or `first` (only that one counts). Leave out if one line is the rule and nothing is known |
| `required` | `true` if the section does not work without it |
| `notes` | pitfalls: limits, conversions, order, differences between client and server |
| `status` | leave out for normal keys. `ignored`: the game does not use the value. `unclear`: read, but the effect is not known, or guessed from the name |
| `source` | places in the decompiled source, `src/Common/common_universe.cpp#L349`. At least one for every key that is not `ignored` |

## Value

| Field | |
|---|---|
| `type` | `text`, `int`, `float`, `bool`, `nickname`, `path`, `enum`, `ids` (number of a text in the resource DLLs), `flag` (no value needed) |
| `of` | for `nickname`: what it names, e.g. `system`, `faction`, `equipment`, `solar`, `zone`, `sound`, `effect` |
| `label` | short name of the value, needed if there is more than one |
| `default` | what the game uses if the value is missing, as text |
| `min`, `max` | only limits the game enforces |
| `unit` | `s`, `m`, `m/s`, `deg`, `deg/s`, `0-255`, `%` … |
| `options` | for `enum`: `[{"value": "SPHERE", "en": "…", "de": "…"}]`; the texts can be left out if the name says it all |
| `optional` | `true` if it can be left out. If the word that follows is none of the `options`, it belongs to the next value |
| `open` | `true` for an `enum` that also takes something else, usually a number (`notes` says what) |

All texts are `{"en": "…", "de": "…"}`.

## Texts

- For modders, not for C++ programmers: say what changes in the game. No function names, no addresses, no field names.
- Short. One sentence is often enough. No repeating of the key name in other words: if the effect is only guessed
  from the name, say so with `"status": "unclear"`.
- German with real umlauts; keep the usual English terms of the modding scene (Nickname, Loadout, Hardpoint, Infocard).
- Facts come from the public source and from counting the original files. Do not copy texts from wikis or forums.

# Help articles

`help/articles/en/<id>.json` and `help/articles/de/<id>.json`, one file per language with the same blocks in the same
order. Ids start with `atlas.` for a tool of FLAtlas and with `modding.` for a topic of modding.

| Field | |
|---|---|
| `id`, `language` | as in the file name and folder |
| `title`, `summary` | heading and one sentence, both also searched |
| `category` | group in the list |
| `tags` | words for the search |
| `contexts` | names under which FLAtlas asks for the article with F1. Each belongs to one article only |
| `blocks` | the text, see below. All except `reference` and `related` can have a `title` |

| Block | |
|---|---|
| `paragraph` | `text`; `` `code` `` in backticks |
| `checklist` | `items`: list of sentences |
| `file-map` | `items`: `{"path": "DATA/…", "purpose": "…"}` |
| `code` | `language`, `text`. Short, made-up examples, never text copied from the game files |
| `reference` | `places`: links into the INI reference, `system`, `system/Zone` or `system/Zone/path_label`. The page there links back |
| `related` | `articleIds`: other articles |

Button names are written as the interface of FLAtlas shows them in that language.

FLAtlas looks for a new version of the help on the website at every start. The copy that comes with the program is
renewed with `scripts/sync_help.py` in the FLAtlas repository.

`help/videos.json` lists the videos: `youtube` and `title` per language, `length`, and the `articles` that show the link.
