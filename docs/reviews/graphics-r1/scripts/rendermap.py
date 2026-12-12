import sys, os, json
# Scripts used for docs/reviews/graphics-r1.md. Paths are absolute to the review machine; adjust ROOT before reuse.
sys.path.insert(0, '/home/user/snes_game/tools')
import mapc
from PIL import Image
ROOT='/home/user/snes_game'
def load_ts(ts):
    chr_=open(f'{ROOT}/build/gfx/ts_{ts}.chr','rb').read()
    pb=open(f'{ROOT}/build/gfx/ts_{ts}.pal','rb').read()
    pal=[(0,0,0)]*16
    for i in range(0,len(pb),2):
        c=pb[i]|pb[i+1]<<8
        pal.append(((c&31)*255//31,((c>>5)&31)*255//31,((c>>10)&31)*255//31))
    return chr_,pal
def tile(chr_,pal,w,img,ox,oy,transparent):
    t=w&0x3ff;p=(w>>10)&7;hf=w&0x4000;vf=w&0x8000
    b=chr_[t*32:t*32+32]
    if len(b)<32: return
    for y in range(8):
        for x in range(8):
            bit=7-x
            c=((b[y*2]>>bit)&1)|(((b[y*2+1]>>bit)&1)<<1)|(((b[16+y*2]>>bit)&1)<<2)|(((b[17+y*2]>>bit)&1)<<3)
            if c==0 and transparent: continue
            px=7-x if hf else x; py=7-y if vf else y
            img.putpixel((ox+px,oy+py),pal[p*16+c] if c else (0,0,0))
def render(path,out):
    name=os.path.splitext(os.path.basename(path))[0]
    s=mapc.parse(path); ts=s['tileset'][0]
    ts_data=json.load(open(f'{ROOT}/build/gfx/ts_{ts}.json'))
    legend={e[0]:e[1:].strip() for e in s.get('legend',[])}
    rows=s['map']; w=max(len(r) for r in rows); h=len(rows)
    grid=[[legend.get(r[x] if x<len(r) else ' ') for x in range(w)] for r in rows]
    for y in range(h):
        for x in range(w):
            v=grid[y][x]
            if v and '|' in v:
                o=v.split('|'); grid[y][x]=o[((x*73856093)^(y*19349663))%97%len(o)]
    grid=mapc.apply_faces(grid,ts_data)
    data,mts=mapc.build_cells(name,grid,ts_data)
    chr_,pal=load_ts(ts)
    img=Image.new('RGB',(w*16,h*16))
    for i,m in enumerate(data):
        lo,up,at=mts[m]; cx=(i%w)*16; cy=(i//w)*16
        for q in range(4):
            tile(chr_,pal,lo[q],img,cx+(q&1)*8,cy+(q>>1)*8,False)
        for q in range(4):
            if up[q]: tile(chr_,pal,up[q],img,cx+(q&1)*8,cy+(q>>1)*8,True)
    img.save(out)
for p in sys.argv[1:]:
    n=os.path.splitext(os.path.basename(p))[0]
    render(p,f'/home/user/review/maps/{n}.png')
