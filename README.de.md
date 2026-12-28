# Freelancer-INI-Referenz

Was jede Sektion und jeder Key in den INI-Dateien von *Freelancer* (2003) bewirkt: Bedeutung, gültige Werte,
Reihenfolge, Grenzen und Fallstricke, auf Deutsch und Englisch. Für alle, die Mods bauen. ([English](README.md))

Hier sind auch die [Anleitungen](https://flathack.github.io/Freelancer-INI-Reference/de/help.html) zu Hause: Systeme,
Basen, Fraktionen und mehr bauen, von Hand und mit FLAtlas.

**Hier lesen: <https://flathack.github.io/Freelancer-INI-Reference/>**

Beides steckt auch in [FLAtlas](https://github.com/flathack/FLAtlas-V2): Es erklärt den Key am Cursor, weist auf Keys und
Werte hin, die das Spiel nicht kennt, und öffnet mit F1 die passende Anleitung. Gepflegt werden die Texte nur in diesem
Repository; FLAtlas lädt sie von hier.

## Woher das Wissen kommt

- Aus dem [dekompilierten Quellcode](https://github.com/FreelancerDecomp/Freelancer-Decomp) des Spiels: welche Keys es
  liest und was es damit macht. Jeder Key verweist auf die Zeilen.
- Aus dem Auszählen der Originaldateien: wie oft ein Key vorkommt, mit welchen Werten und in welcher Reihenfolge.

Beschrieben ist das Originalspiel. Mods mit eigenen DLLs können mehr Keys kennen. Einträge mit *Wirkung nicht sicher*
sind aus dem Namen oder dem Code geschlossen; Korrekturen sind willkommen, am besten mit einem Test im laufenden Spiel.

## Mitmachen

Eine JSON-Datei in `data/` oder `help/` ändern und einen Pull Request öffnen, oder ein Issue anlegen. Das Format steht in
[FORMAT.md](FORMAT.md). Es genügt Python 3:

```sh
python3 tools/check.py     # Format, Übersetzungen, Vollständigkeit
python3 tools/build.py     # schreibt die Website nach site/
```

Bitte keine Texte aus Wikis, Foren oder den Spieldateien kopieren.

## Lizenz

[CC BY 4.0](LICENSE): frei nutzen, ändern und weitergeben, auch kommerziell, solange die Quelle genannt wird, zum Beispiel
„Freelancer INI Reference by flathack, CC BY 4.0“ mit einem Link auf dieses Repository. Die Videos gehören nicht dazu.

*Freelancer* ist eine Marke von Microsoft. Dieses Projekt steht in keiner Verbindung zu Microsoft oder Digital Anvil und
enthält keine Dateien des Spiels.
