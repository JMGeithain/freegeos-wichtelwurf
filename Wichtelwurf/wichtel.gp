##############################################################################
#
#  PROJEKT:   Wichtelwurf 1.0.5 fuer FreeGEOS
#  DATEI:     wichtel.gp  -  Geode-Parameter fuer den GLUE-Linker
#
##############################################################################

name     wichtel.app
longname "Wichtelwurf"

# Kennung WIWU mit eigener Hersteller-ID 16506 (Programm und Icon)
tokenchars "WIWU"
tokenid    16506

type   appl, process, single
class  WProcessClass
appobj WApp

heapspace 6000
stack     4000

library geos
library ui
library ansic
library sound

resource AppResource  ui-object
resource Interface    ui-object
# Das Spielfeld laeuft im UI-Thread; der Prozess-Thread spielt die Klaenge.
resource Content      ui-object
resource ICONRESOURCE ui-object
resource StringsUI    lmem read-only shared
# Bilder, erzeugt von tools/make_sprites.py: A = 256 Farben, B = 16 Farben.
# Viele kleine Bloecke: GEOS laedt nur, was gerade zu sehen ist, und kann
# jeden Block einzeln wieder aus dem Speicher werfen.
# Die Zeilen zwischen den Marken schreibt das Werkzeug selbst.
# >>> Bilder
resource SprA0        lmem read-only shared
resource SprA1        lmem read-only shared
resource SprA2        lmem read-only shared
resource SprA3        lmem read-only shared
resource SprA4        lmem read-only shared
resource SprA5        lmem read-only shared
resource SprA6        lmem read-only shared
resource SprA7        lmem read-only shared
resource SprA8        lmem read-only shared
resource SprA9        lmem read-only shared
resource SprA10       lmem read-only shared
resource SprA11       lmem read-only shared
resource SprA12       lmem read-only shared
resource SprA13       lmem read-only shared
resource SprB0        lmem read-only shared
resource SprB1        lmem read-only shared
resource SprB2        lmem read-only shared
resource SprB3        lmem read-only shared
resource SprB4        lmem read-only shared
resource SprB5        lmem read-only shared
resource SprB6        lmem read-only shared
resource SprB7        lmem read-only shared
resource SprB8        lmem read-only shared
# <<< Bilder
resource LandCode     code read-only shared
resource DrawCode     code read-only shared
resource LogicCode    code read-only shared

export WApplicationClass
export WContentClass
export WFieldClass
