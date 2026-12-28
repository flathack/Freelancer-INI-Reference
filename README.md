# Freelancer INI Reference

What every section and key in the INI files of *Freelancer* (2003) does: meaning, valid values, order, limits and
pitfalls, in English and German. For everyone who makes mods. ([Deutsch](README.de.md))

Also the home of the [guides](https://flathack.github.io/Freelancer-INI-Reference/en/help.html): how to build systems,
bases, factions and more, by hand and with FLAtlas.

**Read it here: <https://flathack.github.io/Freelancer-INI-Reference/>**

Both are built into [FLAtlas](https://github.com/flathack/FLAtlas-V2): it explains the key at the cursor, points out keys
and values the game does not know, and opens the matching guide with F1. This repository is the only place where the
texts are maintained; FLAtlas downloads them from here.

## Where the knowledge comes from

- The [decompiled source](https://github.com/FreelancerDecomp/Freelancer-Decomp) of the game: which keys it reads and
  what it does with them. Every key links to the lines.
- Counting the original files: how often a key is used, with which values and in which order.

It describes the original game. Mods with their own DLLs can know more keys. Entries marked *effect not certain* are
guesses from the name or the code; corrections are welcome, best with a test in the running game.

## Structure

| | |
|---|---|
| `data/filetypes.json` | the kinds of INI files and their paths |
| `data/files/*.json` | one file per kind, in the format described in [FORMAT.md](FORMAT.md) |
| `data/common/*.json` | keys that several sections share |
| `help/articles/en`, `de` | the guides and the help of FLAtlas, one file per article and language |
| `help/videos.json` | the videos and the articles they belong to |
| `generated/` | made by the tools: names the source reads, counts of the original files. Do not edit by hand |
| `tools/`, `web/` | checks and the website |

## Contribute

Change a JSON file in `data/` or `help/` and open a pull request, or open an issue. Only needs Python 3:

```sh
python3 tools/check.py                                   # format, translations, complete coverage
python3 tools/check.py --source ../Freelancer-Decomp     # also the places in the source
python3 tools/build.py                                   # writes the website to site/
```

Please do not copy texts from wikis, forums or the game files.

## For programs

`index.json` on the website names the current version, size and SHA-256 of `reference.json`, which contains everything
in one file. `help/guide-index.json` lists the guides with their checksums. New fields may be added; `schema` changes if programs have to adapt.

## Licence

[CC BY 4.0](LICENSE): use, change and share it freely, also commercially, as long as you name the source, for example
"Freelancer INI Reference by flathack, CC BY 4.0" with a link to this repository. The videos are not part of it.

*Freelancer* is a trademark of Microsoft. This project is not affiliated with Microsoft or Digital Anvil and contains
no files of the game.
