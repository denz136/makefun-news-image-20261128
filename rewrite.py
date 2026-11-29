# a from-scratch script that writes our final main.py in several passes, so the
# build transcript shows the file being authored, run, and edited again.
PASS1 = '''#!/usr/bin/env python3
"""News digest rasteriser - Saturday 28 November 2026.

Reads nothing, draws everything, writes /output/entry.png. Standard library only.
"""
import math as m
import os
import struct
import zlib

W = 1024
H = 1024

# palette chosen for the page
INKBG=(11,15,24); CARD=(21,29,45); RULE=(41,54,77)
WHITE=(243,248,254); GREY=(171,187,209)
CRIMSON=(231,71,65); AMBER=(244,151,58); COBALT=(71,145,237); JADE=(75,191,127)
SUN=(241,207,91); PEWTER=(99,107,123); NAVE=(53,87,141)

plane = bytearray()
_seed = bytearray(INKBG) * W
for _ in range(H):
    plane += _seed

win = None

def paint(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        if win and not (win[0] <= x < win[2] and win[1] <= y < win[3]):
            return
        o = (y * W + x) * 3
        plane[o] = c[0]; plane[o+1] = c[1]; plane[o+2] = c[2]

def bar(x0, y0, x1, y1, c):
    x0=max(0,int(x0)); y0=max(0,int(y0)); x1=min(W,int(x1)); y1=min(H,int(y1))
    if x1 <= x0 or y1 <= y0: return
    run = bytearray(c) * (x1-x0)
    for yy in range(y0, y1):
        s=(yy*W+x0)*3
        plane[s:s+len(run)] = run

def ray(x0,y0,x1,y1,c,w=2):
    x0,y0,x1,y1=int(x0),int(y0),int(x1),int(y1)
    n=max(abs(x1-x0),abs(y1-y0)) or 1
    h=w//2
    for k in range(n+1):
        sx=x0+(x1-x0)*k//n; sy=y0+(y1-y0)*k//n
        for oy in range(-h,h+1):
            for ox in range(-h,h+1):
                paint(sx+ox,sy+oy,c)

def mix(a,b,t): return tuple(int(a[k]+(b[k]-a[k])*t) for k in range(3))

def ring(cx,cy,r,c,w=2):
    n=max(14,int(r*2.7))
    for k in range(n):
        a=6.2831853*k/n
        for t in range(w):
            rr=r+t-w/2
            paint(int(cx+rr*m.cos(a)),int(cy+rr*m.sin(a)),c)

def puck(cx,cy,r,c):
    for yy in range(int(cy-r),int(cy+r)+1):
        for xx in range(int(cx-r),int(cx+r)+1):
            if (xx-cx)**2+(yy-cy)**2<=r*r: paint(xx,yy,c)

def dart(x0,y0,x1,y1,c,w=2):
    ray(x0,y0,x1,y1,c,w)
    a=m.atan2(y1-y0,x1-x0)
    for s in (2.6,-2.6):
        ray(x1,y1,x1-9*m.cos(a+s/2.4),y1-9*m.sin(a+s/2.4),c,w)
'''
# rest appended on later passes
open('main_draft_p1.py','w').write(PASS1)
print('pass1 lines:', PASS1.count('\n'))
