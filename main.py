#!/usr/bin/env python3
"""3 A.M.: One Mouse, One Cheese, No Questions Asked.
A huge deadpan tabby cashier scans a tiny pajama mouse's enormous
cheese wedge. Stdlib-only 1024x1024 PNG (2x supersample, box downsample).
"""
import math, os, random, struct, zlib

S = 2
W = H = 1024 * S
buf = bytearray(W * H * 3)
_blend_cache = {}

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

INK=C("17222e"); NAVY=C("10283f"); TEAL=C("14666e"); TEALD=C("0c444c")
TEALL=C("2b8a92"); CREAM=C("fff2d8"); PAPER=C("fffaf0"); ORANGE=C("f59a3c")
ORANGED=C("cf701c"); ORANGEL=C("ffc078"); ORANGEP=C("ffe0b3"); PINK=C("f28ba8")
PINKD=C("d95f7e"); RED=C("e63946"); YELLOW=C("f6c945"); YELLOWL=C("ffdf7e")
YELLOWD=C("d99a26"); CHEESE=C("f9cf4f"); CHEESED=C("e0a832"); RIND=C("e88a2e")
GREY=C("9aa7b4"); GREYD=C("6e7c8c"); GREYL=C("c3cedb"); BLUE=C("3d7ea6")
MUTED=[C(x) for x in ("c96f5a","d9a441","7fa36b","5b84a6","a67ba8","c9b458","7a9e9f","b85c70","4f9d8f","e07a4f")]

def span(y, x0, x1, col, alpha=255):
    if y < 0 or y >= H: return
    x0=max(0,x0); x1=min(W-1,x1)
    if x1 < x0: return
    i=(y*W+x0)*3; n=x1-x0+1
    if alpha>=255:
        buf[i:i+n*3]=bytes(col)*n
    elif alpha>0:
        key=(col,alpha)
        tabs=_blend_cache.get(key)
        if tabs is None:
            a=alpha/255.0; ia=1-a
            tabs=tuple(bytes(int(v*ia+col[ch]*a) for v in range(256)) for ch in range(3))
            _blend_cache[key]=tabs
        for ch in range(3):
            seg=bytes(buf[i+ch:i+n*3:3])
            buf[i+ch:i+n*3:3]=seg.translate(tabs[ch])

def rect(x,y,w,h,col,alpha=255):
    x,y,w,h=int(x*S),int(y*S),int(w*S),int(h*S)
    for yy in range(y,y+h): span(yy,x,x+w-1,col,alpha)

def ellipse(cx,cy,rx,ry,col,alpha=255):
    cx,cy,rx,ry=cx*S,cy*S,rx*S,ry*S
    for yy in range(int(cy-ry),int(cy+ry)+1):
        t=(yy-cy)/ry
        if abs(t)>1: continue
        dx=rx*math.sqrt(1-t*t)
        span(yy,int(cx-dx),int(cx+dx),col,alpha)

def circle(cx,cy,r,col,alpha=255): ellipse(cx,cy,r,r,col,alpha)

