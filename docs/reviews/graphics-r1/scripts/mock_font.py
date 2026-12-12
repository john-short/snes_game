import sys; sys.path.insert(0,'/home/user/snes_game/tools/art'); sys.path.insert(0,'/home/user/snes_game/tools')
import font
from PIL import Image, ImageDraw
G=font.G
def gw(ch):
    rows=G.get(ch,('',)); w=max([len(r.rstrip('.')) for r in rows]+[0])
    lo=min([len(r)-len(r.lstrip('.')) for r in rows if '#' in r]+[0]) if any('#' in r for r in rows) else 0
    return lo,w
def draw_text(im,x,y,s,col=(248,248,240),sh=(16,16,48)):
    for ch in s:
        rows=G.get(ch,('',))
        if ch==' ': x+=3; continue
        lo,w=gw(ch)
        top=1 if ch not in 'gjpqy,' else 1
        for ry,r in enumerate(rows):
            for rx,c in enumerate(r):
                if c=='#':
                    im.putpixel((x+rx-lo+1,y+ry+1+top),sh)
        for ry,r in enumerate(rows):
            for rx,c in enumerate(r):
                if c=='#': im.putpixel((x+rx-lo,y+ry+top),col)
        x+=w-lo+1
    return x
def window(im,x0,y0,x1,y1):
    d=ImageDraw.Draw(im)
    # vertical gradient fill
    for y in range(y0,y1):
        t=(y-y0)/(y1-y0)
        c=(int(40+ -20*t),int(56-24*t),int(128-40*t))
        d.line([(x0,y),(x1,y)],fill=c)
    # bevel frame: dark outer, light, mid, dark inner
    d.rectangle([x0,y0,x1,y1],outline=(8,8,24))
    d.rectangle([x0+1,y0+1,x1-1,y1-1],outline=(232,224,200))
    d.rectangle([x0+2,y0+2,x1-2,y1-2],outline=(152,140,120))
    d.rectangle([x0+3,y0+3,x1-3,y1-3],outline=(24,24,56))
    # brass corner studs
    for cx,cy in [(x0+1,y0+1),(x1-4,y0+1),(x0+1,y1-4),(x1-4,y1-4)]:
        d.rectangle([cx,cy,cx+3,cy+3],fill=(216,168,64)); d.point((cx+1,cy+1),fill=(255,240,180))
base=Image.open('shots/pro_11.png').convert('RGB')
im=base.copy()
window(im,8,152,247,215)
draw_text(im,18,160,'Mira',col=(248,200,96))
draw_text(im,18,173,"Mm... the storm's over? It's so quiet.")
draw_text(im,18,186,"Where is everyone? Father?")
d=ImageDraw.Draw(im); d.polygon([(232,203),(240,203),(236,207)],fill=(248,200,96))
s=Image.new('RGB',(520,224),(255,0,255)); s.paste(base,(0,0)); s.paste(im,(264,0))
s.resize((1560,672),Image.NEAREST).save('mock/m3_dialogue_before_after.png')
