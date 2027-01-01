# Wichtelwurf 1.0.5 für FreeGEOS

> **Version 1.0.5** (30. Dezember 2026): Alle selbst gezeichneten Texte der Oberfläche (Anzeigeleiste, Titel-, Pause- und Ergebnistafel, Punktzahlen) stehen jetzt in der Systemschrift Berkeley statt URW Sans, für bessere Lesbarkeit. Berkeley ist eine Bitmap-Schrift mit festen Größen (9/10/12/14/18 Punkt); gewünschte Größen werden auf die nächste vorhandene abgerundet. Das Fenster ist jetzt frei skalierbar bis bildschirmfüllend (Seitenverhältnis bleibt, graue Ränder möglich). Spiel, Hilfe und Info-Fenster (mit der Zeile „Programmiert mit Hilfe von KI (Muse, ChatGPT und Claude)“) sonst unverändert. Lokal, nichts hochgeladen; Johannes' Retest entscheidet.

> **Version 1.0.4** (30. Dezember 2026): Ursache der Schraffur im Info-Fenster behoben: Der GString des Info-Logos (`Wichtelwurf/wlogo.goh`) fehlte die Endemarke `GSEndString()` (die Programmsymbole hatten sie schon; Maske/`BMT_MASK` war vorhanden, Logo bleibt transparent). Nur diese eine Zeile im Logo plus Versionsnummer geändert, sonst unverändert; die Zeile „Programmiert mit Hilfe von KI (Muse, ChatGPT und Claude)“ steht weiter im Info-Fenster. Lokal, nichts hochgeladen; Johannes' Retest entscheidet.

> **Version 1.0.3** (28. Dezember 2026): Info-Fenster um die Zeile „Programmiert mit Hilfe von KI (Muse, ChatGPT und Claude)“ ergänzt; sonst unverändert. Lokal, nichts hochgeladen.

Freche Wichtel necken ein verschneites Bergdorf, und du wirfst 90 Sekunden
lang mit Schneebällen zurück. FreeGEOS-Fassung von
[Wichtelwurf für GeoWorks 1](https://github.com/JMGeithain/geoworks-1-wichtelwurf)
mit neu gezeichneten Figuren, mehr Bewegung und echter GEOS-Oberfläche.

![Spiel in FreeGEOS](bilder/wichtelwurf.gif)

| Titel | Ergebnis |
|---|---|
| ![Titel](bilder/titel.png) | ![Ergebnis](bilder/ergebnis.png) |

VGA 640 x 480 mit 16 Farben:

![VGA](bilder/vga-16-farben.png)

## Installation

`fertig/wichtel.geo` in den Ordner `WORLD` kopieren und **Wichtelwurf** öffnen.
`wichtelec.geo` ist die Fehlerprüf-Version.

## Regeln

| Ziel | Punkte |
|---|---|
| Wichtel am Ballon | 10 |
| Wichtel auf dem Schlitten | 15 |
| Wichtel im Versteck | 20 |
| kleiner Wichtel in der Ferne (Ballon, Ski) | 25 |
| Eilpost-Eule | −25 |
| alle fünf Laternen angezündet | 100 |
| Schneemann, einmal je Spiel | 5 Sekunden mehr |

Der Ball fliegt eine Drittelsekunde: vorhalten! Ab dem fünften Treffer in Folge
zählt jeder doppelt.

| Eingabe | Wirkung |
|---|---|
| Klick | Schneeball werfen |
| Leertaste, Klick in die Leiste | nachfüllen |
| P, Esc | Pause / weiter |
| N, F2 | neues Spiel |

Wechselst du in ein anderes Programm, macht das Spiel von selbst Pause.
*Optionen*: Töne, Schneefall, 16 oder viele Farben, Bestenliste löschen.
Alles steht in `GEOS.INI` unter `[Wichtelwurf]`.

## Quelltext

| Datei | Inhalt |
|---|---|
| `wichtel.goc` | Klassen, Menüs, Dialoge, Zustand, Nachrichten – **hier anfangen** |
| `wlogik.goh` | Spielregeln: Wichtel erscheinen, bewegen sich, Treffer |
| `wbild.goh` | Figuren, Leiste und Tafel zeichnen, ohne Flackern |
| `wland.goh` | die Landschaft, gemalt mit GEOS-Grafikbefehlen |
| `wklang.goh` | Klänge |
| `wsprite.goh` | alle Figuren als GEOS-Bitmaps, erzeugt von `tools/make_sprites.py` |
| `wicon.goh` | Programmsymbol, erzeugt von `tools/make_icon.py` |

30 Schritte je Sekunde; langsame Rechner lassen Bilder aus, das Spiel bleibt
gleich schnell. Je Bild werden nur die geänderten Rechtecke erneuert. Alle Texte
liegen in Ressourcen und lassen sich im ResEdit übersetzen. Kennung `WIWU`,
Hersteller-ID 16506.

Figuren neu zeichnen (Python mit numpy und pillow):

```
python3 tools/make_sprites.py
python3 tools/make_icon.py
```

![Figuren](bilder/figuren.png)

## Bauen

```
copy Wichtelwurf %LOCAL_ROOT%\Appl\Wichtelwurf
cd %LOCAL_ROOT%\Appl\Wichtelwurf
mkmf
pmake depend
pmake wichtelec.geo
pmake wichtel.geo
```

## Geprüft

In FreeGEOS (CI-latest, Dezember 2026) unter DOSBox 0.74: 800 x 600 mit 64K und
256 Farben, VGA 640 x 480 mit 16 Farben, dazu die Fehlerprüf-Version auf dem
Fehlerprüf-Kernel. Noch nicht angehört: die Klänge (Testrechner ohne Ton).

2026 © Johannes Möller, Syhra – Apache-Lizenz 2.0

## Echte GeoWrite-Hilfe (25. Dezember 2026)

Aus `hilfe/wichtelwurf.txt` wurde die compilierte Hilfedatei `fertig/WICHTH.000` („Wichtelwurf Hilfe“) erzeugt (mit `tools/hilfe.py`; Inhaltsverzeichnis mit blauen Pfeilen). Sie gehört nach `USERDATA\HELP`; F1 bzw. das Fragezeichen öffnet sie.  Nur eine Sprachfassung mit demselben Langnamen darf dort liegen.

## Version 1.0.2 (25. Dezember 2026)

F1 löst die Hilfe nicht mehr selbst aus (`HelpSendHelpNotification` aus dem beweglichen Code-Segment konnte nach dem Verschieben von Ressourcen mit KR-09 abstürzen, wie bei GeoWeihnacht 1.3). F1 geht jetzt wie eine unbekannte Taste an die Oberfläche weiter, die sie über `ATTR_GEN_HELP_FILE` („Wichtelwurf Hilfe“) und `ATTR_GEN_HELP_CONTEXT "TOC"` am Hauptfenster öffnet – derselbe Weg wie der Fragezeichen-Knopf, kein Doppel-Öffnen. In Basebox geprüft (F1 und Fragezeichen öffnen das Inhaltsverzeichnis, Thema und Schließen gehen, Kernfunktion läuft; Screenshot `bilder/hilfe.png`, Rot/Blau der Aufnahme korrigiert). Noch nicht hochgeladen.
