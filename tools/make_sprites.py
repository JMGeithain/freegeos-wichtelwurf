#!/usr/bin/env python3
"""Zeichnet alle beweglichen Bilder von Wichtelwurf und schreibt
Wichtelwurf/wsprite.goh (und die Liste der Bloecke in wichtel.gp).

Jede Figur wird einmal achtfach vergroessert aus Kreisen, Linien und
Vielecken gezeichnet und dann auf zwei Arten verkleinert:
  RGB-Satz  8 Bit, GEOS-Farbpalette, weiche Kanten und Licht von links oben
            (fuer Bildschirme mit 256 und mehr Farben)
  16er-Satz 4 Bit, die 16 Standardfarben (fuer VGA 640x480)

Format in GEOS: struct Bitmap (Breite, Hoehe, BMC_PACKBITS, BMT_MASK | Format),
danach je Zeile Maske und Bildpunkte, zusammen mit PackBits gepackt.

Die Zeichenfunktionen der Wichtel stammen aus tools/make_art.py von
Wichtelwurf fuer GeoWorks 1.   Aufruf: python3 tools/make_sprites.py
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
from pathlib import Path
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

EGA = [(0,0,0),(0,0,170),(0,170,0),(0,170,170),(170,0,0),(170,0,170),(170,85,0),(170,170,170),
       (85,85,85),(85,85,255),(85,255,85),(85,255,255),(255,85,85),(255,85,255),(255,255,85),(255,255,255)]
# Zeichenfarben: Name, Farbe im 16er-Satz (GEOS-Index), Farbe im RGB-Satz
COLORS = [
    ('T',      None, None),               # durchsichtig
    ('BLACK',  0,  (30, 24, 40)),
    ('HAT',    4,  (214, 34, 42)),
    ('HATL',   12, (240, 110, 100)),
    ('SKIN',   14, (255, 206, 158)),
    ('NOSE',   12, (246, 124, 104)),
    ('CHEEK',  14, (248, 150, 130)),      # im 16er-Satz wie Haut
    ('MOUTH',  12, (232, 70, 84)),
    ('WHITE',  15, (255, 255, 255)),
    ('SHADE',  11, (190, 214, 244)),      # Schatten im Schnee
    ('EDGE',   9,  (120, 150, 212)),      # Rand von Schnee
    ('LGREY',  7,  (196, 200, 212)),
    ('DGREY',  8,  (92, 92, 112)),
    ('COAT',   3,  (44, 122, 196)),
    ('PANTS',  1,  (40, 48, 128)),
    ('GLOVE',  10, (112, 204, 84)),
    ('SHOE',   6,  (140, 82, 40)),
    ('YELLOW', 14, (255, 218, 72)),
    ('BAL',    5,  (214, 60, 180)),       # Ballon
    ('BROWN',  6,  (150, 92, 48)),
    ('BELLY',  14, (250, 226, 160)),
    ('RED',    12, (228, 52, 52)),
    ('GREEN',  2,  (30, 124, 66)),
    ('DGREEN', 0,  (14, 84, 52)),
    ('SCARF',  10, (92, 198, 92)),
    ('BLUE',   1,  (36, 44, 104)),
    ('ORANGE', 12, (250, 142, 48)),
    ('LGREEN', 10, (128, 226, 96)),
    ('LCYAN',  11, (120, 224, 250)),
    ('NIGHT',  1,  (22, 24, 66)),
]
for i, (n, _, _) in enumerate(COLORS): globals()[n] = i
IDX = np.array([0 if c[1] is None else c[1] for c in COLORS])
RGB = np.array([(0, 0, 0) if c[2] is None else c[2] for c in COLORS], float)
FLAT = {BLACK, NIGHT}                     # ohne Licht und Schatten
OS = 8

class C:
    """Zeichenflaeche in achtfacher Groesse; Masse in Bildpunkten"""
    def __init__(s, w, h, bg=T):
        s.w, s.h = w, h
        s.im = Image.new('L', (w*OS, h*OS), bg); s.d = ImageDraw.Draw(s.im)
    def b(s, b): x0,y0,x1,y1 = [v*OS for v in b]; return [x0,y0,x1-1,y1-1]
    def p(s, pts): return [v*OS for v in pts]
    def rect(s, x0,y0,x1,y1,c): s.d.rectangle(s.b((x0,y0,x1,y1)), fill=c)
    def ell(s, x,y,rx,ry,c,o=None,w=1.1):
        if o is not None: s.d.ellipse(s.b((x-rx-w,y-ry-w,x+rx+w,y+ry+w)), fill=o)
        s.d.ellipse(s.b((x-rx,y-ry,x+rx,y+ry)), fill=c)
    def rnd(s, x0,y0,x1,y1,r,c,o=None,w=1.1):
        if o is not None: s.d.rounded_rectangle(s.b((x0-w,y0-w,x1+w,y1+w)), (r+w)*OS, fill=o)
        s.d.rounded_rectangle(s.b((x0,y0,x1,y1)), r*OS, fill=c)
    def poly(s, pts, c, o=None, w=1.1):
        if o is not None:
            q = pts + pts[:2]
            for i in range(0, len(pts), 2): s.line(q[i:i+4], 2*w, o)
        s.d.polygon(s.p(pts), fill=c)
    def line(s, pts, w, c):
        s.d.line(s.p(pts), fill=c, width=max(1, round(w*OS)))
        for i in range(0, len(pts), 2): s.ell(pts[i], pts[i+1], w/2, w/2, c)
    def limb(s, pts, w, c, ow=1.1): s.line(pts, w+2*ow, BLACK); s.line(pts, w, c)

    def small16(s, bias=1.35):
        """16 Farben: je Punkt gewinnt die haeufigste Farbe. -1 = durchsichtig"""
        a = np.asarray(s.im).reshape(s.h,OS,s.w,OS).transpose(0,2,1,3).reshape(s.h,s.w,OS*OS)
        n = np.stack([(a==c).sum(2) for c in range(len(COLORS))],2).astype(float); n[:,:,BLACK] *= bias
        k = n.argmax(2); return np.where(k == T, -1, IDX[k])

    def small_rgb(s):
        """RGB: Mittelwert der Farben, dazu Licht von links oben"""
        a = np.asarray(s.im); col = RGB[a].copy()
        for c in np.unique(a):
            if c == T or c in FLAT: continue
            m = Image.fromarray(np.where(a == c, 255, 0).astype(np.uint8))
            b = np.asarray(m.filter(ImageFilter.GaussianBlur(2.2*OS))).astype(float)/255
            gy, gx = np.gradient(b); light = np.clip((gx+gy)*OS*2.2, -1, 1)[...,None]
            k = .30 if c in (WHITE, SHADE) else .55
            lit = np.where(light > 0, col+(255-col)*light*k, col*(1+light*k*.8))
            if c == WHITE: lit = np.where(light < 0, col+(np.array((176,204,240))-col)*-light*.9, col)
            col = np.where((a == c)[...,None], lit, col)
        op = (a != T).astype(float)
        sh = lambda v: v.reshape(s.h,OS,s.w,OS,-1).sum((1,3))
        n = sh(op); rgb = sh(col*op[...,None])/np.maximum(n,1)
        return rgb, n[...,0] >= OS*OS/2

# ------------------------------------------------------------------ Wichtel
def head(c, x, y, s, tip=0.0, eyes='open', mouth='grin', snowy=False, look=0, hat=HAT):
    """Kopf mit Bart und Zipfelmuetze; (x, y) = Mitte der Nase, s = Massstab"""
    L = lambda *v: [x+v[i]*s if i%2==0 else y+v[i]*s for i in range(len(v))]
    w = 1.1 if s > .8 else .8
    c.poly(L(-10,1,-11,7,-8,12,-4,13,0,17,4,13,8,12,11,7,10,1), WHITE, BLACK, w)       # Bart
    for a in (-5,0,5): c.line(L(a,10,a*.9,13), .9, LGREY)
    c.ell(x-11.5*s,y+.5*s,2.6*s,3.2*s,SKIN,BLACK,w); c.ell(x+11.5*s,y+.5*s,2.6*s,3.2*s,SKIN,BLACK,w)
    c.ell(x,y-1*s,10*s,7.5*s,SKIN)
    for a in (-7,7): c.ell(x+a*s,y+2.5*s,2.2*s,1.5*s,CHEEK)         # Backen
    c.poly(L(-10,3,-6,4,0,5,6,4,10,3,9,9,-9,9), WHITE)
    c.poly(L(-11,-6, -7,-15, -2+tip*.4,-22, 5+tip,-26, 7+tip,-23, 6+tip*.4,-16, 11,-6), hat, BLACK, w)
    if hat == HAT: c.line(L(-6,-11,-1+tip*.3,-19), 1.6*s, HATL)
    c.ell(x+(7+tip)*s,y-25*s,3.4*s,3.4*s,YELLOW,BLACK,w)
    c.rnd(x-12*s,y-9*s,x+12*s,y-5*s,2*s,WHITE,BLACK,w)
    for a in (-7,-1,5): c.line(L(a,-6.2,a+2,-6.2), .8, LGREY)
    if eyes == 'open':
        for e in (-4.2,4.2):
            c.ell(x+e*s,y-2*s,2.9*s,3.2*s,WHITE,BLACK,.7*s)
            c.ell(x+(e+look)*s,y-1.6*s,1.3*s,1.7*s,BLACK)
    elif eyes == 'shut':
        for e in (-4.4,4.4): c.line(L(e-2.4,-1,e,-2.8,e+2.4,-1), 1.3*s, BLACK)
    else:
        for e in (-4.4,4.4):
            c.line(L(e-2,-4,e+2,0), 1.3*s, BLACK); c.line(L(e-2,0,e+2,-4), 1.3*s, BLACK)
    c.ell(x,y+2*s,3.3*s,2.7*s,NOSE,BLACK,.8*s); c.ell(x-1*s,y+1*s,.9*s,.7*s,WHITE)
    if mouth == 'grin': c.poly(L(-4,6.5,4,6.5,2,9.5,-2,9.5), BLACK); c.rect(*L(-2.6,6.6,2.6,7.6), WHITE)
    elif mouth in ('tongue','tongue2'):
        q = 1.4 if mouth == 'tongue2' else 0
        c.poly(L(-4,6.5,4,6.5,3,9,-3,9), BLACK); c.rnd(*L(-1.8+q,7.5,2.2+q,13+q),1.6*s,MOUTH,BLACK,.7*s)
    else: c.ell(x,y+8*s,2*s,2*s,BLACK)
    if snowy:
        for a,b,r in ((-8,-10,4),(-1,-12,4.6),(6,-10,4),(9,3,3),(-9,4,3)): c.ell(x+a*s,y+b*s,r*s,r*.75*s,WHITE)
        for a,b in ((-6,-7.6),(3,-8)): c.line(L(a,b,a+4,b), 1, SHADE)

def body(c, x, y, s, swing=0, arms=((-9,-8),(10,6)), coat=COAT):
    """Mantel, Beine; (x, y) = Halsmitte"""
    L = lambda *v: [x+v[i]*s if i%2==0 else y+v[i]*s for i in range(len(v))]
    for k in (-1,1):
        q = swing*(1+.35*k)
        c.limb(L(k*3.5,14,k*3.5+q,20),3.4*s,PANTS)
        c.rnd(*L(k*3.5+q-3.4,20,k*3.5+q+3.8,23.5),1.5*s,SHOE,BLACK,.9)
    c.poly(L(-5,0,5,0,8.5,15,-8.5,15), coat, BLACK)
    c.line(L(-7.6,13.6,7.6,13.6), 2*s, WHITE)
    for ax, ay in arms:
        k = -1 if ax < 0 else 1
        c.limb(L(k*5,3,ax,ay),3.4*s,coat); c.ell(x+ax*s,y+ay*s,2.7*s,2.7*s,GLOVE,BLACK)

def balloon(w, h, x, y, r, col):
    """Ballon allein; der Wichtel haengt im Programm darunter"""
    c = C(w, h)
    c.poly([x-2.5,y+r*1.16+3,x+2.5,y+r*1.16+3,x,y+r*1.05],col,BLACK)
    c.ell(x,y,r,r*1.14,col,BLACK); c.ell(x-r*.4,y-r*.45,r*.2,r*.3,WHITE)
    c.d.arc(c.b((x-r*.78,y-r*.9,x+r*.78,y+r*.9)),20,75,fill=BLACK,width=OS); return c

SWING = (0, 1.7, 0, -1.7)                 # vier Phasen des Schaukelns
def flyer(f, hat):
    """Wichtel mit Ballonschnur; winkt mit der freien Hand"""
    c = C(44,58); sw = SWING[f]
    c.line([29-sw*.5,0,30,17],1,BLACK)
    body(c,20,30,.95,sw,arms=((-12,(-2,4,-2,-7)[f]),(10.5,-12)))
    head(c,20,21,.86,tip=-sw*.8,look=(0,.8,0,-.8)[f],hat=hat); return c

def fall(f, hat):
    """getroffen: schwebt am Regenschirm herab"""
    c = C(44,86); x = 22; d = (-2,2)[f]
    c.d.pieslice(c.b((x-20+d,2,x+20+d,36)),180,360,fill=BLACK)
    c.d.pieslice(c.b((x-18.8+d,3.2,x+18.8+d,35)),180,360,fill=RED)
    c.d.pieslice(c.b((x-7+d,3.2,x+7+d,35)),180,360,fill=WHITE)
    for k in (-12.6,0,12.6): c.ell(x+d+k,20,5.4,3,T)
    c.line([x-18+d,19,x-13+d,17.4],1,BLACK)
    c.line([x+d,18,x+9,52],1.2,BLACK)
    body(c,x,61,.92,-(-1.5,1.5)[f],arms=((-11,4),(10,-9))); head(c,x,51,.82,tip=d*.6,eyes='x',mouth='o',snowy=True,hat=hat)
    return c

def mini(f):
    c = C(26,30); sw = (-1.5,1.5)[f]
    c.line([17-sw*.4,0,17,10],.9,BLACK)
    body(c,12,17,.5,sw,arms=((-10,-1+4*f),(9,-10)))
    head(c,12,12,.52,tip=sw*.7); return c
def minifall(f):
    c = C(26,46)
    c.d.pieslice(c.b((2,1,24,21)),180,360,fill=BLACK); c.d.pieslice(c.b((3,2,23,20)),180,360,fill=RED)
    c.d.pieslice(c.b((9,2,17,20)),180,360,fill=WHITE)
    c.line([13,11,16,29],.9,BLACK)
    body(c,12,33,.5,(-1.5,1.5)[f],arms=((-10,-1+4*f),(9,-10)))
    head(c,12,28,.52,tip=(-1,1)[f],eyes='x',mouth='o',snowy=True); return c

def sled(f):
    c = C(70,54)
    c.line([10,48,56,48,62,46,64,41],3.4,BLACK); c.line([10,48,56,48,62,46,64,41],1.5,YELLOW)
    for x in (20,46): c.line([x,41,x,47],2.6,BLACK)
    c.rnd(11,37.5,56,41.5,1.5,BROWN,BLACK); c.line([14,38.8,53,38.8],.9,YELLOW)
    o, u = ((-2,1),(1,2),(2,-1),(-1,-2))[f]             # Schal flattert in vier Phasen
    c.poly([28,24,14,22+o,4,25+u,4,30+u,15,27+o,28,30],SCARF,BLACK)
    c.line([8,25+u*.6,8,29+u*.6],1.6,WHITE); c.line([15,23+o,15,26+o],1.6,WHITE)
    c.limb([34,36,48,35],4.4,PANTS); c.rnd(46,29.5,51,37,1.6,SHOE,BLACK)
    a = (24,23,22,23)[f]
    c.poly([28,24,40,24,42,37,26,37],COAT,BLACK); c.limb([37,28,47,a],3.6,COAT); c.ell(48,a,2.6,2.6,GLOVE,BLACK)
    head(c,34,20,.74,tip=(-17,-16,-15,-16)[f],look=1); return c

def roll(n, size=50, s=1.0):
    """getroffen: rollt als Schneekugel weiter, acht Phasen"""
    c = C(size,size); m = size/2; r = 17*s
    a0 = n*math.pi/4
    def P(a, d): return m+math.cos(a0+a)*d*s, m+math.sin(a0+a)*d*s
    for a in (1.9,2.5):
        x,y = P(a,20); x2,y2 = P(a,13); c.limb([x2,y2,x,y],3.4*s,PANTS); c.ell(x,y,3*s,2.6*s,SHOE,BLACK)
    x1,y1 = P(-1.0,14); x2,y2 = P(-.3,14); x3,y3 = P(-.75,22)
    c.poly([x1,y1,x3,y3,x2,y2],HAT,BLACK); c.ell(x3,y3,2.5*s,2.5*s,YELLOW,BLACK)
    c.ell(m,m,r,r,WHITE,BLACK)
    c.d.arc(c.b((m-r*.82,m-r*.82,m+r*.82,m+r*.82)),15,110,fill=SHADE,width=int(2.6*s*OS))
    for e in (-.62,-.18):
        x,y = P(e-.25,10); c.ell(x,y,2.2*s,2.2*s,BLACK); c.ell(x-.5,y-.5,.7,.7,WHITE)
    x,y = P(-.7,4.6); c.ell(x,y,2.8*s,2.6*s,NOSE,BLACK,.8)
    return c

def skier(f):
    c = C(36,38)
    c.line([4,33,28,35,33,32],2.8,BLACK); c.line([4,33,28,35,33,32],1.2,RED)
    c.line([8,20,(3,5)[f],33],1.1,BLACK); c.line([24,22,(29,26)[f],34],1.1,BLACK)
    body(c,16,18.5,.6,0,arms=((-12,3),(12,5))); head(c,17,14,.55,tip=-9+3*f,look=.8)
    m = c.im.transpose(Image.FLIP_LEFT_RIGHT); c.im = m; return c   # faehrt nach links

def peek(kind):
    c = C(44,46)
    if kind == 'hit': head(c,22,29,1,tip=-4,eyes='x',mouth='o',snowy=True); return c
    up = kind != 'look'
    head(c,22,29,1,tip=(0,3)[up]-(2 if kind == 'tongue2' else 0),mouth=kind if up else 'grin',
         eyes=('open','shut')[up],look=(1,0)[up])
    for k in (-1,1):
        q = 1.5 if kind == 'tongue2' else 0
        if up: c.limb([22+k*16,30-q,22+k*15,46],3,COAT); c.ell(22+k*16,25-q,3.6,3.6,GLOVE,BLACK)
        else: c.ell(22+k*16,41,3.6,3.6,GLOVE,BLACK)
    return c

def owl(f):
    """Eilpost-Eule: 0 Fluegel oben, 1 Mitte, 2 unten, 3 erschrocken"""
    c = C(60,46); x,y = 30,23
    tipy = (4,20,38,6)[f]
    for k in (-1,1):
        c.poly([x+k*7,y-4, x+k*17,(y+tipy)/2-6, x+k*28,tipy, x+k*25,tipy+(9,6,-3,9)[f], x+k*18,(y+tipy)/2+7, x+k*7,y+8],BROWN,BLACK)
        for q in (.45,.7): c.line([x+k*(8+18*q),y+(tipy-y)*q+1, x+k*(7+18*q),y+(tipy-y)*q+6],1.1,BELLY)
    c.ell(x,y+3,10.5,13,BROWN,BLACK); c.ell(x,y+7,7,8,BELLY)
    for a,b in ((-3,5),(3,5),(0,8),(-3,11),(3,11)): c.line([x+a-1,y+b,x+a+1,y+b],1.1,BROWN)
    for k in (-1,1): c.poly([x+k*4,y-9,x+k*10,y-15,x+k*10,y-6],BROWN,BLACK)
    big = f == 3
    for k in (-1,1):
        c.ell(x+k*4.7,y-3,4.5,4.7,WHITE,BLACK); c.ell(x+k*4.7,y-3,(2.2,1.1)[big],(2.6,1.1)[big],BLACK)
        if not big: c.ell(x+k*4.7-.8,y-4,.8,.8,WHITE)
    c.poly([x-2,y+.5,x+2,y+.5,x,y+4.5],ORANGE,BLACK,.7)
    c.rnd(x-8,y+14,x+8,y+22,.8,WHITE,BLACK); c.line([x-7,y+15,x,y+19,x+7,y+15],.9,DGREY); c.ell(x,y+18.6,1.7,1.7,RED)
    if big:
        for a,b in ((8,38),(48,40),(52,30),(6,28)): c.ell(a,b,1.6,2.8,BROWN,BLACK,.8)
    return c

def splat(n):
    c = C(32,30); rnd = random.Random(5); r = (6,9,7)[n]
    if n < 2: c.ell(16,15,r,r*.9,WHITE,SHADE)
    for i in range(9):
        a = i*math.tau/9+.2; d = (7,11,13)[n]*(.85+.3*rnd.random()); q = (2.6,2.2,1.3)[n]
        c.ell(16+math.cos(a)*d,15+math.sin(a)*d*.9,q,q,WHITE,EDGE,.7)
    if n == 1: c.ell(16,15,4,3.5,SHADE)
    return c

def pop(n):
    c = C(32,30); k = (8,14)[n]; pts = []
    for i in range(16):
        a = i*math.tau/16; d = k if i%2==0 else k*.5; pts += [16+math.cos(a)*d,15+math.sin(a)*d]
    c.poly(pts,(YELLOW,ORANGE)[n],BLACK,.9); c.ell(16,15,k*.3,k*.3,WHITE); return c

def ball(d):
    c = C(d+2 & ~1, d+2 & ~1); m = c.w/2; r = d/2-1
    c.ell(m,m,r,r,WHITE,PANTS,1); c.d.arc(c.b((m-r*.8,m-r*.8,m+r*.8,m+r*.8)),0,100,fill=SHADE,width=int(OS*max(1,r*.25))); return c

def lantern(on):
    c = C(18,24); c.line([9,0,9,5],1,BLACK)
    c.rnd(3,6,15,19,4,YELLOW if on else DGREY,BLACK); c.rnd(5.5,4,12.5,6.5,1,BROWN,BLACK,.8); c.rnd(5.5,18.6,12.5,20.6,1,BROWN,BLACK,.8)
    if on: c.ell(9,12.5,3,4.2,WHITE); c.ell(9,13.6,1.4,2.2,ORANGE)
    for x in (6.2,11.8): c.line([x,7,x,18],.8,BROWN if on else BLACK)
    return c

def snowman(k):
    """0 ruhig, 1 blinzelt, 2 lueftet den Hut, 3 winkt"""
    c = C(64,90); x = 31; up = 9 if k == 2 else 0
    c.ell(x,82,25,6,SHADE); c.ell(x,68,20,17,WHITE,EDGE); c.ell(x+3,71,16,13,SHADE); c.ell(x-2,67,17,15,WHITE)
    c.ell(x,44,14,12.5,WHITE,EDGE); c.ell(x+2.5,46,11,9.5,SHADE); c.ell(x-1.5,43,11.7,11,WHITE)
    if k == 2: c.line([x+12,42,x+22,30,x+17,17],2.2,BROWN)
    else: c.line([x+12,42,x+25,34],2.2,BROWN); c.line([x+22,36,x+24,29],1.4,BROWN)
    if k == 3: c.line([x-12,43,x-24,26],2.2,BROWN); c.line([x-21,30,x-28,28],1.4,BROWN); c.line([x-23,28,x-21,21],1.4,BROWN)
    else: c.line([x-12,43,x-26,36],2.2,BROWN); c.line([x-22,38,x-25,31],1.4,BROWN)
    c.ell(x,25,10.5,10,WHITE,EDGE); c.ell(x+1.5,26.5,8.5,7.8,SHADE); c.ell(x-1,24.3,8.8,8.6,WHITE)
    c.rnd(x-10,32,x+10,36,2,SCARF,BLACK); c.poly([x+4,35,x+9,35,x+11,47,x+6,47],SCARF,BLACK)
    for q in (-6,0,6): c.line([x+q,32.5,x+q,35.5],1.4,WHITE)
    for y in (41,48,60,68): c.ell(x-1,y,1.6,1.6,BLACK)
    for q in (-4,4):
        if k == 1: c.line([x+q-1.8,23,x+q+1.8,23],1.2,BLACK)
        else: c.ell(x+q,23,1.6,2,BLACK)
    c.poly([x-1,25,x-1,28.4,x-12,28],ORANGE,BLACK,.8)
    c.d.arc(c.b((x-5,23,x+6,32)),30,120,fill=BLACK,width=OS)
    c.rnd(x-11,14-up,x+11,17-up,1.4,BLUE,BLACK)
    if up: c.rnd(x-7.5,1.2,x+7.5,6,1.4,BLUE,BLACK)
    else: c.rnd(x-7.5,3,x+7.5,14.6,1.4,BLUE,BLACK); c.rect(x-7.5,11,x+7.5,13.6,RED)
    return c

def fir(w, h, seed):
    c = C(w,h); m = w/2; rnd = random.Random(seed)
    c.rnd(m-5,h-18,m+5,h-3,1,BROWN,BLACK); c.ell(m,h-4,w*.36,4,SHADE); c.rnd(m-5,h-14,m+5,h-4,1,BROWN)
    n = 5
    for i in range(n-1,-1,-1):
        top = 4+i*(h-30)/n; bot = top+(h-22)/n*1.45; hw = w*.14+(w*.34)*(i+.6)/n
        pts = [m,top]; k = 6
        for j in range(k+1):
            x = m+hw-2*hw*j/k; pts += [x, bot-(0 if j%2 else 5)-abs(x-m)*-.05]
        c.poly(pts,GREEN,BLACK)
        for j in range(5):
            x = m+(rnd.random()-.5)*hw*1.1; y = bot-8-rnd.random()*4; c.line([x,y,x+2,y+4],1.4,DGREEN)
        c.poly([m,top, m+hw*.62,top+(bot-top)*.6, m+hw*.3,top+(bot-top)*.52, m+hw*.05,top+(bot-top)*.72, m-hw*.25,top+(bot-top)*.5, m-hw*.64,top+(bot-top)*.66],WHITE)
        c.line([m+hw*.5,top+(bot-top)*.55,m+hw*.12,top+(bot-top)*.2],1.2,SHADE)
    return c

def light(n):
    """Kerze am Baum: rot, gelb, blau, dunkel"""
    c = C(8,8); c.ell(4,4,2.6,2.6,(RED,YELLOW,LCYAN,DGREY)[n],BLACK,.8)
    if n < 3: c.ell(3.4,3.4,1.1,1.1,WHITE)
    return c

def star():
    """Stern auf der grossen Tanne"""
    c = C(18,18); pts = []
    for i in range(10):
        a = -math.pi/2+i*math.pi/5; d = 7.6 if i%2==0 else 3.4; pts += [9+math.cos(a)*d,9.6+math.sin(a)*d]
    c.poly(pts,YELLOW,BLACK,.8); return c

def flake(n):
    r = (2,4,6)[n]; c = C(r,r); m = r/2
    if n < 2: c.ell(m,m,m,m,WHITE)
    else:
        for a in (0,60,120):
            q = math.radians(a); x,y = math.cos(q)*2.9, math.sin(q)*2.9; c.line([m-x,m-y,m+x,m+y],1,SHADE)
        c.ell(m,m,1.3,1.3,WHITE)
    return c
def twinkle(n):
    c = C(10,10); r = (1,3,5)[n]; q = (1,.9,.9)[n]
    c.poly([5-r,5,5,5-q,5+r,5,5,5+q],WHITE); c.poly([5,5-r,5+q,5,5,5+r,5-q,5],WHITE); return c
def puff(n):
    """Rauchwoelkchen, wird beim Steigen groesser"""
    r = (3,4.4,5.8)[n]; s = int(r*2+4) & ~1; c = C(s,s); m = s/2
    c.ell(m,m,r,r*.85,(LGREY,LGREY,LGREY)[n]); c.ell(m-r*.25,m-r*.2,r*.62,r*.5,WHITE); return c

def sleigh(f):
    """Weihnachtsschlitten mit zwei Rentieren als Schattenriss vor dem Himmel"""
    c = C(86,24); d = (-1,1)[f]; K = NIGHT
    for i,x in enumerate((52,70)):
        y = 9+d*(1 if i else -1)*.7
        c.ell(x,y+2,6,2.6,K); c.line([x+4,y+1,x+8,y-3],2.2,K); c.ell(x+9.4,y-3.4,2.3,1.4,K)
        c.line([x+8,y-4,x+7,y-8],.9,K); c.line([x+7.4,y-6,x+10,y-8],.9,K)
        for k,q in ((-4,-3*d),(-2,3*d),(3,3*d),(5,-3*d)): c.line([x+k,y+3,x+k+q,y+8],1.1,K)
    c.line([30,9,78,8],.8,K)
    c.poly([4,6,10,13,26,13,30,8,32,8,29,18,8,18],K); c.line([4,22,30,22,34,19],1.3,K)
    for x in (11,26): c.line([x,17,x,22],1.1,K)
    c.ell(19,8,4.4,5,K); c.ell(19.5,2.8,2.4,2.4,K); c.ell(11,9,4.6,4.6,K)
    return c

def logo():
    """eigene Schrift aus dicken Strichen, mit Schnee obenauf"""
    W = {'W':([(0,0,4,30,10,12,16,30,20,0)],27),'i':([(0,12,0,30),(0,3,0,3.1)],7.5),'c':([(13,14,8,11,2,14,0,21,2,27,8,30,13,27)],20),
      'h':([(0,0,0,30),(0,17,5,12,11,13,13,18,13,30)],20),'t':([(4,3,4,25,8,30,12,29),(0,12,11,12)],18.5),
      'e':([(0,21,14,20,12,13,7,11,2,14,0,21,2,27,8,30,13,27)],20.5),'l':([(0,0,0,30)],7.5),
      'w':([(0,12,4,30,9,17,14,30,18,12)],25),'u':([(0,12,0,25,4,30,10,29,13,24),(13,12,13,30)],20.5),'r':([(0,12,0,30),(0,18,4,13,10,12)],16.5),
      'f':([(11,1,6,1,4,6,4,30),(0,13,10,13)],14)}
    word = 'Wichtelwurf'; k = 1.42; total = sum(W[ch][1] for ch in word)*k
    c = C(320,68); x0 = (320-total)/2+4; cols = (RED,YELLOW,LGREEN,LCYAN)
    paths = []; x = x0
    for i,ch in enumerate(word):
        dy = 13+3*math.sin(i*.9)
        for st in W[ch][0]: paths.append(([v*k+(x if j%2==0 else dy) for j,v in enumerate(st)],cols[i%4]))
        x += W[ch][1]*k
    for p,_ in paths: c.line([v+(2 if j%2==0 else 3) for j,v in enumerate(p)],11,BLACK)
    for p,_ in paths: c.line(p,10.6,BLACK)
    for p,col in paths: c.line(p,7.6,col)
    seen = set()
    for p,_ in paths:
        top = min(p[1::2])
        for j in range(0,len(p),2):
            if p[j+1] <= top+2.5 and round(p[j]/6) not in seen:
                seen.add(round(p[j]/6)); c.ell(p[j],p[j+1]-3,5.2,2.6,WHITE); c.ell(p[j]+3,p[j+1]-1.4,2,2.6,WHITE)
    return c

# ------------------------------------------------------------ alle Bilder
def sprites():
    S = {}
    hats = (HAT, GREEN, BAL)              # Muetzen: rot, gruen, lila
    for h in range(3):
        for f in range(4): S['FLY%d%d'%(h,f)] = flyer(f,hats[h])
    for h in range(3):
        for f in range(2): S['FALL%d%d'%(h,f)] = fall(f,hats[h])
    for i,col in enumerate((RED,YELLOW,LGREEN,BAL)): S['BALN%d'%i] = balloon(30,34,15,15,12.5,col)
    for i,col in enumerate((RED,YELLOW,LGREEN,BAL)): S['MBAL%d'%i] = balloon(18,20,9,8.5,7,col)
    for f in range(2): S['MINI%d'%f] = mini(f)
    for f in range(2): S['MINIX%d'%f] = minifall(f)
    for f in range(4): S['SLED%d'%f] = sled(f)
    for f in range(8): S['ROLL%d'%f] = roll(f)
    for f in range(2): S['SKI%d'%f] = skier(f)
    for f in range(8): S['SROLL%d'%f] = roll(f,28,.54)
    for n,k in (('PEEKA','look'),('PEEKB','tongue'),('PEEKC','tongue2'),('PEEKX','hit')): S[n] = peek(k)
    for f in range(4): S['OWL%d'%f] = owl(f)
    for f in range(3): S['SPLAT%d'%f] = splat(f)
    for f in range(2): S['POP%d'%f] = pop(f)
    for i,d in enumerate((30,24,18,14,10)): S['BALL%d'%i] = ball(d)
    for f in range(2): S['LAN%d'%f] = lantern(f)
    for f in range(4): S['MAN%d'%f] = snowman(f)
    S['FIRA'],S['FIRB'] = fir(96,142,1),fir(66,96,2)
    for f in range(4): S['LIGHT%d'%f] = light(f)
    S['STAR'] = star()
    for f in range(3): S['FLAKE%d'%f] = flake(f)
    for f in range(3): S['TWK%d'%f] = twinkle(f)
    for f in range(3): S['PUFF%d'%f] = puff(f)
    for f in range(2): S['SLEIGH%d'%f] = sleigh(f)
    S['LOGO'] = logo()
    return S

# ------------------------------------------------------------ GEOS-Bitmaps
# 8 Bit: Indizes 16..31 Grautoene, 40..255 der Farbwuerfel 6 x 6 x 6
PAL8 = np.array([(17*i,)*3 for i in range(16)]+[(51*r,51*g,51*b) for r in range(6) for g in range(6) for b in range(6)],float)
PAL8_NR = np.array(list(range(16,32))+list(range(40,256)))
def to8(rgb):
    w = np.array((.30,.59,.11))**.5
    d = (((rgb[:,:,None,:]-PAL8[None,None])*w)**2).sum(3); return PAL8_NR[d.argmin(2)]

def packbits(row):
    out, i, n = [], 0, len(row)
    while i < n:
        j = i
        while j+1 < n and row[j+1] == row[i] and j-i < 127: j += 1
        if j-i >= 2: out += [(257-(j-i+1)) & 255, row[i]]; i = j+1; continue
        k = i
        while k < n and k-i < 128 and not (k+2 < n and row[k] == row[k+1] == row[k+2]): k += 1
        out += [k-i-1]+row[i:k]; i = k
    return out

def bitmap(pix, bits):
    """pix: Farbnummern, -1 = durchsichtig -> Bytes eines GEOS-Bitmaps"""
    h, w = pix.shape; out = [w&255,w>>8,h&255,h>>8,1,0x10|(2 if bits == 8 else 1)]
    for r in pix:
        m = [int(''.join('1' if v >= 0 else '0' for v in r[x:x+8]).ljust(8,'0'),2) for x in range(0,w,8)]
        v = [max(int(p),0) for p in r]
        if bits == 4: v += [0]*(w&1); v = [v[i]<<4|v[i+1] for i in range(0,len(v),2)]
        out += packbits(m+v)
    return out

HEAD = """/***********************************************************************
 *
 *  PROJEKT:   Wichtelwurf 1.0 fuer FreeGEOS
 *  DATEI:     wsprite.goh  -  alle beweglichen Bilder
 *
 *  ERZEUGT von tools/make_sprites.py - nicht von Hand aendern.
 *
 *  Jeder Chunk ist ein GEOS-Bitmap: Breite, Hoehe (je 2 Byte), Packart
 *  (1 = PackBits), Art (0x12 = 8 Bit mit Maske, 0x11 = 4 Bit mit Maske),
 *  danach die gepackten Zeilen. A_... ist der Satz fuer 256 und mehr
 *  Farben, B_... der Satz fuer 16 Farben.
 *
 ***********************************************************************/

