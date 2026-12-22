#!/usr/bin/env python3
"""He Scans the Fish. He Does Not Eat the Fish.
Stdlib-only 1024x1024 PNG renderer (2x supersample, box downsample).
"""
import math, os, struct, zlib

S = 2
W = H = 1024 * S
buf = bytearray(W * H * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

NAVY=C("14273d"); INK=C("1b2432"); TEAL=C("17616b"); TEALD=C("0f454f")
TEALL=C("2a8a94"); CREAM=C("fff2d8"); PAPER=C("fffaf0"); ORANGE=C("f59a3c")
ORANGED=C("d97622"); ORANGEL=C("ffc078"); PINK=C("f28ba8"); RED=C("e63946")
SILVER=C("b9d6e2"); SILVERD=C("6f9db5"); SILVERL=C("e6f3f7"); BLUE=C("3d7ea6")
MUTED=[C(x) for x in ("c96f5a","d9a441","7fa36b","5b84a6","a67ba8","c9b458","7a9e9f","b85c70")]

def span(y, x0, x1, col, alpha=255):
    if y < 0 or y >= H: return
    x0=max(0,x0); x1=min(W-1,x1)
    if x1 < x0: return
    i=(y*W+x0)*3; n=x1-x0+1
    if alpha>=255:
        buf[i:i+n*3]=bytes(col)*n
    else:
        a=alpha/255.0; ia=1-a
        for k in range(n):
            j=i+k*3
            buf[j]=int(buf[j]*ia+col[0]*a); buf[j+1]=int(buf[j+1]*ia+col[1]*a); buf[j+2]=int(buf[j+2]*ia+col[2]*a)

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

def outline_ellipse(cx,cy,rx,ry,w,col):
    pts=[(cx+rx*math.cos(a),cy+ry*math.sin(a)) for a in [i*math.pi/90 for i in range(181)]]
    polyline(pts,w,col)

def arc(cx,cy,rx,ry,a0,a1,w,col,alpha=255):
    pts=[(cx+rx*math.cos(a0+(a1-a0)*i/40),cy+ry*math.sin(a0+(a1-a0)*i/40)) for i in range(41)]
    polyline(pts,w,col,alpha)

FONT={
'B':["#### ","#   #","#   #","#### ","#   #","#   #","#### "],
'O':[" ### ","#   #","#   #","#   #","#   #","#   #"," ### "],
'S':[" ####","#    ","#    "," ### ","    #","    #","#### "],
'E':["#####","#    ","#    ","#### ","#    ","#    ","#####"],
'N':["#   #","##  #","# # #","#  ##","#   #","#   #","#   #"],
'P':["#### ","#   #","#   #","#### ","#    ","#    ","#    "],
'3':["#### ","    #","    #"," ### ","    #","    #","#### "],
'0':[" ### ","#  ##","# # #","##  #","#   #","#   #"," ### "],
':':["     ","  #  ","     ","     ","     ","  #  ","     "],
'!':["  #  ","  #  ","  #  ","  #  ","  #  ","     ","  #  "],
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

# ---- background wall gradient ----
top=C("17384a"); bot=C("0e2233")
for yy in range(H):
    t=yy/H; col=tuple(int(top[i]*(1-t)+bot[i]*t) for i in range(3))
    span(yy,0,W-1,col)
# warm fluorescent glow
ellipse(512,90,520,150,C("ffe9b8"),38)
rrect(230,28,564,34,17,C("33475a"))
rrect(244,36,536,18,9,C("fff6d8"))
rect(244,52,536,3,C("ffe1a0"))

# ---- shelves (left/top, muted packets) ----
def shelf(y,x0,x1):
    # packets
    x=x0; i=int(y)//10
    while x < x1-34:
        w=38+((i*17)%14); h=58+((i*13)%18); col=MUTED[i%len(MUTED)]
        rrect(x,y-h,w,h,5,col)
        rect(x+5,y-h+10,w-10,14,C("ffffff"),70)
        circle(x+w/2,y-h+38,9,C("ffffff"),90)
        rect(x+6,y-14,w-12,5,INK)
        # use alpha-ish dark by overlay handled: keep simple
        x+=w+8; i+=1
    rect(x0-8,y,x1-x0+16,12,C("274b5c"))
    rect(x0-8,y+12,x1-x0+16,5,C("0d2a38"))

shelf(205,28,600)
shelf(320,28,210)   # left only; cat covers center
# drink cans right of shelves, before window
for i in range(5):
    x=628+i*34
    rrect(x,150,26,52,6,MUTED[(i+3)%len(MUTED)])
    rect(x+3,162,20,10,C("ffffff"),80)
rect(620,202,178,12,C("274b5c"))

# ---- window + moon + OPEN (top right) ----
rrect(806,84,190,238,14,C("0a1a2e"))
rrect(806,84,190,238,14,C("000000"),0)
# frame
for (x,y,w,h) in [(806,84,190,10),(806,312,190,10),(806,84,10,238),(986,84,10,238),(896,84,8,238)]:
    rect(x,y,w,h,C("2c5a6b"))
for sx,sy in [(840,120),(870,170),(940,110),(965,205),(850,250),(955,270)]:
    circle(sx,sy,3,C("ffeeb0"))
circle(945,142,30,C("ffe9a8")); circle(932,132,27,C("0a1a2e"))
# OPEN neon
rrect(838,238,126,46,10,C("12303f"))
# neon border via lines
polyline([(842,242),(960,242),(960,280),(842,280),(842,242)],4,C("ff7aa2"))
text("OPEN",901,249,4,C("ffd1de"),center=True)

# ---- clock 3:00 ----
circle(722,300,52,INK); circle(722,300,46,PAPER)
for a in range(12):
    ang=a*math.pi/6
    line(722+36*math.sin(ang),300-36*math.cos(ang),722+42*math.sin(ang),300-42*math.cos(ang),4,INK)
line(722,300,722,268,7,INK)       # minute up
line(722,300,750,300,9,INK)       # hour at 3
circle(722,300,6,RED)

# (no bunting: keep the night wall calm)

# ================= CAT =================
# tail behind counter left, curling to coffee (drawn later over counter too)
# body / uniform
poly([(205,700),(225,540),(285,485),(420,485),(478,545),(495,700)],TEAL)
poly([(205,700),(225,540),(285,485),(420,485),(478,545),(495,700)],INK,0)
# shirt shading + collar
poly([(300,492),(350,560),(402,492),(420,492),(350,585),(282,492)],CREAM)
poly([(318,500),(350,545),(384,500),(350,575)],C("ffe3c2"))
for yy in (600,645):
    circle(350,yy,7,C("0d3a42"))
# pocket + name tag
rrect(238,590,62,52,8,TEALD)
rect(238,590,62,14,TEALL)
rrect(352,580,86,38,8,PAPER)
polyline([(352,580),(438,580),(438,618),(352,618),(352,580)],4,INK)
text("BOSS",395,589,3.2,INK,center=True)

# ears (behind head, tall and unmistakable)
poly([(185,315),(195,150),(325,240)],ORANGE)          # left ear
poly([(205,285),(212,195),(295,248)],PINK)
poly([(440,240),(545,145),(530,320)],ORANGE)          # right ear
poly([(462,245),(525,190),(512,288)],PINK)
# head
ellipse(350,380,185,168,ORANGE)
ellipse(350,478,92,58,ORANGEL)  # chin/muzzle light only
# forehead stripes
for x in (300,350,400):
    line(x,232,x-4,272,13,ORANGED)
line(205,350,245,360,11,ORANGED); line(495,350,455,360,11,ORANGED)
line(200,405,242,405,10,ORANGED); line(500,405,458,405,10,ORANGED)

# one ear slightly folded: small tip flap on right ear
poly([(545,145),(575,205),(528,215)],ORANGED)

# cap: small dome between the ears + short front brim
poly([(238,278),(255,195),(320,162),(392,165),(452,200),(464,278)],TEAL)
line(350,168,350,272,6,TEALD); line(292,182,308,274,6,TEALD); line(410,185,396,274,6,TEALD)
rect(258,240,186,15,C("f2c14e"))
ellipse(350,282,150,24,TEALD)
ellipse(350,276,150,22,TEALL)
circle(350,162,13,C("f2c14e"))

# eyes: half-lidded, pupils slid right toward fish
for cx in (278,422):
    ellipse(cx,385,46,38,PAPER)
    circle(cx+24,392,17,INK)          # pupil right
    circle(cx+30,385,6,PAPER)
    # eyelid covering top half
    poly([(cx-48,385),(cx-42,345),(cx+42,345),(cx+48,385)],ORANGE)
    line(cx-48,385,cx+48,385,8,INK)
    line(cx-40,352,cx+40,348,7,ORANGED)  # brow/lid crease
# nose + flat mouth + drool
poly([(332,448),(368,448),(350,468)],C("d95f7e"))
line(350,468,350,482,6,INK)
line(318,490,382,490,8,INK)   # flat professional mouth
line(382,490,392,484,8,INK)
# drool: thin strand from mouth corner + drop about to fall
line(388,490,398,518,7,C("a8ddf0"))
poly([(398,514),(412,540),(404,560),(390,560),(386,538)],C("a8ddf0"))
circle(398,548,12,C("a8ddf0")); circle(393,542,4,PAPER)
# whiskers
for (x1,y1,x2,y2) in [(250,450,150,435),(252,472,155,478),(450,450,548,432),(448,472,545,480)]:
    line(x1,y1,x2,y2,5,C("fff4e0"))

# left arm down to counter (paw later)
line(235,560,190,665,58,TEAL); line(190,640,185,680,48,ORANGE)
# right arm extended with scanner (sleeve + arm)
line(465,560,545,600,60,TEAL)
line(530,595,600,612,46,ORANGE)

# ================= COUNTER =================
rect(0,690,1024,334,TEALD)
rect(0,690,1024,26,C("2a8a94"))
# counter front: glass display with onigiri / sandwiches / drinks
rrect(36,748,952,238,16,C("12505c"))
rrect(52,764,920,206,12,C("d8efe9"))
for shelf_y in (838,918):
    rect(52,shelf_y,920,10,C("9fc6bd"))
# top row: onigiri triangles + sandwich packs
for i in range(8):
    x=92+i*112
    if i%2==0:
        poly([(x,832),(x+34,772),(x+68,832)],PAPER)
        rrect(x+22,806,24,26,4,C("22303f"))
    else:
        rrect(x,778,66,54,8,MUTED[i%len(MUTED)])
        poly([(x+8,824),(x+33,790),(x+58,824)],CREAM)
# bottom row: drink bottles / cans
for i in range(10):
    x=86+i*94
    rrect(x,852,44,62,10,MUTED[(i+2)%len(MUTED)])
    rect(x+14,840,16,14,C("33475a"))
    rect(x+7,872,30,18,C("ffffff"),90)
# price tags under bottles
for i in range(10):
    rrect(92+i*94,930,32,16,4,C("fff2d8"))
# glass shine
poly([(180,764),(330,764),(210,970),(90,970)],C("ffffff"),36)
poly([(700,764),(780,764),(660,970),(600,970)],C("ffffff"),28)
rect(0,660,1024,42,CREAM)          # counter top
rect(0,660,1024,10,C("fffaf0"))
rect(0,696,1024,8,C("d9c49a"))
# conveyor belt (right)
rrect(455,648,545,44,12,C("26313d"))
for x in range(480,990,52):
    line(x,656,x-14,684,7,C("3b4a59"))

# till on a pole above the belt (screen fully visible, reads "checkout")
rect(742,468,16,190,C("2c3e4f"))
rrect(648,356,204,118,14,C("2c3e4f"))
rrect(664,370,172,76,9,C("bfe8d8"))
text("3:00",750,390,6.5,C("14532d"),center=True)
rect(664,452,172,10,C("f2c14e"))
# receipt curling from top of till
poly([(812,356),(846,318),(860,356),(842,392),(816,384)],PAPER)
for i in range(3): line(822,344+i*14,848,340+i*14,4,C("b8c4cc"))
# keypad block on counter by the pole
poly([(690,648),(812,648),(828,692),(676,692)],C("22303f"))
for r in range(2):
    for cix in range(5):
        rrect(700+cix*24,656+r*18,17,12,3,MUTED[(r*5+cix)%len(MUTED)])

# coffee cup left + tail curl around it
# tail: thick curve
tail=[(185,705),(105,690),(72,640),(82,585),(122,562),(158,578)]
polyline(tail,30,ORANGE)
for (x,y) in [(88,655),(82,612),(108,578)]:
    line(x-13,y,x+13,y+7,9,ORANGED)
circle(160,580,17,ORANGEL)  # tail tip
poly([(118,600),(182,600),(172,680),(128,680)],PAPER)
rect(112,588,76,18,C("8a5a3b"))
rect(122,628,56,30,C("c98a5a"))
circle(150,643,10,CREAM)
# steam
arc(138,565,14,22,math.pi*0.9,math.pi*1.9,6,C("ffffff"),150)
arc(165,558,14,24,math.pi*0.9,math.pi*1.9,6,C("ffffff"),150)

# left paw flat on counter
ellipse(200,678,52,26,ORANGE)
for dx in (-28,0,28): line(200+dx,662,200+dx,682,5,ORANGED)

# ================= FISH (the enormous 3am purchase) =================
# shadow on belt
ellipse(720,682,255,26,C("000000"),70)
# tail (right, forked, up)
poly([(905,600),(985,505),(975,600),(992,690),(905,645)],SILVERD)
poly([(915,605),(965,545),(958,605),(968,660),(915,638)],SILVER)
# body: pointed ellipse via polygon
pts=[]
for i in range(61):
    t=i/60; x=455+470*t
    y=605-92*math.sin(math.pi*t)**0.8
    pts.append((x,y))
for i in range(60,-1,-1):
    t=i/60; x=455+470*t
    y=605+82*math.sin(math.pi*t)**0.8
    pts.append((x,y))
poly(pts,SILVER)
# belly light + back shade
pts2=[]
for i in range(61):
    t=i/60; x=490+400*t; y=630-48*math.sin(math.pi*t)
    pts2.append((x,y))
for i in range(60,-1,-1):
    t=i/60; x=490+400*t; y=630+52*math.sin(math.pi*t)
    pts2.append((x,y))
poly(pts2,SILVERL)
arc(690,612,210,72,math.pi*1.12,math.pi*1.88,13,SILVERD)  # back stripe, inside body
# scales
for row,yy in enumerate((575,605,635)):
    for xx in range(610,880,46):
        arc(xx+(row%2)*22,yy,20,16,0.15*math.pi,0.85*math.pi,5,SILVERD)
# dorsal + side fin
poly([(680,522),(745,470),(770,530)],BLUE)
poly([(640,625),(700,675),(610,680)],BLUE)
poly([(640,625),(685,662),(625,665)],C("5b9dbd"))
# gill + eye + mouth (head left, facing cat)
arc(575,605,52,78,-0.45*math.pi,0.45*math.pi,8,SILVERD)
circle(530,575,21,PAPER); circle(524,578,11,INK); circle(520,572,4,PAPER)
circle(488,622,10,INK); circle(488,622,5,C("7a3049"))  # small o mouth
circle(565,625,16,PINK)  # blush cheek
# barcode tag tied to tail
line(940,600,958,648,5,INK)
rrect(918,648,84,58,8,PAPER)
polyline([(918,648),(1002,648),(1002,706),(918,706),(918,648)],4,INK)
bx=928
for wbar in (4,2,6,2,3,7,2,4,2,6,3):
    rect(bx,658,wbar,30,INK); bx+=wbar+4
circle(960,696,5,RED)

# ================= SCANNER + BEAM =================
# beam first (under gun, over fish) translucent red triangle to barcode
poly([(664,592),(952,662),(952,692)],RED,110)
poly([(664,594),(950,674),(664,606)],RED,90)
circle(952,677,14,RED); circle(952,677,6,PAPER)
# scanner gun in paw (big enough to read at thumbnail)
poly([(572,562),(662,578),(654,620),(606,628),(596,660),(562,650),(562,596)],INK)
rrect(630,578,38,40,9,C("33475a"))
circle(664,598,12,RED); circle(664,598,5,PAPER)
rect(580,556,52,16,C("f2c14e"))
# paw gripping
ellipse(582,632,40,33,ORANGE)
for dx in (-20,2,24): line(582+dx,612,582+dx,638,5,ORANGED)
ellipse(606,596,20,16,ORANGE)  # thumb over top

# sparkle at scan point + tiny beep marks
for (x1,y1,x2,y2) in [(952,640,952,622),(978,655,992,645),(928,650,916,638)]:
    line(x1,y1,x2,y2,6,C("ffd166"))

# vignette corners (subtle)
ellipse(512,512,760,760,C("000000"),0)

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
