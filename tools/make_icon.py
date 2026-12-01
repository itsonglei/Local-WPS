"""Draw a deterministic multiresolution Windows ICO without third-party packages."""
from pathlib import Path
import struct
import math

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'launcher/windows/app.ico'

def color(x,y):
    # rounded cobalt tile, teal lower-right accent, bold white W
    r=12
    dx=max(0,r-x,x-(64-r))
    dy=max(0,r-y,y-(64-r))
    if dx*dx+dy*dy>r*r:
        return (0,0,0,0)
    # W as four connected strokes, antialias by supersampling
    points=[(12,18),(21,46),(32,26),(43,46),(52,18)]
    for (ax,ay),(bx,by) in zip(points,points[1:]):
        t=max(0,min(1,((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2)))
        if (x-ax-t*(bx-ax))**2+(y-ay-t*(by-ay))**2<=4.3**2:
            return (255,255,255,255)
    if x+y>85:
        return (12,146,111,255)
    return (25,83,220,255)

def frame(n):
    pixels=bytearray()
    for iy in reversed(range(n)):
        for ix in range(n):
            vals=[color((ix+(sx+.5)/4)*64/n,(iy+(sy+.5)/4)*64/n) for sy in range(4) for sx in range(4)]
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