"""
def main():
    root = Path(__file__).resolve().parent.parent; S = sprites(); names = list(S)
    out = [HEAD, '/* Nummern der Bilder (Index in sprTab und sprSize) */\n']
    out += ['#define SP_%-8s %d\n'%(n,i) for i,n in enumerate(names)]
    out.append('#define SP_NUM      %d\n\n'%len(names))
    res = []; prev = {}
    for tag, bits in (('A',8),('B',4)):
        blk, size, body = 0, 0, []
        def flush():
            nonlocal blk, size, body
            if not body: return
            nm = 'Spr%s%d'%(tag,blk); res.append(nm)
            out.append('@start %s, data;\n\n'%nm+''.join(body)+'@end %s;\n\n'%nm); blk += 1; size = 0; body = []
        for n in names:
            if bits == 8: rgb, op = S[n].small_rgb(); pix = np.where(op, to8(rgb), -1)
            else: pix = S[n].small16()
            prev[tag,n] = pix; d = bitmap(pix, bits)
            if size+len(d) > 8000: flush()              # GEOS mag Bloecke bis 8 KB: leichter auszulagern
            body.append('@chunk byte %s_%s[] = {\n'%(tag,n)+',\n'.join('    '+','.join(map(str,d[i:i+20])) for i in range(0,len(d),20))+'\n};\n\n')
            size += len(d)
        flush()
    out.append('/* Verweise auf die Bilder: [0] = 16 Farben, [1] = 256 und mehr */\nstatic const optr sprTab[2][SP_NUM] = {\n')
    for tag in 'BA': out.append('  {\n'+',\n'.join('    '+', '.join('@%s_%s'%(tag,n) for n in names[i:i+5]) for i in range(0,len(names),5))+'\n  },\n')
    out.append('};\n\n/* Breite und Hoehe, damit zum Rechnen kein Bild geladen werden muss */\nstatic const word sprSize[SP_NUM][2] = {\n')
    out.append(',\n'.join('    '+', '.join('{%d,%d}'%(S[n].w,S[n].h) for n in names[i:i+8]) for i in range(0,len(names),8))+'\n};\n')
    (root/'Wichtelwurf/wsprite.goh').write_text(''.join(out), newline='\n')
    gp = root/'Wichtelwurf/wichtel.gp'; txt = gp.read_text(); a, rest = txt.split('# >>> Bilder\n'); _, z = rest.split('# <<< Bilder\n')
    gp.write_text(a+'# >>> Bilder\n'+''.join('resource %-12s lmem read-only shared\n'%r for r in res)+'# <<< Bilder\n'+z, newline='\n')
    print(len(res), 'Bloecke in wichtel.gp eingetragen;', 'Bytes:', (root/'Wichtelwurf/wsprite.goh').stat().st_size)
    # Kontrollbogen
    pal = {16+i:(17*i,)*3 for i in range(16)}; pal.update({40+36*r+6*g+b:(51*r,51*g,51*b) for r in range(6) for g in range(6) for b in range(6)})
    pal.update({i:c for i,c in enumerate(EGA)}); lut = np.array([pal.get(i,(0,0,0)) for i in range(256)],np.uint8)
    sheet = np.full((1400,760,3),(96,120,190),np.uint8); x = y = m = 0
    for tag in 'AB':
        x = 0; y += m+4; m = 0
        for n in names:
            p = prev[tag,n]; h,w = p.shape
            if x+w > 760: x = 0; y += m+2; m = 0
            t = sheet[y:y+h,x:x+w]; t[:] = np.where(p[...,None] < 0, t, lut[np.maximum(p,0)]); x += w+3; m = max(m,h)
    Image.fromarray(sheet[:y+m+4]).resize((1520,2*(y+m+4)),0).save(root/'bilder/figuren.png')
if __name__ == '__main__': main()
