#!/usr/bin/env python3
"""Programmsymbol von Wichtelwurf: ein Wichtel hinter einem Schneewall,
dem ein Schneeball entgegenfliegt. Benutzt die Zeichenfunktionen aus
make_sprites.py.

Erzeugt Wichtelwurf/wicon.goh (64x40, 48x30, 32x20, 15x15 - 4 Bit mit
Maske), icon/wichtelwurf-64x40.pcx zum Nachbearbeiten im Icon-Editor und
icon/vorschau.png.   Aufruf: python3 tools/make_icon.py
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
from pathlib import Path
from PIL import Image
import numpy as np
import make_sprites as ms

def icon(w, h):
    s = h/40; c = ms.C(w, h); L = lambda *v: [q*s for q in v]
    if w == 15:                                 # Werkzeug: nur der Kopf
        ms.head(c, 6.8, 10.4, .43, tip=1); return c.small16()
    ms.head(c, 23*s, 26*s, .88*s, tip=3, look=1)
    c.ell(*L(22,41,24,7), ms.WHITE, ms.EDGE); c.ell(*L(46,42,17,6), ms.WHITE, ms.EDGE); c.rect(*L(8,37,56,40), ms.WHITE)
    c.line(L(12,38,30,38.6), 1.2*s, ms.SHADE)
    for p in ((36,7,41,9), (35,14,40,14), (37,21,42,19)): c.line(L(*p), max(1.2*s,.8), ms.EDGE)
    c.ell(*L(52,14,8,8), ms.WHITE, ms.PANTS); c.d.arc(c.b(L(46,8,58,20)), 0, 100, fill=ms.SHADE, width=int(16*s))
    return c.small16()

def raw(p):
    """unkomprimiertes 4-Bit-Bitmap mit Maske, je Zeile Maske und Punkte"""
    out = []; h, w = p.shape
    for r in p:
        out += [int(''.join('1' if v >= 0 else '0' for v in r[x:x+8]).ljust(8,'0'),2) for x in range(0,w,8)]
        v = [max(int(q),0) for q in r]+[0]*(w&1); out += [v[i]<<4|v[i+1] for i in range(0,len(v),2)]
    return out

root = Path(__file__).resolve().parent.parent
out = ['/* Erzeugt von tools/make_icon.py - Wichtelwurf-Symbol (Wichtel, Schneeball) */\n\n']; pics = []
for name,size,style,w,h in (('WLargeIconMoniker','large','icon',64,40),('WSmallIconMoniker','standard','icon',48,30),
                            ('WTinyIconMoniker','tiny','icon',32,20),('WMiniIconMoniker','tiny','tool',15,15)):
    p = icon(w,h); pics.append(p); d = raw(p)
    out.append('@visMoniker %s = {\n    size = %s;\n    style = %s;\n    aspectRatio = normal;\n    color = color4;\n'
               '    cachedSize = %d, %d;\n    gstring {\n\tGSDrawBitmapAtCP(%d),\n\tBitmap(%d, %d, BMC_UNCOMPACTED, (BMF_4BIT | BMT_MASK)),\n'
               '%s,\n\tGSEndString()\n    }\n}\n\n'%(name,size,style,w,h,len(d)+6,w,h,
               ',\n'.join('\t\t'+', '.join('0x%02x'%v for v in d[i:i+16]) for i in range(0,len(d),16))))
(root/'Wichtelwurf/wicon.goh').write_text(''.join(out), newline='\n')
im = Image.fromarray(np.where(pics[0] < 0, 15, pics[0]).astype(np.uint8), 'P'); im.putpalette(sum(map(list,ms.EGA),[])+[0]*720)
im.save(root/'icon/wichtelwurf-64x40.pcx')
sheet = Image.new('RGB',(840,176),(170,170,170)); x = 8
for p in pics:
    a = np.array(ms.EGA,np.uint8)[np.maximum(p,0)]; a[p < 0] = 170
    i = Image.fromarray(a).resize((p.shape[1]*4,p.shape[0]*4),0); sheet.paste(i,(x,8)); x += i.width+20
sheet.crop((0,0,x,176)).save(root/'icon/vorschau.png')
