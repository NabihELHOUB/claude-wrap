# python3 stylise.py in.png out.png DARK LIGHT [outline_px OUTLINE_COL] [crop=l,t,r,b fractions]
import sys
from PIL import Image, ImageOps, ImageFilter, ImageChops
import random
a=sys.argv; im=Image.open(a[1]).convert('RGBA')
hexc=lambda h:tuple(int(h.lstrip('#')[i:i+2],16) for i in (0,2,4))
dark,light=hexc(a[3]),hexc(a[4])
ol=int(a[5]) if len(a)>5 else 0; olc=hexc(a[6]) if len(a)>6 else (243,238,227)
if len(a)>7:
    l,t,r,b=map(float,a[7].split(',')); w,h=im.size; im=im.crop((int(l*w),int(t*h),int(r*w),int(b*h)))
alpha=im.getchannel('A').point(lambda v:255 if v>110 else 0).filter(ImageFilter.GaussianBlur(.8))
g=ImageOps.grayscale(im.convert('RGB'))
# contrast only on subject pixels
g=ImageOps.autocontrast(g,cutoff=(2,1),mask=alpha.point(lambda v:255 if v>200 else 0))
g=Image.blend(g,ImageOps.equalize(g,mask=alpha.point(lambda v:255 if v>200 else 0)),.35)
# grain
n=Image.effect_noise(g.size,22).convert('L'); g=Image.blend(g,ImageChops.add(g,n,1,-128),.18)
import os
HT=int(os.environ.get('HT','0'))
if HT:
    from PIL import ImageDraw
    g=g.point(lambda v:int(255*(v/255)**float(os.environ.get('GAM','0.65')))); W0,H0=g.size; sm=g.resize((max(1,W0//HT),max(1,H0//HT)),Image.BILINEAR)
    dots=Image.new('L',(W0*2,H0*2),255); d=ImageDraw.Draw(dots)
    for yy in range(sm.size[1]):
        for xx in range(sm.size[0]):
            v=sm.getpixel((xx,yy)); r=(1-v/255)**1.25*HT*0.74*2
            cx=(xx*HT+HT/2+(HT/2 if yy%2 else 0))*2; cy=(yy*HT+HT/2)*2
            if r>0.6: d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=0)
    g=dots.resize((W0,H0),Image.LANCZOS)
duo=ImageOps.colorize(g,dark,light,mid=hexc(a[8]) if len(a)>8 else None)
out=duo.convert('RGBA'); out.putalpha(alpha)
if ol:
    pad=ol+4; W,H=out.size; big=Image.new('RGBA',(W+2*pad,H+2*pad),(0,0,0,0))
    ring=Image.new('L',big.size,0); ring.paste(alpha,(pad,pad)); ring=ring.filter(ImageFilter.MaxFilter(2*ol+1 if 2*ol+1<=61 else 61))
    if 2*ol+1>61:
        for _ in range((2*ol+1)//60): ring=ring.filter(ImageFilter.MaxFilter(61))
    ring=ring.filter(ImageFilter.GaussianBlur(1)).point(lambda v:255 if v>100 else 0)
    big.paste(Image.new('RGBA',big.size,olc+(255,)),(0,0),ring); big.alpha_composite(out,(pad,pad)); out=big
out.save(a[2])
print(a[2],out.size)
