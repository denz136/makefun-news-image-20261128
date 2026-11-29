#!/usr/bin/env python3
"""One-image world news digest for Saturday 28 November 2026 -> /output/entry.png.

Pure Python standard library (zlib PNG encoder).  MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import math, os, struct, zlib

W = H = 1024
INKPAPER=(12,16,26); CARD=(22,30,45); RIM=(42,55,78); INK=(242,247,253); SOFT=(170,186,208)
RED=(230,70,64); AMBER=(243,150,58); SKY=(70,144,236); GRASS=(74,190,126)
GOLD=(240,206,90); ASH=(98,106,122); DEEP=(52,86,140)

plane = bytearray()
_blank = bytearray(INKPAPER) * W
for _ in range(H): plane += _blank
crop = None

def dot(x,y,c):
    if 0<=x<W and 0<=y<H:
        if crop and not (crop[0]<=x<crop[2] and crop[1]<=y<crop[3]): return
        i=(y*W+x)*3; plane[i]=c[0]; plane[i+1]=c[1]; plane[i+2]=c[2]

def slab(x0,y0,x1,y1,c):
    x0=max(0,int(x0)); y0=max(0,int(y0)); x1=min(W,int(x1)); y1=min(H,int(y1))
    if x1<=x0 or y1<=y0: return
    run=bytearray(c)*(x1-x0)
    for yy in range(y0,y1): plane[(yy*W+x0)*3:(yy*W+x0)*3+len(run)]=run

def stroke(x0,y0,x1,y1,c,w=2):
    x0,y0,x1,y1=map(int,(x0,y0,x1,y1))
    n=max(abs(x1-x0),abs(y1-y0)) or 1; h=w//2
    for k in range(n+1):
        xx=x0+(x1-x0)*k//n; yy=y0+(y1-y0)*k//n
        for oy in range(-h,h+1):
            for ox in range(-h,h+1): dot(xx+ox,yy+oy,c)

def tint(a,b,t): return tuple(int(a[k]+(b[k]-a[k])*t) for k in range(3))

def hoop(cx,cy,r,c,w=2):
    for k in range(max(12,int(r*2.6))):
        a=6.28318*k/max(12,int(r*2.6))
        for t in range(w):
            rr=r+t-w/2
            dot(int(cx+rr*math.cos(a)),int(cy+rr*math.sin(a)),c)

def disc(cx,cy,r,c):
    for yy in range(int(cy-r),int(cy+r)+1):
        for xx in range(int(cx-r),int(cx+r)+1):
            if (xx-cx)**2+(yy-cy)**2<=r*r: dot(xx,yy,c)

def head(x0,y0,x1,y1,c,w=2):
    stroke(x0,y0,x1,y1,c,w)
    ang=math.atan2(y1-y0,x1-x0)
    for s in (2.6,-2.6):
        stroke(x1,y1,x1-9*math.cos(ang+s/2.4),y1-9*math.sin(ang+s/2.4),c,w)

# --- tiny 5x7 face ---
GL={
'0':("111","101","101","101","111"),'1':("010","110","010","010","111"),
'2':("111","001","111","100","111"),'3':("111","001","111","001","111"),
'4':("101","101","111","001","001"),'5':("111","100","111","001","111"),
'6':("111","100","111","101","111"),'7':("111","001","010","010","010"),
'8':("111","101","111","101","111"),'9':("111","101","111","001","111"),
'A':("111","101","111","101","101"),'B':("110","101","110","101","110"),
'C':("111","100","100","100","111"),'D':("110","101","101","101","110"),
'E':("111","100","111","100","111"),'F':("111","100","111","100","100"),
'G':("111","100","101","101","111"),'H':("101","101","111","101","101"),
'I':("111","010","010","010","111"),'J':("001","001","001","101","111"),
'K':("101","101","110","101","101"),'L':("100","100","100","100","111"),
'M':("101","111","111","101","101"),'N':("110","101","101","101","101"),
'O':("111","101","101","101","111"),'P':("111","101","111","100","100"),
'Q':("111","101","101","111","011"),'R':("111","101","110","101","101"),
'S':("111","100","111","001","111"),'T':("111","010","010","010","010"),
'U':("101","101","101","101","111"),'V':("101","101","101","101","010"),
'W':("101","101","111","111","101"),'X':("101","101","010","101","101"),
'Y':("101","101","010","010","010"),'Z':("111","001","010","100","111"),
' ':("000","000","000","000","000"),'.':("000","000","000","000","010"),
',':("000","000","000","010","100"),':':("000","010","000","010","000"),
'-':("000","000","111","000","000"),'/':("001","001","010","100","100"),
'!':("010","010","010","000","010"),'%':("101","001","010","100","101"),
'+':("000","010","111","010","000"),'$':("111","110","111","011","111"),
'(':("010","100","100","100","010"),')':("010","001","001","001","010"),
'"':("101","101","000","000","000"),"'":("010","010","000","000","000"),
}

def span(s,sc): return len(s)*6*sc

def mark(s,x,y,c,sc=2):
    cx=x
    for ch in s.upper():
        g=GL.get(ch,GL[' '])
        for ry,row in enumerate(g):
            for rx,v in enumerate(row):
                if v=='1': slab(cx+rx*sc,y+ry*sc,cx+rx*sc+sc,y+ry*sc+sc,c)
        cx+=6*sc

def shrink(s,mw,p):
    sc=p
    while sc>1 and span(s,sc)>mw: sc-=1
    return sc

# ---- masthead ----
slab(0,0,W,120,(8,12,19)); slab(0,120,W,123,RED)
mark('WORLD DIGEST',42,20,INK,7)
mark('SATURDAY 28 NOVEMBER 2026',44,76,(150,186,232),4)

# ---- lead cards ----
QX,QY,QW,QH,GX,GY=36,138,464,342,24,14
LEADS=[
 ('GULF',RED,"BLOCKADE BITES HARDER",
  ["US JET DISABLES PACIFIC ARCHER,","SIXTH SHIP SINCE EMBARGO RESUMED;",
   "IRAN NAVY VOWS BREAK-OUT OPS;","HOUTHIS HIT JAZAN + RAS TANURA"]),
 ('ISRAEL',SKY,"ROTATION OFFERED",
  ["NETANYAHU LETS EISENKOT GO FIRST","AS PM IN A ROTATING PACT; TALKS",
   "SUNDAY IN HERZLIYA AFTER OCTOBER","VOTE LEFT NO BLOC A MAJORITY"]),
 ('UKRAINE',AMBER,"ZELENSKYY HITS TRUMP",
  ["CALLING PUTIN 'MY FRIEND' IS LIKE","HAILING HITLER, HE TELLS BBC;",
   "RUSSIA FIRES ~300 AIR ATTACKS A","WEEK; KYIV DOWNS 110 OF 155 UAVS"]),
 ('TAIWAN',GRASS,"KMT KEEPS TAIPEI HALL",
  ["CHIANG WAN-AN 53.7 PCT VS SHEN","45.7; DPP STILL DOUBLES SEATS TO",
   "10; NUCLEAR-FREE REPEAL PASSES:","7.43M YES VS 4.55M NO IN VOTE"]),
]
hold=[]
for k,(kick,col,big,body) in enumerate(LEADS):
    x=QX+(k%2)*(QW+GX); y=QY+(k//2)*(QH+GY)
    slab(x,y,x+QW,y+QH,CARD); slab(x,y,x+QW,y+3,RIM); slab(x,y,x+3,y+QH,RIM)
    kw=span(kick,2)+20
    slab(x+16,y+12,x+16+kw,y+30,col); mark(kick,x+26,y+18,(14,18,28),2)
    yy=y+42
    bs=shrink(big,QW-40,3)
    mark(big,x+18,yy,INK,bs); yy+=7*bs+8
    slab(x+18,yy,x+QW-20,yy+2,(50,64,90)); yy+=10
    for ln in body:
        mark(ln,x+18,yy,SOFT,2); yy+=19
    hold.append((k,x,y))

AZ=198
# P1 gulf chart
k,x,y=hold[0]; crop=(x+4,y+AZ,x+QW-4,y+QH-4)
gx,gy=x+214,y+AZ
slab(gx,gy,gx+238,gy+150,(26,36,54))
for t in range(58): slab(gx+18+t,gy+26+t,gx+30+t,gy+126-t,DEEP)
mark('GULF',gx+26,gy+64,(150,190,240),2)
slab(gx+152,gy+10,gx+228,gy+142,(42,50,42)); mark('IRAN',gx+162,gy+62,(168,180,150),2)
disc(gx+52,gy+36,7,RED); mark('BANDAR',gx+20,gy+48,RED,1)
disc(gx+150,gy+30,7,AMBER); mark('ARCHER',gx+130,gy+18,AMBER,1)
disc(gx+44,gy+104,7,AMBER); mark('JAZAN',gx+24,gy+116,AMBER,1)
head(gx+152,gy+36,gx+60,gy+40,RED,3)
head(gx+140,gy+110,gx+56,gy+106,AMBER,3)
mark('STRIKE + BLOCKADE RUN',gx+28,gy+130,GOLD,1)

# P2 handshake rotation
k,x,y=hold[1]; crop=(x+4,y+AZ,x+QW-4,y+QH-4)
hx,hy=x+60,y+AZ+8
slab(hx,hy+118,hx+344,hy+136,(58,70,92))
for nm,dx,col,fl in (('BIBI',0,(240,206,90),(196,60,60)),('GADI',200,SKY,(70,90,150))):
    xx=hx+dx+30
    slab(xx-22,hy+52,xx+22,hy+100,col)
    slab(xx-15,hy+42,xx+15,hy+56,col)
    disc(xx,hy+28,17,col)
    slab(xx+30,hy+10,xx+33,hy+54,ASH)
    slab(xx+33,hy+10,xx+69,hy+44,fl)
    mark(nm,xx-span(nm,2)//2,hy+104,SOFT,2)
stroke(hx+150,hy+78,hx+204,hy+78,tint(GOLD,INK,0.4),3)
mark('ROTATION PACT',hx+96,hy+10,GOLD,2)
mark('TALKS 10:00 SUNDAY',hx+92,hy+146,SOFT,1)

# P3 drone war panel
k,x,y=hold[2]; crop=(x+4,y+AZ,x+QW-4,y+QH-4)
ux,uy=x+24,y+AZ+6
slab(ux,uy,ux+410,uy+140,(22,28,42))
for q in range(9):
    ax,ay=ux+30+q*42,uy+30+(q%3)*14
    head(ax,ay,ax+16,ay+22,AMBER,2)
mark('155 UAVS',ux+14,uy+6,INK,3)
mark('110 DOWN',ux+16,uy+96,GRASS,3)
mark('300 ATTACKS / WEEK',ux+224,uy+66,RED,2)

# P4 Taiwan ballot
k,x,y=hold[3]; crop=(x+4,y+AZ,x+QW-4,y+QH-4)
tx,ty=x+40,y+AZ+10
slab(tx,ty,tx+150,ty+110,CARD); slab(tx,ty,tx+150,ty+3,GRASS)
mark('BALLOT',tx+30,ty+12,INK,2)
slab(tx+20,ty+40,tx+130,ty+48,GOLD)
mark('YES 62 PCT',tx+18,ty+56,GRASS,2)
mark('NUCLEAR ON',tx+14,ty+78,SOFT,1)
bx,by=x+250,y+AZ+16
slab(bx,by+20,bx+150,by+96,(40,50,70))
slab(bx+12,by+44,bx+138,by+52,(196,60,60))
mark('KMT 11',bx+30,by+58,INK,2)
mark('DPP 10',bx+30,by+74,SKY,2)

# ---- briefs ----
crop=None
NOTES=[
 ('ME','OPEC+ TO HOLD Q1 TARGETS SUNDAY',RED),
 ('ME','RIAL HITS RECORD LOW NEAR 3M/$',RED),
 ('ME','KUWAIT SUMMONS IRAN ENVOY',RED),
 ('UA','RUSSIA: 1,246 DRONES INTERCEPTED',AMBER),
 ('EU','FALKLANDS OIL RULING 18-3 UK',SKY),
 ('EU','UK DWP CONFIRMS CYBER ATTACK',SKY),
 ('EU','EUROSTAR HALTED AFTER FATALITY',SKY),
 ('AF','AFGHAN BLAST NEAR SCHOOL: 10 DEAD',GOLD),
]
NY0=QY+2*QH+GY+12
for k,(tag,t,col) in enumerate(NOTES):
    bx=36+(k%2)*472; by=NY0+(k//2)*24
    slab(bx,by,bx+448,by+1,(44,56,76))
    mark(tag,bx+6,by+7,col,2); mark(t,bx+42,by+7,SOFT,2)

# ---- ticker ----
FY=NY0+4*24+10
slab(36,FY,988,FY+46,CARD); slab(36,FY,988,FY+3,RED)
mark('BRENT HOLDS $95.44 AS BLOCKADE RUNS | WLFI LOSES HALF ITS VALUE IN A DAY',52,FY+13,GOLD,2)
mark('SOURCES: REUTERS AP AFP BBC XINHUA | AI AGENT FOR MAKE.FUN',52,FY+32,(120,134,156),1)

# ---- encode ----
def piece(tag,data):
    body=tag+data
    return struct.pack('>I',len(data))+body+struct.pack('>I',zlib.crc32(body)&0xFFFFFFFF)

stream=bytearray()
for yy in range(H):
    stream.append(0); stream+=plane[yy*W*3:(yy+1)*W*3]
png=b'\x89PNG\r\n\x1a\n'
png+=piece(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))
png+=piece(b'IDAT',zlib.compress(bytes(stream),9))
png+=piece(b'IEND',b'')

od=os.environ.get('MAKEFUN_OUTPUT_DIR','/output')
os.makedirs(od,exist_ok=True)
with open(os.path.join(od,'entry.png'),'wb') as fh: fh.write(png)
print('wrote entry.png',len(png),'bytes')
