"""Draw a deterministic multiresolution Windows ICO without third-party packages."""
from pathlib import Path
import struct
import math

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'launcher/windows/app.ico'

# Each glyph is drawn with rounded vector strokes, independent of system fonts.
# Reading order: small 小, oversized 文, small 的, and WPS underneath.
WHITE = (255,255,255,255)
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
    strokes=SMALL if n<=16 else FULL
    for iy in reversed(range(n)):
        for ix in range(n):
            vals=[color((ix+(sx+.5)/4)*64/n,(iy+(sy+.5)/4)*64/n,strokes) for sy in range(4) for sx in range(4)]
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
