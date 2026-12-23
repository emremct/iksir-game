"""Turns the posed pictures from tools/comic.tscn into ink drawings on tinted paper. usage: <python with numpy, pillow> art/make_comics.py <picture dir>"""
import sys,os,numpy as np
from PIL import Image,ImageFilter,ImageDraw
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=sys.argv[1]; W,H=640,480; out=Image.new('RGB',(W*2,H*3)); BG=[(247,214,120),(240,150,110),(160,208,190),(120,176,214),(246,196,170),(226,150,150)]
def box(a,s): return np.asarray(Image.fromarray(np.clip(a,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s))).astype(float)
for i in range(6):
    im=Image.open(f'{D}/c{i}.png').convert('RGB').resize((W*2,H*2),Image.LANCZOS); a=np.asarray(im).astype(float); h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w]
    m=((a[...,1]>170)&(a[...,0]<110)&(a[...,2]<110)); a[m]=(150,150,150); L=a@np.array([.3,.59,.11]); L=box(L,1.6)
    hue=a/np.maximum(a.max(2,keepdims=True),1); lv=np.digitize(L,[34,92,170]); val=np.array([.30,.66,.92,1.06])[lv]; sat=np.array([box(hue[...,c]*255,2.2)/255 for c in range(3)]).transpose(1,2,0); col=np.clip((sat*.72+.28)*val[...,None]*255,0,255)
    dots=(np.sin((x+y)*.42)*np.sin((x-y)*.42))>.18; col[(lv==1)&dots]*=.62                     # halftone in the shade
    edge=np.zeros((h,w))
    for ch in(L,m*255.,a[...,0],a[...,2]): g=box(ch,1.2); gy,gx=np.gradient(g); edge=np.maximum(edge,np.hypot(gx,gy)*(1.0 if ch is not L else 1.3))
    d=np.asarray(Image.fromarray((np.clip((edge-7)/9,0,1)*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))).astype(float)/255; ink=np.maximum(d,(lv==0)&~m)
    bg=np.array(BG[i],float)*np.ones((h,w,3)); an=np.arctan2(y-h*.9,x-w*.5); r=np.sin(an*26)>.3; bg[r]*=.93; fl=y>h*.90; bg[fl]*=.80
    col=np.where(m[...,None],bg,col); o=col*(1-ink[...,None])+np.array([24,28,44.])*ink[...,None]; o*=.965+.035*np.random.default_rng(i).random((h,w,1)); out.paste(Image.fromarray(np.clip(o,0,255).astype(np.uint8)).resize((W,H),Image.LANCZOS),((i%2)*W,(i//2)*H))
out.save(R+'/assets/textures/comic.jpg',quality=88)