def poly(pts,col,alpha=255):
    p=[(x*S,y*S) for x,y in pts]
    ys=[q[1] for q in p]
    for yy in range(int(min(ys)),int(max(ys))+1):
        xs=[]
        for i in range(len(p)):
            x1,y1=p[i]; x2,y2=p[(i+1)%len(p)]
            if (y1<=yy<y2) or (y2<=yy<y1):
                xs.append(x1+(yy-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for i in range(0,len(xs)-1,2):
            span(yy,int(xs[i]),int(xs[i+1]),col,alpha)

def line(x1,y1,x2,y2,w,col,alpha=255):
    d=math.hypot(x2-x1,y2-y1); steps=max(2,int(d*S/2))
    for i in range(steps+1):
        t=i/steps; circle(x1+(x2-x1)*t,y1+(y2-y1)*t,w/2,col,alpha)

def polyline(pts,w,col,alpha=255):
    for i in range(len(pts)-1): line(*pts[i],*pts[i+1],w,col,alpha)

def rrect(x,y,w,h,r,col,alpha=255):
    rect(x+r,y,w-2*r,h,col,alpha); rect(x,y+r,w,h-2*r,col,alpha)
    for cx,cy in ((x+r,y+r),(x+w-r,y+r),(x+r,y+h-r),(x+w-r,y+h-r)):
        circle(cx,cy,r,col,alpha)

def arc(cx,cy,rx,ry,a0,a1,w,col,alpha=255):
    pts=[(cx+rx*math.cos(a0+(a1-a0)*i/48),cy+ry*math.sin(a0+(a1-a0)*i/48)) for i in range(49)]
    polyline(pts,w,col,alpha)

def outline_poly(pts,w,col=INK,alpha=255):
    polyline(list(pts)+[pts[0]],w,col,alpha)

def glow(cx,cy,rx,ry,col,peak=60,steps=26):
    a=max(1,int(peak/steps))
    for i in range(steps,0,-1):
        t=i/steps
        ellipse(cx,cy,rx*t,ry*t,col,a)

def shadow(cx,cy,rx,ry):
    for i in range(4,0,-1):
        ellipse(cx,cy,rx*i/4,ry*i/4,C("000000"),26)

def taper(x,y,dx,dy,w,col,alpha=255):
    """Tapered stripe from (x,y) toward (dx,dy)."""
    px,py=-dy,dx; n=math.hypot(px,py) or 1; px,py=px/n*w/2,py/n*w/2
    poly([(x+px,y+py),(x-px,y-py),(x+dx,y+dy)],col,alpha)

FONT={
'B':["#### ","#   #","#   #","#### ","#   #","#   #","#### "],
'O':[" ### ","#   #","#   #","#   #","#   #","#   #"," ### "],
'S':[" ####","#    ","#    "," ### ","    #","    #","#### "],
'E':["#####","#    ","#    ","#### ","#    ","#    ","#####"],
'N':["#   #","##  #","# # #","#  ##","#   #","#   #","#   #"],
'P':["#### ","#   #","#   #","#### ","#    ","#    ","#    "],
'T':["#####","  #  ","  #  ","  #  ","  #  ","  #  ","  #  "],
'I':[" ### ","  #  ","  #  ","  #  ","  #  ","  #  "," ### "],
'3':["#### ","    #","    #"," ### ","    #","    #","#### "],
'0':[" ### ","#  ##","# # #","##  #","#   #","#   #"," ### "],
':':["     ","  #  ","     ","     ","     ","  #  ","     "],
' ':["     "]*7,
}
def text(s,x,y,scale,col,center=False):
    w=len(s)*6*scale-scale
    if center: x-=w/2
    for ch in s:
        g=FONT.get(ch,FONT[' '])
        for r,row in enumerate(g):
            for c,v in enumerate(row):
                if v=='#': rect(x+c*scale,y+r*scale,scale,scale,col)
        x+=6*scale
    return w

# ================= BACKGROUND: night wall =================
top=C("1a3a54"); bot=C("0a1c2e")
for yy in range(H):
    t=yy/H; col=tuple(int(top[i]*(1-t)+bot[i]*t) for i in range(3))
    span(yy,0,W-1,col)
glow(400,180,620,300,C("ffdf9e"),44)          # warm fluorescent pool
glow(880,320,330,360,C("9fd8e8"),40)         # fridge cyan pool
rng=random.Random(27)
for _ in range(700):                          # faint wall grain
    circle(rng.uniform(0,1024),rng.uniform(0,740),rng.uniform(1,2.4),
           C("ffffff") if rng.random()<0.5 else C("000000"),13)

# hanging lamp (right corner, over the fridge)
lx=946
line(lx,0,lx,52,5,INK)
poly([(lx-44,90),(lx+44,90),(lx+23,52),(lx-23,52)],TEALD)
poly([(lx-44,90),(lx+44,90),(lx+36,79),(lx-36,79)],YELLOW)
circle(lx,96,12,C("fff3c4"))
glow(lx,140,140,100,C("ffe9b8"),46)

# ---- hanging OPEN neon sign + crescent moon (top left, clear of ears) ----
line(44,0,44,56,5,INK); line(158,0,158,56,5,INK)
shadow(99,96,92,46)
rrect(14,56,170,78,16,C("101f33"))
glow(99,95,112,56,C("ff7aa2"),50)
polyline([(22,64),(176,64),(176,126),(22,126),(22,64)],4,C("ff7aa2"))
text("OPEN",76,78,4.8,C("ffd1de"),center=True)
circle(162,97,14,C("ffe9a8")); circle(154,90,11,C("101f33"))
for sx,sy in [(34,76),(40,116),(140,118)]:
    circle(sx,sy,2.5,C("ffeeb0"))

# ---- top shelf behind cat (packets peeking between/above ears) ----
def packets(y,x0,x1,seed):
    x=x0; i=seed
    while x < x1-30:
        w=36+((i*17)%16); h=54+((i*13)%22); col=MUTED[i%len(MUTED)]
        shadow(x+w/2,y+4,w/2,7)
        rrect(x,y-h,w,h,6,col)
        rect(x,y-h,w,10,C("ffffff"),64)
        rect(x+5,y-h+16,w-10,15,C("ffffff"),78)
        circle(x+w/2,y-h+40,9,C("ffffff"),95)
        rect(x+6,y-13,w-12,5,INK,120)
        x+=w+9; i+=1
packets(268,24,168,11)
rect(16,268,160,12,C("274b5c")); rect(16,280,160,5,C("0d2a38"))
packets(392,24,150,5)
rect(16,392,142,12,C("274b5c"))

# ---- glowing drinks fridge (right) ----
shadow(862,486,160,26)
rrect(716,104,284,392,18,C("17394c"))
rrect(732,120,252,360,12,C("bfe6ee"))
glow(858,300,190,250,C("dff6fb"),70)
for row in range(4):
    ry=140+row*86
    for i in range(6):
        x=748+i*40; col=MUTED[(row*3+i)%len(MUTED)]
        rrect(x,ry+18,27,52,7,col)
        rect(x+8,ry+8,11,12,C("33475a"))
        rect(x+4,ry+34,19,17,C("ffffff"),110)
        rect(x+4,ry+20,6,46,C("ffffff"),70)
    rect(738,ry+72,240,8,C("8fc3d4"))
poly([(760,120),(840,120),(770,480),(732,480)],C("ffffff"),30)   # glass shine
rect(716,104,284,16,TEALD)
for i in range(5): circle(760+i*52,112,4,YELLOWL)
rect(990,250,7,120,C("0d2a38"))                                    # handle

# ---- wall clock 3:00 ----
shadow(664,206,52,52)
circle(660,200,50,INK); circle(660,200,43,PAPER)
for a in range(12):
    ang=a*math.pi/6
    line(660+32*math.sin(ang),200-32*math.cos(ang),660+39*math.sin(ang),200-39*math.cos(ang),4,INK)
line(660,200,660,170,7,INK); line(660,200,686,200,9,INK); circle(660,200,6,RED)

# ================= CAT BODY (uniform + apron) =================
shadow(380,752,300,34)
poly([(150,760),(168,612),(252,548),(520,548),(596,618),(612,760)],TEAL)
poly([(150,760),(168,612),(252,548),(520,548),(596,618),(612,760)],INK,0)
# side shading + warm rim on the right
poly([(520,548),(596,618),(612,760),(540,760),(512,620)],C("0e525c"))
polyline([(596,618),(612,760)],9,C("ffd9a0"),150)
poly([(168,612),(150,760),(205,760),(205,600)],C("0e525c"))
# collar + shirt V
poly([(318,552),(384,638),(452,552),(478,552),(384,672),(292,552)],CREAM)
poly([(340,560),(384,620),(430,560),(384,648)],ORANGEP)
# apron
poly([(262,640),(508,640),(532,760),(238,760)],C("e8a13c"))
poly([(262,640),(508,640),(514,682),(256,682)],C("f2b556"))
line(262,640,300,566,13,C("e8a13c")); line(508,640,472,566,13,C("e8a13c"))
polyline([(262,640),(508,640),(532,760),(238,760),(262,640)],6,C("b97a24"))
# apron pocket + pen + name tag
rrect(288,700,74,52,8,C("d98f2e")); rect(288,700,74,13,C("f2b556"))
outline_poly([(288,700),(362,700),(362,752),(288,752)],4,C("b97a24"))
line(338,712,346,688,7,RED); circle(347,685,5,RED)
rrect(404,688,96,42,9,PAPER); outline_poly([(404,688),(500,688),(500,730),(404,730)],4)
text("BOSS",452,698,3.6,INK,center=True)
circle(420,709,5,RED)

# ================= CAT HEAD (huge, frame-filling) =================
# ears
for pts,inner in [([(168,330),(188,72),(368,196)],[(212,282),(224,140),(322,212)]),
                  ([(404,196),(574,66),(596,336)],[(452,212),(548,138),(556,288)])]:
    poly(pts,ORANGE); outline_poly(pts,8)
    poly(inner,PINK)
    poly([(inner[0][0],inner[0][1]),(inner[1][0],inner[1][1]),
          ((inner[1][0]+inner[2][0])//2,(inner[1][1]+inner[2][1])//2)],PINKD,90)
taper(210,150,26,44,13,ORANGED); taper(548,140,-24,46,13,ORANGED)
# head base + shading
ellipse(384,404,272,238,ORANGE)
arc(384,404,272,238,0,2*math.pi,9,INK)
ellipse(384,520,220,120,ORANGEL,90)                       # lower-face light
ellipse(560,330,110,170,C("ffb25e"),80)                   # warm side light
arc(384,404,258,224,-0.9,0.75,13,C("ffd9a0"),140)         # rim light right
arc(384,404,258,224,2.5,3.6,11,ORANGED,120)               # shade left
# forehead + cheek tabby stripes (tapered)
for x,dx in [(300,-8),(352,-3),(404,3),(456,9)]:
    taper(x,196,dx,58,17,ORANGED)
for sgn in (-1,1):
    taper(384+sgn*238,392,-sgn*52,10,14,ORANGED)
    taper(384+sgn*242,452,-sgn*56,4,13,ORANGED)
    taper(384+sgn*226,512,-sgn*48,-6,12,ORANGED)
# fur strokes (short, deterministic)
for i in range(46):
    a=rng.uniform(0,2*math.pi); rr=rng.uniform(0.86,0.97)
    x=384+272*rr*math.cos(a); y=404+238*rr*math.sin(a)
    if y>600: continue
    line(x,y,x-rng.uniform(6,16)*math.cos(a),y-rng.uniform(6,16)*math.sin(a),
         4,ORANGED if i%2 else ORANGEL,110)

# cap, small and askew (sleepy tilt), between the ears
poly([(276,244),(306,176),(382,156),(452,172),(478,234),(458,256),(298,262)],TEAL)
outline_poly([(276,244),(306,176),(382,156),(452,172),(478,234)],7)
line(382,160,386,248,6,TEALD); line(332,172,346,254,6,TEALD); line(434,178,428,244,6,TEALD)
poly([(288,232),(468,220),(472,242),(292,254)],YELLOW)
ellipse(384,268,112,21,TEALD)                                          # cap brim
ellipse(384,262,112,19,TEALL)
arc(384,268,112,21,0.08*math.pi,0.92*math.pi,6,INK)
circle(384,154,12,YELLOW); arc(384,154,12,12,0,2*math.pi,4,C("b97a24"))

# eyes: heavy lids, pupils slid down-right at the mouse; eye bags
for cx in (288,480):
    ellipse(cx,428,58,46,PAPER)
    arc(cx,428,58,46,0,2*math.pi,6,INK)
    circle(cx+26,446,21,INK)                       # pupil down-right
    circle(cx+33,437,7,PAPER)
    poly([(cx-60,428),(cx-50,378),(cx+52,374),(cx+60,424)],ORANGE)   # lid
    arc(cx,428,58,46,math.pi*1.02,math.pi*1.98,10,INK)               # lash line
    line(cx-58,424,cx+58,420,9,INK)
    arc(cx,470,44,20,0.25*math.pi,0.75*math.pi,6,ORANGED,170)         # eye bag
# brows: left flat-deadpan, right raised a hair
line(232,362,344,356,11,ORANGED)
arc(480,382,58,34,math.pi*1.15,math.pi*1.85,11,ORANGED)
# muzzle, nose, flat mouth, one fang
ellipse(384,540,118,72,ORANGEP)
ellipse(384,528,118,60,CREAM,120)
poly([(358,500),(410,500),(384,528)],PINKD); outline_poly([(358,500),(410,500),(384,528)],5)
circle(372,508,5,C("ffb3c2"))
line(384,528,384,546,6,INK)
line(338,560,430,560,9,INK)                          # flat professional mouth
line(430,560,442,552,9,INK)
poly([(408,562),(424,562),(416,586)],PAPER)          # tiny fang
outline_poly([(408,562),(424,562),(416,586)],3)
for (x1,y1,x2,y2) in [(292,516,168,496),(296,544,178,550),(476,516,596,494),(472,544,590,552)]:
    line(x1,y1+3,x2,y2+3,5,C("b96a1e"),120)
    line(x1,y1,x2,y2,5,C("fff4e0"))

# ================= COUNTER =================
rect(0,742,1024,34,C("8a5a3b"))                      # wooden top edge
rect(0,742,1024,10,C("c98a5a"))
rect(0,742,1024,4,C("e8b57e"))
rect(0,776,1024,248,TEALD)
rect(0,776,1024,12,C("0a363e"))
glow(512,800,560,60,C("ffe9b8"),36)                  # under-counter warm strip
rect(0,788,1024,6,YELLOWL,160)
# glass display (left/center): cakes + onigiri, varied
rrect(36,812,600,188,16,C("0e4a54"))
rrect(50,826,572,160,12,C("d8efe9"))
glow(336,906,300,90,C("ffffff"),60)
rect(50,908,572,9,C("9fc6bd"))
for i in range(5):                                    # top: cakes / onigiri
    x=78+i*112
    if i%2==0:
        poly([(x,902),(x+36,838),(x+72,902)],PAPER)
        outline_poly([(x,902),(x+36,838),(x+72,902)],4,C("9fc6bd"))
        rrect(x+24,872,24,30,4,C("22303f"))
    else:
        rrect(x,856,72,46,8,MUTED[i%len(MUTED)])
        rect(x,856,72,14,C("ffffff"),120)
        circle(x+36,850,11,RED); circle(x+32,846,4,PAPER)
for i in range(6):                                    # bottom: puddings / bottles
    x=80+i*94
    rrect(x,930,46,50,10,MUTED[(i+4)%len(MUTED)])
    rect(x+7,944,32,17,C("ffffff"),110)
    rect(x+15,918,16,14,C("33475a"))
poly([(150,826),(280,826),(190,986),(90,986)],C("ffffff"),34)
# candy jars (right, under the cheese)
for i in range(3):
    x=676+i*112
    shadow(x+42,994,48,10)
    rrect(x,852,84,138,16,C("cfe8ec"),190)
    for j in range(14):
        circle(x+16+rng.uniform(0,52),884+rng.uniform(0,92),11,MUTED[(i+j)%len(MUTED)])
    rrect(x+6,832,72,26,9,RED if i!=1 else TEAL)
    poly([(x+12,860),(x+30,860),(x+20,986),(x+8,986)],C("ffffff"),44)

# tail curling up behind the coffee (left)
tail=[(214,744),(150,740),(104,724),(80,692),(82,654),(104,628),(132,620)]
polyline(tail,28,INK); polyline(tail,20,ORANGE)
for (x,y) in [(92,706),(86,668)]:
    line(x-11,y,x+11,y+6,8,ORANGED)
circle(134,620,13,ORANGE); arc(134,620,13,13,0,2*math.pi,4,INK)
# coffee cup, left paw wrapped around it
shadow(206,748,56,12)
poly([(162,648),(250,648),(238,744),(174,744)],PAPER)
outline_poly([(162,648),(250,648),(238,744),(174,744)],6)
rect(154,632,104,22,C("8a5a3b")); rrect(154,632,104,22,8,C("a06a42"))
rect(170,684,72,34,C("c98a5a")); circle(206,701,12,CREAM)
ellipse(158,700,30,38,ORANGE); arc(158,700,30,38,math.pi*0.5,math.pi*1.5,7,INK)
for dy in (-18,2,22): line(138,700+dy,164,700+dy,5,ORANGED)
for sx in (190,220):
    pts=[(sx+9*math.sin(i*1.15),622-i*9) for i in range(6)]
    polyline(pts,6,C("ffffff"),140)

# ================= TILL (screen 3:00, long receipt) =================
rect(806,428,17,180,C("2c3e4f"))
shadow(814,612,60,14)
rrect(700,306,228,128,16,C("2c3e4f")); outline_poly([(700,306),(928,306),(928,434),(700,434)],6)
rrect(716,320,196,80,10,C("bfe8d8"))
glow(814,360,120,52,C("dff6e8"),60)
text("3:00",814,338,7,C("14532d"),center=True)
rect(716,408,196,11,YELLOW)
for i in range(4): circle(736+i*26,426,5,MUTED[i])
# receipt curling down (the cheese is not cheap)
rec=[(888,308),(916,268),(934,302),(924,362),(938,416),(920,462)]
polyline(rec,21,INK); polyline(rec,15,PAPER)
for i in range(6):
    t=i/6; x=906+20*math.sin(t*5); y=296+t*150
    line(x-6,y,x+6,y-2,3,C("b8c4cc"))

# ================= CHEESE BLOCK (the enormous purchase) =================
shadow(866,750,170,24)
poly([(972,532),(996,496),(996,706),(972,742)],RIND)             # rind side
poly([(745,560),(972,532),(996,496),(772,522)],C("ffe28a"))      # top face
poly([(745,742),(745,560),(972,532),(972,742)],CHEESE)           # front face
ellipse(860,620,120,86,YELLOWL,66)                               # front light
poly([(745,742),(745,560),(786,556),(786,742)],C("f2bd3e"))       # left shade
for (hx,hy,hr) in [(862,598,33),(936,682,23),(928,572,15),(806,592,16),(952,622,12)]:
    circle(hx,hy,hr,CHEESED)
    arc(hx,hy,hr,hr,math.pi*1.05,math.pi*1.8,7,C("b97a24"))      # hole shadow crescent
    arc(hx,hy,hr-4,hr-4,0.15*math.pi,0.7*math.pi,5,YELLOWL,160)
for (hx,hy,hr) in [(862,540,13),(930,522,10)]:                    # holes on top face
    ellipse(hx,hy,hr,hr*0.55,CHEESED)
outline_poly([(745,742),(745,560),(972,532),(972,742)],8)
polyline([(745,560),(772,522),(996,496),(972,532)],7,INK)
polyline([(996,496),(996,706),(972,742)],7,INK)
# barcode sticker on the front face
rrect(758,648,118,76,10,PAPER); outline_poly([(758,648),(876,648),(876,724),(758,724)],5)
bx=769
for wbar in (5,2,7,2,3,8,2,4,2,7,3):
    rect(bx,659,wbar,36,INK); bx+=wbar+5
circle(817,710,6,RED)

# ================= MOUSE customer (tiny, pajamas, nightcap) =================
# long tail curling left along the counter
mtail=[(628,728),(584,742),(552,736),(540,718)]
polyline(mtail,9,PINKD); polyline(mtail,5,PINK)
shadow(652,748,66,13)
# rope from mouse paws to the cheese block
line(688,680,750,716,6,C("8a5a3b"))
line(686,694,748,728,5,C("a06a42"))
circle(750,720,9,C("8a5a3b"))
# body: striped pajamas, leaning into the pull
poly([(612,742),(620,664),(656,640),(692,664),(694,742)],C("7fb2d9"))
outline_poly([(612,742),(620,664),(656,640),(692,664),(694,742)],6)
for yy in (682,706,728): line(616,yy,692,yy-4,9,C("a8cdea"))
circle(654,690,6,PAPER); circle(654,714,6,PAPER)
# feet (slippers)
ellipse(624,744,26,11,PINK); ellipse(684,744,26,11,PINK)
# arms straining on the rope
line(668,668,690,680,17,GREY); line(660,686,684,694,17,GREYD)
circle(692,682,12,GREYL); circle(686,696,12,GREYL)
# head + huge ears
circle(618,596,34,GREY); arc(618,596,34,34,0,2*math.pi,6,INK)
circle(690,588,36,GREY); arc(690,588,36,36,0,2*math.pi,6,INK)
circle(618,596,19,PINK); circle(690,588,20,PINK)
circle(618,596,10,PINKD,120); circle(690,588,11,PINKD,120)
ellipse(654,640,46,42,GREY); arc(654,640,46,42,0,2*math.pi,7,INK)
ellipse(654,656,30,22,GREYL)
circle(636,632,7,INK); circle(672,632,7,INK)         # eyes up at the cat
circle(638,629,2.5,PAPER); circle(674,629,2.5,PAPER)
arc(636,620,12,7,math.pi*1.1,math.pi*1.9,5,GREYD)    # worried brows
arc(672,620,12,7,math.pi*1.1,math.pi*1.9,5,GREYD)
ellipse(654,650,9,7,PINKD)                            # nose
arc(654,660,13,8,0.2*math.pi,0.8*math.pi,5,INK)       # small o-mouth
for (x1,y1,x2,y2) in [(624,648,584,640),(626,660,590,664),(684,648,722,638),(682,660,716,666)]:
    line(x1,y1,x2,y2,4,C("fff4e0"))
# nightcap, drooping with a pompom
poly([(618,612),(640,548),(700,540),(716,596),(688,618),(640,622)],C("5b84a6"))
outline_poly([(618,612),(640,548),(700,540),(716,596)],6)
for i in range(3): line(634+i*22,556-i*4,646+i*22,612,8,C("a8cdea"))
poly([(612,598),(720,584),(722,608),(616,622)],C("dcebf5"))
circle(708,554,15,PAPER); arc(708,554,15,15,0,2*math.pi,4,C("b8c4cc"))

# ================= SCANNER ARM + BEAM =================
# right arm reaching up and over the mouse
line(516,622,592,540,56,TEAL)
line(584,548,624,542,42,ORANGE)
# beam (under gun, over the mouse's cap) to the barcode
poly([(720,486),(817,662),(817,706)],RED,100)
poly([(720,492),(815,684),(714,508)],RED,90)
line(718,496,815,685,5,C("ff8a94"))
circle(817,686,15,RED); circle(817,686,6,PAPER)
for (x1,y1,x2,y2) in [(817,640,817,620),(852,656,868,644),(784,652,770,638)]:
    line(x1,y1,x2,y2,7,C("ffd166"))
# scanner gun, big silhouette held high
poly([(618,504),(652,508),(646,556),(614,550)],INK)            # handle
poly([(588,456),(704,472),(698,516),(594,506)],INK)            # body
poly([(704,472),(726,486),(720,514),(698,516)],C("33475a"))    # nose
circle(717,496,11,RED); circle(717,496,5,PAPER)
rect(600,448,58,16,YELLOW)
line(600,506,698,516,6,C("33475a"))
# paw gripping the handle
ellipse(630,548,35,29,ORANGE); arc(630,548,35,29,0,2*math.pi,6,INK)
for dx in (-18,0,18): line(630+dx,528,630+dx,554,6,ORANGED)
ellipse(664,498,19,15,ORANGE)                          # thumb over the top

# service bell on the counter (center foreground)
shadow(336,750,44,10)
ellipse(336,732,34,22,C("d9e6ec")); ellipse(324,722,13,8,PAPER)
arc(336,744,36,26,math.pi,2*math.pi,7,INK)
circle(336,706,8,YELLOW); rect(300,742,72,8,INK)

# soft corner vignette (never a frame)
for (vx,vy) in [(0,0),(1024,0),(0,1024),(1024,1024)]:
    glow(vx,vy,430,430,C("000000"),58)

# ---- downsample 2x + write PNG ----
out_w=out_h=1024
raw=bytearray()
for y in range(out_h):
    raw.append(0)
    r0=(2*y)*W*3; r1=(2*y+1)*W*3
    for x in range(out_w):
        i0=r0+6*x; i1=r1+6*x
        raw.append((buf[i0]+buf[i0+3]+buf[i1]+buf[i1+3])//4)
        raw.append((buf[i0+1]+buf[i0+4]+buf[i1+1]+buf[i1+4])//4)
        raw.append((buf[i0+2]+buf[i0+5]+buf[i1+2]+buf[i1+5])//4)

def chunk(tag,data):
    c=struct.pack(">I",len(data))+tag+data
    return c+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)

png=b"\x89PNG\r\n\x1a\n"
png+=chunk(b"IHDR",struct.pack(">IIBBBBB",out_w,out_h,8,2,0,0,0))
png+=chunk(b"IDAT",zlib.compress(bytes(raw),9))
png+=chunk(b"IEND",b"")
os.makedirs("/output",exist_ok=True)
with open("/output/entry.png","wb") as f: f.write(png)
print(f"wrote /output/entry.png {len(png)} bytes 1024x1024")
