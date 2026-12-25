# Wichtelwurf für FreeGEOS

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
liegen in Ressourcen und lassen sich im ResEdit übersetzen; geschrieben werden
sie in der Systemschrift (`[ui]`, `fontid` und `fontsize`, höchstens 12 Punkt). Kennung `WIWU`,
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
