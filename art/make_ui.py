"""Chalk symbols for the formula game and the title logo. usage: <python with pillow, numpy> art/make_ui.py"""
import os,math,random,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); rng=np.random.default_rng(4); F='/System/Library/Fonts/Supplemental/'
def grain(w,h,s): return np.asarray(Image.fromarray((rng.random((h//s+1,w//s+1))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC)).astype(float)/255
def chalkify(m,k=.75):
    a=np.asarray(m.filter(ImageFilter.GaussianBlur(1.2))).astype(float)/255; h,w=a.shape; g=.6*grain(w,h,3)+.4*grain(w,h,7); a=a*np.clip((g-.28)*3.2+k-.4,0,1); d=np.asarray(m.filter(ImageFilter.GaussianBlur(14))).astype(float)/255*.13; return np.clip(a+d,0,1)
def stroke(d,p,w=20,closed=False):
    q=[]; p=p+[p[0]] if closed else p
    for a,b in zip(p,p[1:]): n=max(2,int(math.dist(a,b)/8)); q+=[(a[0]+(b[0]-a[0])*i/n+random.uniform(-1.4,1.4),a[1]+(b[1]-a[1])*i/n+random.uniform(-1.4,1.4)) for i in range(n+1)]
    for x,y in q: r=w/2*random.uniform(.88,1.08); d.ellipse((x-r,y-r,x+r,y+r),fill=255)
def arc(cx,cy,rx,ry,a0,a1,n=30): return [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)),cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
random.seed(5); sheet=np.zeros((256,1536)); C=lambda:Image.new('L',(256,256),0)
def ex(d,x,y,s): stroke(d,[(x-s,y-s),(x+s,y+s)]); stroke(d,[(x+s,y-s),(x-s,y+s)])
im=[C() for _ in range(6)]; D=[ImageDraw.Draw(i) for i in im]
f=[(52,92),(152,92),(152,204),(52,204)]; stroke(D[0],f,17,True); stroke(D[0],[(52,92),(98,50),(204,50),(152,92)],17); stroke(D[0],[(204,50),(204,158),(152,204)],17)
stroke(D[1],[(128,56),(128,200)]); stroke(D[1],[(56,128),(200,128)])
ex(D[2],106,152,46); stroke(D[2],arc(186,72,26,24,200,380)+[(158,122),(216,122)],15)
stroke(D[3],[(46,132),(118,132)],17); [stroke(D[3],[(82,y),(83,y+1)],24) for y in(94,170)]; stroke(D[3],[(196,196),(196,64),(140,152),(222,152)],17)
stroke(D[4],[(60,104),(196,104)]); stroke(D[4],[(60,156),(196,156)]); stroke(D[5],arc(128,108,48,48,150,395)+[(138,162),(128,178)]); stroke(D[5],[(128,212),(129,213)],24)
for i in range(6): sheet[:,i*256:(i+1)*256]=chalkify(im[i])
def save(a,n,rgb=(255,255,250)): o=np.zeros((*a.shape,4),np.uint8); o[...,:3]=rgb; o[...,3]=(a*255).astype(np.uint8); Image.fromarray(o).save(R+'/assets/ui/'+n)
save(sheet,'symbols.png')
m=Image.new('L',(1024,256),0); d=ImageDraw.Draw(m); fo=ImageFont.truetype(F+'Bradley Hand Bold.ttf',150); t='görünmezlik!'; w=d.textlength(t,font=fo); d.text(((1024-w)/2,30),t,font=fo,fill=255); save(chalkify(m.filter(ImageFilter.MaxFilter(3))),'answer.png')
# logo: fat bubbly letters filled with the potion
W,H=1400,560; S=2; m=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(m); fo=ImageFont.truetype(F+'Arial Black.ttf',330*S); x=90*S
for i,c in enumerate('İKSİR'):
    g=Image.new('L',(420*S,620*S),0); ImageDraw.Draw(g).text((60*S,60*S),c,font=fo,fill=255); b=g.getbbox(); a=[-5,3,-3,4,-4][i]; g=g.crop(b).rotate(a,expand=True,resample=Image.BICUBIC); y=[20,46,40,14,44][i]*S; top=H*S-70*S-g.height+[0,8,-6,4,2][i]*S; m.paste(255,(x,top),g); x+=g.width+20*S
m=m.crop((0,0,x+90*S,H*S)); m=m.filter(ImageFilter.GaussianBlur(9*S)).point(lambda v:255 if v>118 else 0).filter(ImageFilter.GaussianBlur(1.2*S)); W2,H2=m.size; a=np.asarray(m).astype(float)/255; ys=np.linspace(0,1,H2)[:,None]; xs=np.linspace(0,1,W2)[None]
big=np.asarray(m.filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(5))).astype(float)/255; big=np.clip(big*2.2-.6,0,1); wave=.50+.030*np.sin(xs*21)+.018*np.sin(xs*47+1); liq=np.clip((ys-wave)*150,0,1)
glass=np.stack([.88-.0*ys,.97-.06*ys,1-.05*ys],2)*np.ones((1,W2,1)); pot=np.stack([.22+.34*(1-ys),.86-.42*(ys-.5),.42+.30*ys],2)*np.ones((1,W2,1)); col=glass*(1-liq[...,None])+pot*liq[...,None]; col=col+np.exp(-((ys-wave)*150)**2/40)[...,None]*.35
rnd=random.Random(3); bub=Image.new('L',m.size,0); bd=ImageDraw.Draw(bub)
for _ in range(150): r=rnd.uniform(4,17)*S; cx,cy=rnd.uniform(0,W2),rnd.uniform(.54,.95)*H2; bd.ellipse((cx-r,cy-r,cx+r,cy+r),outline=150,width=3*S); bd.ellipse((cx-r*.5,cy-r*.55,cx-r*.1,cy-r*.15),fill=230)
col+=(np.asarray(bub).astype(float)/255*.45*liq)[...,None]
di=np.asarray(m.filter(ImageFilter.GaussianBlur(10*S))).astype(float)/255; gy,gx=np.gradient(di); lt=np.clip((-gy-gx*.6)*0+(gy*.8+gx*.55)*26,-1,1); col=col+np.clip(lt,0,1)[...,None]*.55-np.clip(-lt,0,1)[...,None]*.28
ink=np.array([.07,.10,.20]); rgb=ink*(1-a[...,None])+np.clip(col,0,1)*a[...,None]; o=np.dstack([np.clip(rgb,0,1),np.maximum(big,a)]); Image.fromarray((o*255).astype(np.uint8)).resize((W2//S,H2//S),Image.LANCZOS).save(R+'/assets/ui/logo.png'); print(W2//S,H2//S)
# app icon: the first letter, a test tube full of potion
L=Image.open(R+'/assets/ui/logo.png').convert('RGBA').crop((74,0,199,560)); L=L.crop(L.getbbox()); k=430/L.height; L=L.resize((int(L.width*k),430),Image.LANCZOS); y,x=np.mgrid[0:512,0:512]/511.; g=np.clip(1-np.hypot(x-.5,y-.45)*1.2,0,1)[...,None]
b=Image.fromarray(((np.array([.05,.10,.17])*(1-g)+np.array([.16,.42,.44])*g)*255).astype(np.uint8)).convert('RGBA'); b.alpha_composite(L,((512-L.width)//2,41)); b.convert('RGB').save(R+'/assets/ui/icon.png')
