"""Draws the back corner's posters (bands that never existed), the magazine covers, the speaker front and the street signs.
usage: <python with pillow, numpy> art/make_posters.py ; writes assets/textures/posters.jpg and art/posters.json"""
import os,math,random,json,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F='/System/Library/Fonts/Supplemental/'; rng=np.random.default_rng(6); random.seed(6)
W,H=2048,1024; sheet=Image.new('RGB',(W,H),(225,220,205)); rects={}
fnt=lambda s,n='Impact.ttf': ImageFont.truetype(F+n if os.path.exists(F+n) else '/System/Library/Fonts/'+n,s)
def nz(w,h,s): return np.asarray(Image.fromarray((rng.random((h//s+2,w//s+2))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC)).astype(float)/255
def fbm(w,h,s,o=5): return sum(nz(w,h,max(1,s>>i))*.5**(i+1) for i in range(o))
def im(a): return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
def put(n,i,x,y): sheet.paste(i.convert('RGB'),(x,y)); rects[n]=(x,y,*i.size)
def text(i,t,y,f,c,x=None,spread=0,stroke=0,sc=None):
    d=ImageDraw.Draw(i); w=sum(d.textlength(q,font=f)+spread for q in t)-spread; x=(i.width-w)/2 if x is None else x
    for q in t: d.text((x,y),q,font=f,fill=c,stroke_width=stroke,stroke_fill=sc); x+=d.textlength(q,font=f)+spread
def worn(i,k=.10):
    """print grain, folds, soft edges"""
    w,h=i.size; a=np.asarray(i.convert('RGB')).astype(float)/255; a=a*(1-k+2*k*fbm(w,h,64)[...,None])+rng.normal(0,.018,(h,w,1)); x=np.arange(w)[None]; y=np.arange(h)[:,None]
    for p,ax in((w*.5,x),(h*.34,y),(h*.67,y)): a+=(np.exp(-((ax-p)/1.3)**2)*.13-np.exp(-((ax-p-3)/2.5)**2)*.10)[...,None]
    return im(a)
PW,PH=504,704
# 1 KUTUP IŞIĞI: big space rock. Dishes listening to a green sky
y,x=np.mgrid[0:PH,0:PW]; t=y/PH; a=np.stack([.03+.10*t,.02+.05*t,.10+.16*t],2)
for k in range(5):
    c=PH*(.26+.05*k)+46*np.sin(x/(70+16*k)+k*1.7)+24*np.sin(x/31+k); g=np.exp(-np.clip(c-y,0,None)/(105-9*k))*np.exp(-np.clip(y-c,0,None)/9)*(.45+.55*nz(PW,8,14)[:1]); a+=g[...,None]*np.array([[.12,.95,.55],[.20,.75,.85],[.65,.25,.85],[.15,.9,.45],[.85,.2,.55]][k])*.62
s=(rng.random((PH,PW))>.9972)*rng.random((PH,PW)); s=np.asarray(im(s).filter(ImageFilter.GaussianBlur(.8))).astype(float)/255*3; a+=s[...,None]*(t<.72)[...,None]
i=im(a); d=ImageDraw.Draw(i,'RGBA'); mx,my,mr=365,196,62; d.ellipse((mx-mr,my-mr,mx+mr,my+mr),fill=(250,214,190,255)); [d.ellipse((mx+p-r,my+q-r,mx+p+r,my+q+r),fill=(222,176,156,255)) for p,q,r in((-20,-14,14),(16,10,19),(-8,30,9),(28,-24,8))]
gr=[(0,560)]+[(q,556+14*math.sin(q/60)+8*math.sin(q/23)) for q in range(0,PW+8,8)]+[(PW,PH),(0,PH)]; d.polygon(gr,fill=(12,6,20,255))
for cx,sz in((70,.55),(150,.75),(262,1.1),(388,.85),(462,.6)):
    b=560; r=54*sz; d.line((cx,b+10,cx,b-44*sz),fill=(12,6,20,255),width=int(9*sz)); q=Image.new('RGBA',(PW,PH)); e=ImageDraw.Draw(q); e.pieslice((cx-r,b-44*sz-r,cx+r,b-44*sz+r),0,180,fill=(12,6,20,255)); e.line((cx,b-44*sz,cx,b-44*sz-r*.8),fill=(12,6,20,255),width=3); e.ellipse((cx-4,b-44*sz-r*.8-4,cx+4,b-44*sz-r*.8+4),fill=(255,90,70,255)); q=q.rotate(32,center=(cx,b-44*sz),resample=Image.BICUBIC); i.paste(q,(0,0),q); d=ImageDraw.Draw(i,'RGBA')
text(i,'KUTUP IŞIĞI',28,fnt(66,'Futura.ttc'),(245,255,250),spread=3); text(i,'KARANLIK MADDE TURNESİ',606,fnt(27,'DIN Condensed Bold.ttf'),(190,255,220),spread=5); text(i,'2006',636,fnt(48,'DIN Condensed Bold.ttf'),(255,120,95),spread=10); put('poster0',worn(i),0,0)
# 2 UYKUSUZ ŞEHİR: cold, blurred, sleepless
base=np.stack([.74-.22*t,.80-.16*t,.82-.08*t],2)+(fbm(PW,PH,128)[...,None]-.5)*.25; i=im(base); d=ImageDraw.Draw(i)
for n in range(3):
    q=0
    while q<PW:
        bw=random.randint(38,86); bh=random.randint(120,330)-n*45; c=[(150,172,184),(98,122,140),(38,50,66)][n]; d.rectangle((q,PH-150-bh,q+bw-4,PH),fill=c)
        for yy in range(int(PH-138-bh),PH-10,17):
            for xx in range(q+6,q+bw-12,13):
                if random.random()<[.18,.26,.34][n]: d.rectangle((xx,yy,xx+6,yy+9),fill=random.choice([(250,238,190),(255,214,120),(235,245,250)]))
        q+=bw
    i=i.filter(ImageFilter.GaussianBlur([3.2,1.5,0][n])); d=ImageDraw.Draw(i)
b=np.asarray(i).copy()
for _ in range(38): yy=random.randint(150,PH-20); hh=random.randint(2,15); b[yy:yy+hh]=np.roll(b[yy:yy+hh],random.randint(-46,46),1); b[yy:yy+hh,:,0]=np.roll(b[yy:yy+hh,:,0],7,1)
i=Image.fromarray(b); d=ImageDraw.Draw(i); cx,cy=252,268
for rr in range(26): p=[(cx+(92+rng.normal(0,4))*math.cos(q/24*2*math.pi+rr),cy+(112+rng.normal(0,5))*math.sin(q/24*2*math.pi+rr)) for q in range(25)]; d.line(p,fill=(22,28,38),width=2)
for ex in(-36,36):
    for _ in range(9): r=random.randint(7,22); d.arc((cx+ex-r,cy-18-r,cx+ex+r,cy-18+r),random.randint(0,360),random.randint(360,720),fill=(200,52,44),width=3)
for _ in range(4): d.line([(cx-34+q*11,cy+50+random.randint(-7,7)) for q in range(7)],fill=(22,28,38),width=3)
text(i,'uykusuz şehir',38,fnt(68,'AmericanTypewriter.ttc'),(24,30,42)); text(i,'herkes uyudu mu?',110,fnt(25,'AmericanTypewriter.ttc'),(190,50,44)); text(i,'yeni albüm · kasım 2006',660,fnt(24,'AmericanTypewriter.ttc'),(245,245,238)); put('poster1',worn(i,.14),512,0)
# 3 PASLI MAKAS: grunge, torn halftone
g=fbm(PW,PH,90); r=np.hypot(x-252,y-330); v=np.clip(1.15-r/330+.5*(g-.5),0,1); dot=(np.sin(x*.42+y*.42)*np.sin(x*.42-y*.42)*.5+.5); hot=np.array([.93,.40,.10]); ink=np.array([.07,.05,.05]); a=np.where((dot<v)[...,None],hot,ink); a*=(.75+.5*fbm(PW,PH,40))[...,None]; i=im(a); d=ImageDraw.Draw(i,'RGBA')
def sc(cx,cy,s,ang,c,w=0):
    def P(px,py,m=1,o=0): a=math.radians(ang+m*24+0); px*=m; return (cx+s*(px*math.cos(a)-py*math.sin(a)),cy+s*(px*math.sin(a)+py*math.cos(a)))
    for m in(1,-1):
        d.polygon([P(-7,-150,m),P(9,-20,m),P(14,20,m),P(-4,60,m),P(-12,20,m),P(-10,-60,m)],fill=c); o=P(2,104,m); d.ellipse((o[0]-40*s,o[1]-46*s,o[0]+40*s,o[1]+46*s),outline=c,width=int(15*s))
    d.ellipse((cx-9*s,cy-2*s,cx+9*s,cy+16*s),fill=(235,102,26,255))
sc(262,300,1.32,8,(10,8,8,255)); sc(254,290,1.32,8,(238,228,208,255))
for _ in range(260): px,py=random.randint(0,PW),random.randint(0,PH); r_=random.random()**4*9+.6; d.ellipse((px-r_,py-r_,px+r_,py+r_),fill=random.choice([(10,8,8,255),(238,228,208,220)]))
for k,(tt,yy,sz) in enumerate((('PASLI',22,132),('MAKAS',510,150))):
    m=Image.new('L',(PW,PH),0); text(m,tt,yy,fnt(sz),255,spread=6); e=np.asarray(m.rotate([-3,2][k],resample=Image.BICUBIC)).astype(float)/255; e=np.clip(e*(fbm(PW,PH,24,4)*3.4-.38),0,1); i=Image.composite(Image.new('RGB',i.size,(244,236,216)),i,im(e).convert('L')); d=ImageDraw.Draw(i,'RGBA')
text(i,'CANLI · GARAJ SAHNESİ · 25 YTL DEĞİL, 25 KURUŞ',672,fnt(20,'DIN Condensed Bold.ttf'),(255,170,90),spread=1); put('poster2',worn(i,.15),1024,0)
# 4 MART KEDİLERİ: indie, hand made
a=np.ones((PH,PW,3))*np.array([.98,.80,.22]); a*=(.93+.14*fbm(PW,PH,50))[...,None]; ang=np.arctan2(y-430,x-252); a=np.where(((np.floor(ang/(math.pi/13))%2==0)&(y<560))[...,None],a*np.array([1,.90,.72]),a); i=im(a); d=ImageDraw.Draw(i); K=(28,26,40)
d.line([(0,556),(504,536)],fill=K,width=7)
for n,(cx,s,m) in enumerate(((84,.86,1),(204,1.05,1),(330,.94,1),(430,.76,1))):
    b=552-cx*.04; d.ellipse((cx-38*s,b-104*s,cx+38*s,b+2),fill=K); hx,hy=cx,b-124*s; d.ellipse((hx-34*s,hy-29*s,hx+34*s,hy+27*s),fill=K); [d.polygon([(hx+q*32*s,hy-8*s),(hx+q*29*s,hy-52*s),(hx+q*6*s,hy-24*s)],fill=K) for q in(-1,1)]; ec=[(120,220,140),(240,90,80),(110,190,240),(250,245,230)][n]
    for q in(-1,1): d.ellipse((hx+q*14*s-8*s,hy-7*s,hx+q*14*s+8*s,hy+9*s),fill=ec); d.rectangle((hx+q*14*s-1.6*s,hy-6*s,hx+q*14*s+1.6*s,hy+8*s),fill=K)
    d.line([(cx+m*30*s,b-12),(cx+m*62*s,b+22),(cx+m*58*s,b+62),(cx+m*36*s,b+70)],fill=K,width=int(12*s),joint='curve')
    if n in(1,2): d.line((cx-40*s,b-34*s,cx+58*s,b-70*s),fill=(214,60,52),width=int(9*s)); d.ellipse((cx-52*s,b-56*s,cx-6*s,b-14*s),fill=(214,60,52))
text(i,'MART',36,fnt(112,'MarkerFelt.ttc'),(214,60,52),stroke=5,sc=K); text(i,'KEDİLERİ',154,fnt(100,'MarkerFelt.ttc'),(250,246,232),stroke=5,sc=K); text(i,'ilk plak: "Çatıda Prova"',640,fnt(32,'MarkerFelt.ttc'),K); put('poster3',worn(i),1536,0)
# ---- lower strip: covers, sign, speaker, street signs
def cover(n,xx,bg,t,sub):
    i=Image.new('RGB',(224,304),bg); d=ImageDraw.Draw(i); text(i,t,6,fnt(46,'MarkerFelt.ttc'),(255,240,60),stroke=3,sc=(20,20,30)); cx,cy=112,186; d.ellipse((cx-70,cy-74,cx+70,cy+78),fill=(238,190,150),outline=(20,20,30),width=5); d.ellipse((cx-22,cy-22,cx+34,cy+30),fill=(228,140,110),outline=(20,20,30),width=4)
    for q in(-34,30): d.ellipse((cx+q-24,cy-50,cx+q+24,cy-4),fill='white',outline=(20,20,30),width=4); d.ellipse((cx+q-2,cy-34,cx+q+12,cy-18),fill=(20,20,30))
    if n=='mag0': d.polygon([(cx-54,cy+34),(cx,cy+22),(cx+58,cy+34),(cx+40,cy+48),(cx,cy+38),(cx-40,cy+48)],fill=(40,34,32))
    else: d.chord((cx-44,cy+4,cx+48,cy+66),0,180,fill=(130,30,36),outline=(20,20,30),width=4); d.pieslice((cx-74,cy-98,cx+74,cy+30),180,360,fill=(60,34,24))
    text(i,sub,276,fnt(20,'MarkerFelt.ttc'),(255,255,255)); put(n,i,xx,712)
cover('mag0',0,(196,44,52),'SİVRİ DİL','75 kuruş · haftalık'); cover('mag1',232,(40,120,170),'SİVRİ DİL','bu sayı çok komik')
i=Image.new('RGB',(320,200),(214,196,150)); d=ImageDraw.Draw(i); [text(i,t,yy,fnt(sz,'MarkerFelt.ttc'),c) for t,yy,sz,c in(('ARKA KÖŞE',14,56,(190,40,40)),('Emre · Ömer · Onur',84,31,(40,44,70)),('hoca giremez',132,36,(40,44,70)))]; d.line((66,176,254,172),fill=(190,40,40),width=5); put('corner',worn(i),464,712)
i=Image.new('RGB',(180,304),(30,31,36)); d=ImageDraw.Draw(i)
for cy,r in((206,76),(74,42)): 
    for q,c in((r,(70,72,80)),(r-6,(18,18,21)),(r*.82,(40,41,46)),(r*.6,(26,26,30)),(r*.30,(84,86,94)),(r*.22,(48,49,55))): d.ellipse((90-q,cy-q,90+q,cy+q),fill=c)
[d.ellipse((px-5,py-5,px+5,py+5),fill=(110,112,120)) for px in(12,168) for py in(12,292)]; d.rectangle((66,286,114,296),fill=(200,170,70)); put('speaker',i,792,712)
S=[('KARAKÖY',(28,60,130),'Avenir Next.ttc'),('TAKSİM',(200,30,36),'Avenir Next.ttc'),('MÜZİK EVİ',(40,34,60),'Phosphate.ttc'),('PLAKÇI',(150,40,60),'Futura.ttc'),('KİTAPÇI',(30,80,64),'AmericanTypewriter.ttc'),('PASTANE',(230,196,190),'Bradley Hand Bold.ttf'),('SİNEMA',(170,26,30),'Impact.ttf'),('BÖREKÇİ',(236,170,40),'Rockwell.ttc'),('OTEL',(26,40,70),'Copperplate.ttc'),('EMİNÖNÜ',(28,60,130),'Avenir Next.ttc'),('TÜNEL',(120,30,40),'Futura.ttc'),('BALIK EKMEK',(20,110,150),'MarkerFelt.ttc')]
for n,(t_,c,f) in enumerate(S): i=Image.new('RGB',(256,72),c); lightbg=sum(c)>480; ff=fnt(46,f); d=ImageDraw.Draw(i); k=min(1,226/d.textlength(t_,font=ff)); ff=fnt(int(46*k),f); b=d.textbbox((0,0),t_,font=ff); text(i,t_,(72-(b[3]-b[1]))/2-b[1],ff,(60,30,40) if lightbg else (255,246,224)); d.rectangle((3,3,252,68),outline=(60,30,40) if lightbg else (255,246,224),width=2); put('sign%d'%n,i,984+(n%4)*264,712+(n//4)*80)
for n,c in enumerate(((255,205,120),(255,176,92),(250,226,170),(120,150,190))): put('lit%d'%n,Image.new('RGB',(56,56),c),984+n*64,960)
sheet.save(R+'/assets/textures/posters.jpg',quality=93); json.dump({k:[a/W,1-(b+h)/H,w/W,h/H] for k,(a,b,w,h) in rects.items()},open(R+'/art/posters.json','w'))
