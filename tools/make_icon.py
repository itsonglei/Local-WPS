"""Build a font-independent multi-size Windows ICO from the approved raster draft.

The embedded source is a 128x128 indexed RGBA raster; larger frames interpolate
it. Tiny frames retain the simplified 文 glyph. Standard-library only.
"""
from pathlib import Path
import struct
import base64
import zlib
import hashlib

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'launcher/windows/app.ico'
WHITE = (255,255,255,255)
DATA = (
    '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'
    '7O3tKOP38PGesu2lUf8vA2q7Hg=='
)
RAW = zlib.decompress(base64.b64decode(DATA, validate=True))
assert len(RAW) == 256 + 128 * 128
assert hashlib.sha256(RAW).hexdigest() == "86a44ce89aac40990d758e5f467b668436a453178ee2f83edb307989ce8555bb"
PALETTE = [tuple(RAW[i:i+4]) for i in range(0,256,4)]
INDICES = RAW[256:]

def sample(x,y):
    x=max(0,min(127,x*2-0.5))
    y=max(0,min(127,y*2-0.5))
    ix,iy=int(x),int(y)
    fx,fy=x-ix,y-iy
    points=[(ix,iy,(1-fx)*(1-fy)),(min(ix+1,127),iy,fx*(1-fy)),
            (ix,min(iy+1,127),(1-fx)*fy),(min(ix+1,127),min(iy+1,127),fx*fy)]
    values=[(PALETTE[INDICES[py*128+px]],w) for px,py,w in points]
    alpha=sum(v[3]*w for v,w in values)
    return tuple(round(sum(v[c]*v[3]*w for v,w in values)/alpha) if alpha else 0 for c in range(3))+(round(alpha),)

GLYPHS = {
    "小": [[(5,0),(5,11),(3,12)],[(2,4),(0,9)],[(8,4),(10,9)]],
    "文": [[(4,0),(6,2)],[(0,3),(12,3)],[(2,4),(4,8),(8,11),(12,14)],[(10,4),(8,8),(4,12),(0,14)]],
    "的": [[(3,0),(2,3)],[(0,3),(5,3),(5,12),(0,12),(0,3)],[(0,7),(5,7)],[(8,0),(6,5)],[(7,3),(12,3),(12,12),(10,13),(8,13)],[(8,6),(10,8)]],
    "W": [[(0,0),(2,8),(5,3),(8,8),(10,0)]],
    "P": [[(0,8),(0,0),(5,0),(7,2),(7,3),(5,4),(0,4)]],
    "S": [[(7,0),(2,0),(0,2),(1,3),(6,5),(7,6),(5,8),(0,8)]],
}

def glyph(char, x, y, sx, sy, width):
    return [(x+ax*sx,y+ay*sy,x+bx*sx,y+by*sy,width/2)
            for path in GLYPHS[char] for (ax,ay),(bx,by) in zip(path,path[1:])]

FULL = (glyph("小",5,22,0.9,0.9,1.8)
        + glyph("文",20,8,2.0,2.25,3.5)
        + glyph("的",48,22,0.85,0.9,1.65)
        + glyph("W",14,48,1.1,0.95,2.1)
        + glyph("P",29,48,1.1,0.95,2.1)
        + glyph("S",41,48,1.1,0.95,2.1))
# At 16 px the complete wording is unreadable. Keep the hero glyph alone.
SMALL = glyph("文",13,9,3.15,3.25,4.6)

def color(x,y,strokes):
    r=12
    dx=max(0,r-x,x-(64-r))
    dy=max(0,r-y,y-(64-r))
    if dx*dx+dy*dy>r*r:
        return (0,0,0,0)
    for ax,ay,bx,by,radius in strokes:
        vx,vy=bx-ax,by-ay
        t=max(0,min(1,((x-ax)*vx+(y-ay)*vy)/(vx*vx+vy*vy)))
        if (x-ax-t*vx)**2+(y-ay-t*vy)**2<=radius*radius:
            return WHITE
    if x+y>99:
        return (12,146,111,255)
    return (25,83,220,255)

def frame(n):
    pixels=bytearray()
    strokes=SMALL
    for iy in reversed(range(n)):
        for ix in range(n):
            vals=[(color((ix+(sx+.5)/4)*64/n,(iy+(sy+.5)/4)*64/n,strokes) if n<=16 else sample((ix+(sx+.5)/4)*64/n,(iy+(sy+.5)/4)*64/n)) for sy in range(4) for sx in range(4)]
            a=sum(v[3] for v in vals)
            rgb=[round(sum(v[i]*v[3] for v in vals)/a) if a else 0 for i in range(3)]
            pixels.extend((rgb[2],rgb[1],rgb[0],round(a/16)))
    mask=b'\0'*(((n+31)//32)*4*n)
    return struct.pack('<IiiHHIIiiII',40,n,n*2,1,32,0,len(pixels),0,0,0,0)+pixels+mask

def make():
    sizes=[16,24,32,48,64,128,256]
    entries=[];frames=[];offset=6+16*len(sizes)
    for n in sizes:
        data=frame(n)
        entries.append(struct.pack('<BBBBHHII',n%256,n%256,0,0,1,32,len(data),offset))
        frames.append(data);offset+=len(data)
    OUT.write_bytes(struct.pack('<HHH',0,1,len(sizes))+b''.join(entries)+b''.join(frames))
if __name__=='__main__':
    make()
