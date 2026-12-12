import sys; sys.path.insert(0,'/home/user/review')
from PIL import Image, ImageDraw
from mock_font import draw_text, window
E=Image.open('enemies.png').convert('RGB'); bgE=E.getpixel((1850,5))
def sprite(img,box,bg,scale):
    c=img.crop(box); c=c.resize((c.width//scale,c.height//scale),Image.NEAREST)
    m=Image.new('L',c.size,0)
    for y in range(c.height):
        for x in range(c.width):
            p=c.getpixel((x,y))
            if sum(abs(p[i]-bg[i]) for i in range(3))>24: m.putpixel((x,y),255)
    bb=m.getbbox(); return c.crop(bb),m.crop(bb)
bat=sprite(E,(696,0,928,100),bgE,2); slime=sprite(E,(464,0,696,100),bgE,2); eel=sprite(E,(1160,0,1392,120),bgE,2)
P=Image.open('/home/user/snes_game/build/battle_party_preview.png').convert('RGB'); bgP=P.getpixel((2,2))
mira=sprite(P,(96,0,192,96),bgP,3)
osk=sprite(P,(96,96,192,192),bgP,3); 
B=Image.open('/home/user/snes_game/build/backdrops_preview.png').convert('RGB').crop((256,0,512,160))
before=Image.open('shots/B0_w05.png').convert('RGB')
im=Image.new('RGB',(256,224),(0,0,0)); im.paste(B,(0,0))
# extend floor downward
fl=B.crop((0,120,256,160)); im.paste(fl,(0,160)); im.paste(fl,(0,200))
d=ImageDraw.Draw(im,'RGBA')
def place(sp,x,y,sy=None):
    c,m=sp
    sy=y+c.height if sy is None else sy
    d.ellipse([x+4,sy-3,x+c.width-4,sy+3],fill=(0,0,0,110))
    im.paste(c,(x,y),m)
place(eel,26,88); place(bat,64,58,112); place(slime,86,118)
place(mira,186,104); place(osk,204,128)
d.polygon([(193,96),(201,96),(197,101)],fill=(248,200,96))
# windows
window(im,4,166,82,219); window(im,84,166,251,219)
for i,t in enumerate(['Fight','Arts','Item','Guard','Run']):
    pass
y=171
for i,t in enumerate(['Fight','Arts','Item','Guard','Run']):
    draw_text(im,18,170+i*9.6 if False else 170+int(i*9.5),t)
d.polygon([(10,173),(10,179),(14,176)],fill=(248,248,240))
draw_text(im,92,171,'Mira',col=(248,200,96)); draw_text(im,92,190,'Osk')
for row,(hp,mx,lp) in enumerate([(88,92,22),(130,130,9)]):
    yy=171+row*19
    draw_text(im,140,yy,f'{hp}/{mx}'); draw_text(im,205,yy,f'{lp}',col=(160,208,248))
    d.rectangle([140,yy+11,196,yy+13],fill=(16,16,40)); d.rectangle([141,yy+12,141+int(54*hp/mx),yy+12],fill=(96,224,120))
draw_text(im,180,160-150+0,'',)
s=Image.new('RGB',(520,224),(255,0,255)); s.paste(before,(0,0)); s.paste(im,(264,0))
s.resize((1560,672),Image.NEAREST).save('mock/m4_battle_layout_before_after.png')
