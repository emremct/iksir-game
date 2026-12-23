"""Draws the one texture atlas of the 2006 props (assets/textures/atlas2006.jpg). Every brand, title and firm on it is invented.
The table of cells at the top is also read by props2006.py, so that both always agree about where things are.
usage: <python with Pillow and numpy> art/tex2006.py [preview.png]"""
import math,random
S=2048; PAD=3
CELLS=dict(
 desk=(1140,476), bench=(860,150), wood=(420,150), notebook=(470,330), board=(700,526),
 bag_a=(400,300), bag_b=(400,300), bag_c=(400,300), coat_a=(256,330), coat_b=(256,330), slv_a=(76,260), slv_b=(76,260),
 tvscreen=(200,156), tvpanel=(200,40), vcr=(300,70), vhs=(150,30), remote=(52,170), slide=(150,150),
 tb_cover=(210,290), tb0=(270,48), tb1=(270,40), tb2=(270,36), pages=(120,40), mag0=(170,226), mag1=(170,226), mag2=(170,226),
 phone=(124,270), flip=(116,216), mp3=(170,64), discman=(208,208), cd0=(180,180), cd1=(180,180), cd2=(150,150), cam_f=(216,130), cam_b=(216,130), watch=(100,100),
 taso0=(88,88), taso1=(88,88), taso2=(88,88), taso3=(88,88), kontor=(180,114), kontor2=(180,114), globe=(420,210), marble=(300,220),
 fridge=(300,76), lab0=(96,64), lab1=(96,64), lab2=(96,64), lab3=(96,64), lab4=(96,64), lab5=(96,64), toaster=(150,44),
 pk0=(96,130), pk1=(96,130), pk2=(96,130), pk3=(96,130), pk4=(96,130), pk5=(96,130), pk6=(96,130), pk7=(96,130), gum=(150,60), rack=(220,56),
 pay=(190,250), paysign=(280,64), photo=(220,150), penn0=(84,120), penn1=(84,120), plaque=(150,44),
 plate=(180,44), taksi=(180,54), check=(160,20), grille=(250,64), route=(300,62), ogr=(110,76), masal=(200,46),
 netcafe=(660,206), kaset=(420,152), atari=(420,152), aircon=(280,190), kestane=(300,76), fur=(300,110), musluk=(150,44))
def pack():
    """skyline packing, tallest first; always gives the same answer"""
    sky=[(0,0,S)]; out={}
    for n,(w,h) in sorted(CELLS.items(),key=lambda q:(-q[1][1],-q[1][0],q[0])):
        W,H=w+2*PAD,h+2*PAD; best=None
        for i,(x,_,_) in enumerate(sky):
            if x+W>S: continue
            y=max(b for a,b,c in sky if a<x+W and a+c>x)
            if y+H<=S and (best is None or (y+H,x)<best): best=(y+H,x)
        if best is None: raise SystemExit('atlas is full at '+n)
        y1,x=best; out[n]=(x+PAD,y1-H+PAD,w,h); ns=[]
        for a,b,c in sky:
            if a<x: ns.append((a,b,min(c,x-a)))
            if a+c>x+W: q=max(a,x+W); ns.append((q,b,a+c-q))
        sky=sorted(ns+[(x,y1,W)])
    return out
POS=pack()
def uv(n):
    """(x, y, w, h) in texture space, y upwards"""
    x,y,w,h=POS[n]; return ((x+.7)/S,1-(y+h-.7)/S,(w-1.4)/S,(h-1.4)/S)
def ss(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
# --- shapes shared by the model and its painted shading; u goes round the thing (front in the middle), v goes up
BAGPOCKET=(.371,.629,.07,.50)
def fold(k,u,v):
    """hanging cloth: long soft folds, deeper towards the hem"""
    a=2*math.pi*u; s=.25+.75*(1-v)
    if k=='a': return s*(.50*math.sin(a*5+1.1+1.3*v)+.32*math.sin(a*8+4-2.1*v)+.22*math.sin(a*3+v*7))
    return s*(.55*math.sin(a*4+.4-1.6*v)+.30*math.sin(a*7+2+1.7*v)+.28*math.sin(a*2+v*6+1))

if __name__=='__main__':
    import os,sys,numpy as np
    from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
    R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K=3; FD='/System/Library/Fonts/Supplemental/'
    FN=dict(hand='Bradley Hand Bold.ttf',note='../Noteworthy.ttc',marker='../MarkerFelt.ttc',comic='Comic Sans MS.ttf',sign='SignPainter.ttc',brush='Brush Script.ttf',snell='SnellRoundhand.ttc',cour='Courier New.ttf',courb='Courier New Bold.ttf',type='AmericanTypewriter.ttc',imp='Impact.ttf',fut='Futura.ttc',rock='Rockwell.ttc',din='DIN Condensed Bold.ttf',ar='Arial.ttf',ab='Arial Bold.ttf',an='Arial Narrow Bold.ttf',blk='Arial Black.ttf',tb='Times New Roman Bold.ttf',tr='Times New Roman.ttf',pho='Phosphate.ttc',tra='Trattatello.ttf',lum='Luminari.ttf',tre='Trebuchet MS Bold Italic.ttf',mono='../Menlo.ttc',ver='Verdana Bold.ttf',goth='Copperplate.ttc')
    fc={}
    def F(n,s):
        k=(n,round(s*K)); fc.setdefault(k,None)
        if fc[k] is None: fc[k]=ImageFont.truetype(FD+FN[n],k[1])
        return fc[k]
    def rgb(c): return tuple(bytes.fromhex(c)) if isinstance(c,str) else tuple(int(max(0,min(255,q))) for q in c)
    def nz(w,h,cell,seed=0,o=3,sx=1,sy=1):
        """smooth noise 0..1; sx, sy stretch it"""
        g=np.random.default_rng(seed); t=np.zeros((h,w),np.float32); a=.5; n=0
        for _ in range(o):
            m=g.random((max(2,int(h/cell/sy)+2),max(2,int(w/cell/sx)+2))).astype(np.float32); t+=a*np.asarray(Image.fromarray(m).resize((w,h),Image.BICUBIC)); n+=a; a*=.5; cell=max(1,cell/2)
        t/=n; return np.clip(.5+.5*np.tanh((t-.5)*3.0),0,1)
    class C:
        """a cell to paint on; all numbers are atlas pixels, the picture is K times larger"""
        def __init__(s,n,bg,seed=1,w=0):                                     # w: paint wider than the cell, for things whose cell is squeezed
            s.n=n; s.w,s.h=CELLS[n]; s.w=w or s.w; s.W,s.H=s.w*K,s.h*K; s.i=Image.new('RGB',(s.W,s.H),rgb(bg)); s.r=random.Random(seed); s.seed=seed
        def a(s): return np.asarray(s.i).astype(np.float32)/255
        def put(s,a): s.i=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); return s
        def mul(s,m): a=s.a(); return s.put(a*(m[...,None] if m.ndim==2 else m))
        def mix(s,col,m): a=s.a(); m=np.clip(m,0,1)[...,None]; return s.put(a*(1-m)+np.array(rgb(col),np.float32)/255*m)
        def nz(s,cell,seed=0,o=3,sx=1,sy=1): return nz(s.W,s.H,cell*K,s.seed*97+seed,o,sx,sy)
        def grid(s): return np.meshgrid((np.arange(s.W)+.5)/s.W,(np.arange(s.H)+.5)/s.H)
        def lay(s,f,blur=0,alpha=1):
            """draw with f(draw) on a mask-like layer of its own, blurred and see-through if wanted"""
            l=Image.new('RGBA',(s.W,s.H),(0,0,0,0)); f(ImageDraw.Draw(l)); 
            if blur: 
                c=l.convert('RGBa').filter(ImageFilter.GaussianBlur(blur*K)); l=c.convert('RGBA')
            if alpha<1: l.putalpha(l.getchannel('A').point(lambda q:int(q*alpha)))
            s.i=Image.alpha_composite(s.i.convert('RGBA'),l).convert('RGB'); return s
        def rect(s,x,y,w,h,c,r=0,o=None,lw=1,blur=0,alpha=1):
            B=[x*K,y*K,(x+w)*K-1,(y+h)*K-1]; kw=dict(fill=rgb(c) if c is not None else None,outline=rgb(o) if o is not None else None,width=max(1,int(lw*K)))
            if blur or alpha<1: return s.lay(lambda d:d.rounded_rectangle(B,r*K,**kw),blur,alpha)
            ImageDraw.Draw(s.i).rounded_rectangle(B,r*K,**kw); return s
        def ell(s,x,y,rx,ry,c=None,o=None,lw=1,blur=0,alpha=1):
            B=[(x-rx)*K,(y-ry)*K,(x+rx)*K,(y+ry)*K]; kw=dict(fill=rgb(c) if c is not None else None,outline=rgb(o) if o is not None else None,width=max(1,int(lw*K)))
            if blur or alpha<1: return s.lay(lambda d:d.ellipse(B,**kw),blur,alpha)
            ImageDraw.Draw(s.i).ellipse(B,**kw); return s
        def poly(s,p,c,blur=0,alpha=1): q=[(a*K,b*K) for a,b in p]; return s.lay(lambda d:d.polygon(q,fill=rgb(c)),blur,alpha)
        def line(s,p,c,w=1,blur=0,alpha=1): q=[(a*K,b*K) for a,b in p]; return s.lay(lambda d:d.line(q,fill=rgb(c),width=max(1,round(w*K)),joint='curve'),blur,alpha)
        def pen(s,p,c,w=1,j=.6,alpha=.92,closed=False,again=1):
            """a line drawn by hand: a little shaky, pressed more and less"""
            for _ in range(again):
                q=[]; P=list(p)+([p[0]] if closed else []); o=[s.r.uniform(-j,j) for _ in range(2)]
                for (x0,y0),(x1,y1) in zip(P,P[1:]):
                    n=max(1,int(math.hypot(x1-x0,y1-y0)/6))
                    for k in range(n): t=k/n; q.append((x0+(x1-x0)*t+s.r.uniform(-j,j)*.6+o[0],y0+(y1-y0)*t+s.r.uniform(-j,j)*.6+o[1]))
                q.append(P[-1]); s.line(q,c,w,0,alpha*s.r.uniform(.8,1))
            return s
        def text(s,x,y,t,f,z,c,an='mm',rot=0,alpha=1,sx=1,blur=0,stroke=0,sc=None):
            """an = PIL anchor; sx squeezes the letters"""
            ft=F(f,z); b=ft.getbbox(t,anchor='ls',stroke_width=int(stroke*K)); p=int(6*K); W,H=b[2]-b[0]+2*p,b[3]-b[1]+2*p; l=Image.new('RGBA',(W,H),(*rgb(c),0)); d=ImageDraw.Draw(l)
            d.text((p-b[0],p-b[1]),t,font=ft,anchor='ls',fill=(*rgb(c),255),stroke_width=int(stroke*K),stroke_fill=(*rgb(sc),255) if sc else None)
            if sx!=1: l=l.resize((max(1,int(W*sx)),H),Image.LANCZOS); W=l.width
            if blur: l=l.filter(ImageFilter.GaussianBlur(blur*K))
            ax={'l':-W/2+p,'m':0,'r':W/2-p}[an[0]]; cx,cy=-ax,0
            if rot: l=l.rotate(rot,Image.BICUBIC,expand=True); a=math.radians(rot); cx,cy=cx*math.cos(a),-cx*math.sin(a)
            if alpha<1: l.putalpha(l.getchannel('A').point(lambda q:int(q*alpha)))
            q=Image.new('RGBA',(s.W,s.H),(0,0,0,0)); q.paste(l,(int(x*K+cx-l.width/2),int(y*K+cy-l.height/2))); s.i=Image.alpha_composite(s.i.convert('RGBA'),q).convert('RGB'); return s
        def tw(s,t,f,z): return F(f,z).getlength(t)/K
        def fit(s,x,y,t,f,z,c,w,**k): q=s.tw(t,f,z); return s.text(x,y,t,f,z,c,sx=min(1,w/q),**k)
        def hw(s,x,y,t,f,z,c,j=1,alpha=.9,sl=0):
            """handwriting: every letter sits a little differently"""
            for ch in t:
                if ch!=' ': s._ch(x,y+s.r.uniform(-.04,.04)*z*j,ch,f,z*s.r.uniform(1-.05*j,1+.05*j),c,s.r.uniform(-4,4)*j,alpha*s.r.uniform(.82,1))
                x+=s.tw(ch,f,z)*s.r.uniform(.96,1.05); y+=sl*z*.3
            return s
        def _ch(s,x,y,ch,f,z,c,rot,al):
            ft=F(f,z); q=int(z*K*1.8); l=Image.new('RGBA',(q,q),(*rgb(c),0)); ImageDraw.Draw(l).text((q*.3,q*.66),ch,font=ft,anchor='ls',fill=(*rgb(c),int(255*al))); l=l.rotate(rot,Image.BICUBIC); s.i.paste(l,(int(x*K-q*.3),int(y*K-q*.36)),l); return s
        def worn(s,amt=.25,cell=30,seed=5,col=None):
            """uneven colour, the way old things have it"""
            m=s.nz(cell,seed,4); return s.mul(1-amt+2*amt*m) if col is None else s.mix(col,np.clip((m-.55)*2.2,0,1)*amt)
        def speck(s,n,c,z=(.3,1.2),alpha=.7):
            for _ in range(n): x,y,q=s.r.uniform(0,s.w),s.r.uniform(0,s.h),s.r.uniform(*z); ImageDraw.Draw(s.i).ellipse([(x-q)*K,(y-q)*K,(x+q)*K,(y+q*s.r.uniform(.6,1))*K],fill=rgb(c))
            return s
        def scr(s,n,c,L=(6,60),w=.5,alpha=.5,ang=None):
            q=[]
            for _ in range(n): x,y=s.r.uniform(0,s.w),s.r.uniform(0,s.h); a=s.r.uniform(0,3.14) if ang is None else ang+s.r.gauss(0,.15); l=s.r.uniform(*L); q.append([(x*K,y*K),((x+l*.5*math.cos(a)+s.r.uniform(-1,1))*K,(y+l*.5*math.sin(a)+s.r.uniform(-1,1))*K),((x+l*math.cos(a))*K,(y+l*math.sin(a))*K)])
            return s.lay(lambda d:[d.line(p,fill=(*rgb(c),s.r.randint(90,255)),width=max(1,round(w*K))) for p in q],.0,alpha)
        def edge(s,px,amt,col=(0,0,0),sides='ltrb',rough=.6,seed=9):
            X,Y=s.grid(); d=np.full((s.H,s.W),1e3,np.float32)
            for q in sides: d=np.minimum(d,{'l':X*s.w,'r':(1-X)*s.w,'t':Y*s.h,'b':(1-Y)*s.h}[q])
            return s.mix(col,np.clip(1-d/px/(1-rough+2*rough*s.nz(14,seed)),0,1)**1.5*amt)
        def weave(s,amt=.10,p=1.6):
            x=np.arange(s.W)/K; y=np.arange(s.H)/K; return s.mul(1-amt+amt*(np.sin(x*2*np.pi/p)[None,:]*.5+np.sin(y*2*np.pi/p)[:,None]*.5+(s.nz(1.2,77,1)-.5)*1.6))
        def stitch(s,p,c,w=.8,on=2.6,off=1.6,alpha=.8):
            q=[]
            for (x0,y0),(x1,y1) in zip(p,p[1:]):
                L=math.hypot(x1-x0,y1-y0); t=0
                while t<L: a,b=t/L,min(1,(t+on)/L); q.append([((x0+(x1-x0)*a)*K,(y0+(y1-y0)*a)*K),((x0+(x1-x0)*b)*K,(y0+(y1-y0)*b)*K)]); t+=on+off
            return s.lay(lambda d:[d.line(g,fill=rgb(c),width=max(1,round(w*K))) for g in q],0,alpha)
        def zip(s,p,tape,teeth=(150,150,155),w=6): s.line(p,(0,0,0),w+3,1.2,.45); s.line(p,tape,w); s.line(p,(20,20,22),1.8); return s.stitch(p,teeth,1.5,1,.9,.95)
        def tape(s,x,y,w=22,h=8,rot=0):
            a=math.radians(rot); q=[(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)) for u,v in ((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))]; return s.poly(q,(235,226,180),0,.55)
        def sun(s,amt=.18): X,Y=s.grid(); return s.mul((1+amt*(.5-(X*.5+Y*.5))*2).astype(np.float32))
    out={}
    def ss2(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
    def end(c): out[c.n]=c.i.resize(CELLS[c.n],Image.LANCZOS); return c
    BL,BK,RD=(22,36,122),(18,18,26),(172,22,30); PENC=(74,72,76)
    def heart(c,x,y,z,col,w=1,j=.6,alpha=.85,again=2): return c.pen([(x+z*.062*16*math.sin(t)**3/1.0,y-z*.062*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in [k*2*math.pi/26 for k in range(27)]],col,w,j*.6,alpha,again=again)
    def star(c,x,y,z,col,w=1,alpha=.85): return c.pen([(x+z*math.sin(k*4*math.pi/5),y-z*math.cos(k*4*math.pi/5)) for k in range(6)],col,w,.4,alpha)
    def cube(c,x,y,z,col,w=1,alpha=.9,hid=True):
        o=z*.42; c.pen([(x,y),(x+z,y),(x+z,y+z),(x,y+z)],col,w,.4,alpha,True); c.pen([(x,y),(x+o,y-o),(x+z+o,y-o),(x+z,y)],col,w,.4,alpha); c.pen([(x+z+o,y-o),(x+z+o,y+z-o),(x+z,y+z)],col,w,.4,alpha)
        if hid: [c.stitch(p,col,w*.9,3,3,alpha*.8) for p in ([(x+o,y-o),(x+o,y+z-o)],[(x+o,y+z-o),(x+z+o,y+z-o)],[(x+o,y+z-o),(x,y+z)])]
        return c
    def carve(c,f):
        """cut into the wood: dark groove with a light lower lip"""
        f(1.0,1.0,(246,222,168),.55); f(0,0,(84,50,22),.95); return c
    # ------------------------------------------------ desk and bench
    def lam(n,base,seed):
        c=C(n,base,seed); g=c.nz(5,1,4,14,.5); g2=c.nz(60,2,3,4,1); c.mul(.93+.14*g+.0*g2).mul(.90+.2*g2); X,Y=c.grid()
        c.mix((120,72,30),np.clip(np.abs(c.nz(9,3,2,22,.7)-.5)*-9+.45,0,1)*.35); return c
    c=lam('desk',(214,164,84),3); X,Y=c.grid(); w,h=c.w,c.h
    for q in (.26,.75): c.mix((236,200,132),np.exp(-((X-q)/.17)**2-((Y-.62)/.38)**2)*.55*(.4+.6*c.nz(40,int(q*9))))      # rubbed pale where the arms lie
    c.scr(150,(244,220,170),(8,70),.45,.40); c.scr(60,(110,66,30),(5,50),.45,.40); c.scr(26,(96,58,28),(30,150),.6,.35,.2)
    c.mix((110,78,44),c.nz(150,8,3)*.16); c.speck(130,(120,84,44),(.3,.9)); c.speck(50,(40,44,90),(.3,.8))
    c.ell(885,120,34,33,None,(120,76,36),2.0,1.0,.35); c.ell(888,121,33,33,None,(130,84,40),1.0,.6,.4)                           # tea glass ring
    carve(c,lambda dx,dy,k,al:c.text(150+dx,92+dy,'GOP 34','marker',50,k,rot=5,alpha=al))
    carve(c,lambda dx,dy,k,al:(heart(c,520+dx,178+dy,58,k,3.0,.8,al,1),c.text(494+dx,172+dy,'A','marker',34,k,alpha=al),c.text(520+dx,176+dy,'+','marker',26,k,alpha=al),c.text(546+dx,174+dy,'S','marker',34,k,alpha=al),c.line([(438+dx,232+dy),(606+dx,104+dy)],k,2.4,0,al),c.line([(592+dx,104+dy),(606+dx,104+dy),(604+dx,119+dy)],k,2.4,0,al)))
    carve(c,lambda dx,dy,k,al:c.text(1012+dx,408+dy,'10-A','type',46,k,rot=-6,alpha=al)); carve(c,lambda dx,dy,k,al:star(c,90+dx,404+dy,30,k,2.6,al))
    c.hw(270,66,'x²/4 + a','hand',34,BL); c.hw(262,108,'a = 3  mü ??','hand',24,BL); c.pen([(262,128),(396,124)],BL,1.76); c.pen([(262,132),(390,130)],BL,1.49)
    c.hw(660,66,'bu ders bitmez...','note',25,BK); c.hw(690,98,'bitti! 14.11','hand',21,RD,1.62); c.hw(166,250,'Metal','lum',40,BK,.7); c.pen([(160,276),(216,272),(270,278),(300,268)],BK,2.03,again=2)
    cube(c,360,262,46,BL,1.89); cube(c,384,330,30,BL,1.62); heart(c,745,250,26,RD,2.16); heart(c,776,268,15,RD,1.89); c.hw(796,250,'Zeynep','hand',26,RD); c.pen([(796,252),(884,246)],BK,2.2,2,.9,again=4)
    for k in (0,1): c.pen([(610+k*19,300),(608+k*19,358)],PENC,2.16); c.pen([(590,319+k*19),(648,317+k*19)],PENC,2.16)            # noughts and crosses
    for a,b,q in ((0,0,'x'),(1,1,'o'),(2,0,'o'),(0,2,'x'),(2,2,'x'),(0,1,'o'),(1,0,'x')): c.hw(592+a*19,311+b*19,q,'comic',17,PENC)
    c.hw(80,330,'sınav = kabus','hand',25,PENC); c.hw(470,392,'canım sıkılıyoooor','note',27,BL,1.89); c.hw(884,300,'kopya yok','comic',18,BK); c.pen([(880,302),(966,300)],BK,1.89,again=2); c.hw(884,326,'burda','comic',18,BK)
    for k in range(5): c.pen([(948+k*8,196),(945+k*8,222)],BL,1.89)
    c.pen([(942,216),(986,202)],BL,1.89); [c.pen([(1000+k*8,198),(998+k*8,222)],BL,1.89) for k in range(3)]                                            # days counted
    c.pen([(300+22*math.cos(t*.5)*t/22,420+16*math.sin(t*.5)*t/22) for t in range(46)],BL,1.62,.8); c.pen([(700+t*2.2,420+9*math.sin(t*.9)) for t in range(44)],BK,1.49,.8)  # doodles
    c.pen([(1042,60),(1080,60),(1086,72),(1078,92),(1044,92),(1036,72)],BK,1.89,closed=True); c.ell(1052,74,4,5,BK); c.ell(1070,74,4,5,BK); c.pen([(1050,98),(1052,106),(1060,100),(1068,107),(1072,98)],BK,1.76); c.hw(1010,130,'fizik','lum',24,BK)
    q=[(840+s_*math.cos(a)*c.r.uniform(.8,1.1),410+.55*s_*math.sin(a)) for a in [k*.42 for k in range(15)] for s_ in (30,)]; c.poly(q,(238,238,232),.4,.92); c.hw(817,409,'ÖSS :(','hand',17,BL)       # correction fluid
    [c.ell(c.r.uniform(40,1100),c.r.uniform(30,440),1.5,1.5,(60,36,18)) for _ in range(24)]; c.pen([(930,420),(960,436),(925,446),(964,455),(930,460)],BL,2.2,1.5,.8,again=3)
    c.line([(570,0),(570,h)],(96,60,26),.8,.4,.30); c.edge(20,.42,(92,54,22)); c.edge(7,.6,(60,34,14)); end(c)
    c=lam('bench',(196,140,72),5); X,Y=c.grid()
    for q in (.27,.74): c.mix((226,184,116),np.exp(-((X-q)/.16)**2-((Y-.5)/.5)**2)*.6*(.4+.6*c.nz(30,int(q*9))))
    c.scr(130,(236,206,150),(8,90),.45,.42,0); c.scr(50,(90,52,24),(8,60),.5,.45); carve(c,lambda dx,dy,k,al:c.text(610+dx,80+dy,'SERKAN','type',36,k,alpha=al,rot=2)); c.hw(120,60,'buraya oturma','hand',26,BK); c.hw(330,100,'9-B gelsin','comic',20,BL); heart(c,770,80,24,RD,1.6)
    c.line([(0,50),(860,50)],(70,40,18),1.6,.4,.55); c.line([(0,100),(860,100)],(70,40,18),1.6,.4,.55); c.edge(9,.55,(74,42,18)); end(c)
    c=lam('wood',(158,98,48),8); c.scr(70,(206,150,90),(8,60),.45,.4,0); c.scr(24,(64,36,16),(8,60),.5,.45); c.edge(8,.5,(60,32,14)); end(c)
    # ------------------------------------------------ squared notebook
    c=C('notebook',(247,246,238),4); w,h=c.w,c.h; L=[]
    for k in range(int(w/7.4)+1): c.line([(k*7.4,0),(k*7.4,h)],(150,178,212),.45,0,.62)
    for k in range(int(h/7.4)+1): c.line([(0,k*7.4),(w,k*7.4)],(150,178,212),.45,0,.62)
    c.line([(200,0),(200,h)],(214,80,86),.8,0,.7); c.line([(270,0),(270,h)],(214,80,86),.8,0,.7)
    c.hw(18,18,'Matematik','hand',19,RD); c.hw(148,18,'9.11.06','hand',13,BL); c.pen([(16,30),(100,29)],RD,1); cube(c,26,72,58,BL,1.3)
    for t,x,y in (('A',16,136),('B',86,138),('a',52,140),('a',112,106),('d',58,92),('C',114,112)): c.hw(x,y,t,'hand',14,BL)
    c.pen([(26,130),(108,48)],RD,1.1); c.hw(126,58,'V = a³','hand',17,BL); c.hw(126,82,'A = 6a²','hand',17,BL); c.hw(126,106,'d = a. 3','hand',17,BL); c.pen([(160,106),(164,111),(168,98),(186,98)],BL,1)
    c.pen([(120,96),(190,94),(194,118),(122,120)],RD,1,1,.8,True); c.hw(16,166,'Soru:  a = 4 cm ise','hand',16,BL); c.hw(16,187,'V = 4³ = 64 cm³','hand',16,BL); c.hw(16,208,'A = 6 . 16 = 96 cm²','hand',16,BL); c.pen([(14,218),(150,217)],BL,1); c.pen([(14,221),(148,220)],BL,1)
    c.hw(16,240,'d² = 4² + 4² + 4²','hand',15,PENC); c.hw(16,260,'(sınavda çıkar!!)','note',14,RD); star(c,150,258,8,RD,1); c.hw(18,292,'ödev: s. 47  1-12','hand',15,BL)
    for i,t in enumerate(['f(x) = x² - 4x + 3','Δ = b² - 4ac = 4','x₁ = 1    x₂ = 3']):
        t=t.replace('₁',',').replace('₂',';'); X0=282
        for part in [t]: c.hw(X0,22+i*21,part.replace('x, =','x1 =').replace('x; =','x2 ='),'hand',16,BL)
    ox,oy=322,166; c.pen([(286,oy),(452,oy)],PENC,1.1,.4); c.pen([(ox,88),(ox,226)],PENC,1.1,.4); c.pen([(ox+4+t*4.0,oy-(((t*4.0+4)/20.0)**2-4*((t*4.0+4)/20.0)+3)*16) for t in range(-1,24)],BL,1.5,.3)
    [c.pen([(ox+k*20,oy-3),(ox+k*20,oy+3)],PENC,.9,.2) for k in (1,2,3,4)]; c.hw(ox+13,oy+11,'1','hand',12,PENC); c.hw(ox+61,oy+11,'3','hand',12,PENC); c.hw(446,oy+10,'x','hand',12,PENC); c.hw(ox-14,92,'y','hand',12,PENC); c.pen([(448,oy-4),(454,oy),(448,oy+4)],PENC,1,.2); c.pen([(ox-4,92),(ox,86),(ox+4,92)],PENC,1,.2)
    c.hw(284,240,'sin²x + cos²x = 1','hand',16,BL); c.hw(284,262,'ezberle!','note',15,RD); [c.pen([(406+7*math.cos(a)*(1+.6*math.cos(5*a)),272-0+7*math.sin(a)*(1+.6*math.cos(5*a))) for a in [k*.21 for k in range(31)]],BL,.9,.2)]
    heart(c,440,280,13,RD,1); c.hw(284,296,'- iksir :) -','hand',17,PENC); cube(c,404,300,14,PENC,.9); [c.pen([(362+k*5,308),(376+k*5,290)],PENC,.8,.4) for k in range(5)]
    X,Y=c.grid(); c.mul((1-.38*np.exp(-((X-.5)/.022)**2)-.10*np.exp(-((X-.5)/.09)**2)).astype(np.float32)); c.mix((196,170,110),np.clip((c.nz(60,3)-.62)*3,0,1)*.25); c.edge(9,.25,(170,150,110)); end(c)
    # ------------------------------------------------ notice board
    c=C('board',(188,136,82),6); c.mul(.80+.4*c.nz(3,1,2)); c.speck(1500,(120,78,40),(.4,1.3)); c.speck(900,(218,172,116),(.4,1.2)); c.worn(.10,90)
    def sheet(n,x,y,w,h,rot,paper,f,pins=((.5,.04),),pc=RD,curl=1):
        CELLS['_']=(w,h); q=C('_',paper,sum(map(ord,n))); f(q); q.edge(12,.16,(150,130,90)); X,Y=q.grid(); q.mul((1-.10*np.exp(-((Y-.5)/.012)**2)*curl-.05*X).astype(np.float32)); a=math.radians(rot)
        l=q.i.convert('RGBA').rotate(rot,Image.BICUBIC,expand=True); m=l.getchannel('A'); sh=Image.new('RGBA',(c.W,c.H),(0,0,0,0)); px,py=int(x*K-l.width/2),int(y*K-l.height/2); sh.paste((20,10,0,120),(px+3*K,py+4*K),m); c.i=Image.alpha_composite(c.i.convert('RGBA'),sh.filter(ImageFilter.GaussianBlur(2.6*K))); c.i.paste(l,(px,py),m); c.i=c.i.convert('RGB')
        for u,v in pins:
            dx,dy=(u-.5)*w,(v-.5)*h; X_,Y_=x+dx*math.cos(a)+dy*math.sin(a),y-dx*math.sin(a)+dy*math.cos(a); k=[RD,(30,80,170),(30,130,60),(230,180,30)][c.r.randrange(4)]; c.ell(X_+2.4,Y_+3.4,5,4,(0,0,0),blur=1.2,alpha=.55); c.ell(X_,Y_,4.6,4.6,k); c.ell(X_-1.2,Y_-1.4,1.6,1.4,(255,255,255),alpha=.8)
    def lines(q,x,y,w,n,dy,f='cour',z=8,seed=1):
        r=random.Random(seed); W='öğrenci sınıf okul saat tarih veli ders kitap imza liste cuma salı kurs ücret başvuru sayın önemli katılım gün hafta kat salon bahçe'.split()
        for i in range(n):
            t=''
            while q.tw(t,f,z)<w*(.55 if i==n-1 else .93): t+=r.choice(W)+' '
            while q.tw(t,f,z)>w: t=t[:-1]
            q.text(x,y+i*dy,t,f,z,(50,48,52),'lm')
    def n1(q): q.text(82,22,'T.C.','tb',9,BK); q.text(82,34,'OKUL MÜDÜRLÜĞÜ','tb',8.5,BK); q.fit(82,74,"ÖSS'ye",'blk',34,(20,20,24),140); q.text(82,120,'204','imp',62,(190,24,28)); q.fit(82,164,'gün','blk',34,(20,20,24),140); lines(q,14,190,136,2,10,'tr',8.5); 
    def n2(q): q.rect(5,5,q.w-10,q.h-10,None,0,(20,60,30),1.6); q.fit(95,26,'HALI SAHA','imp',30,(16,84,44),160); q.fit(95,54,'TURNUVASI','imp',30,(16,84,44),160); q.ell(95,96,21,21,(250,250,250),(20,20,20),1.6); q.poly([(95+8*math.sin(k*1.2566),96-8*math.cos(k*1.2566)) for k in range(5)],(20,20,20)); [q.line([(95+8*math.sin(k*1.2566),96-8*math.cos(k*1.2566)),(95+20*math.sin(k*1.2566),96-20*math.cos(k*1.2566))],(20,20,20),1.4) for k in range(5)]; q.fit(95,136,'Takımını kur, gel! (7 kişi)','comic',12,(30,30,40),168); q.fit(95,154,'Kayıt: kantin, Cuma 16.00','comic',12,(30,30,40),168)
    def n3(q): q.fit(74,24,'FOTOĞRAF ÇEKİMİ','ab',15,(30,30,60),132); q.fit(74,46,'Cuma günü','brush',26,(170,30,50),120); q.rect(48,62,50,34,(60,60,66),4); q.rect(60,56,16,8,(60,60,66),2); q.ell(73,79,12,12,(190,200,215),(20,20,20),2); q.ell(73,79,6,6,(40,50,80)); q.ell(90,69,2.5,2.5,(250,240,180)); lines(q,12,110,124,3,10,'type',8); q.text(74,142,'4 poz: 3 YTL','type',11,BK)
    def n4(q): q.hw(12,18,'KAYIP KALEMLİK','marker',17,(20,40,150)); lines(q,0,0,1,0,1); q.hw(12,40,'mavi, üstünde','hand',15,BK); q.hw(12,58,'yıldız var.','hand',15,BK); q.hw(12,78,'Bulan 9-B ye','hand',15,BK); q.hw(12,96,'getirsin lütfen :(','hand',15,BK); q.rect(118,52,36,16,(60,110,200),5); star(q,136,61,5,(250,220,60),1.2)
    def n5(q):                                                                                                       # dot matrix print on fan-fold paper
        [q.rect(8,k*14,q.w-16,7,(214,234,216)) for k in range(int(q.h/14)+1)]; [(q.ell(4,5+k*10,1.8,1.8,(150,110,70)),q.ell(q.w-4,5+k*10,1.8,1.8,(150,110,70))) for k in range(int(q.h/10)+1)]
        q.text(q.w/2,12,'10-A SINIF LİSTESİ','courb',10,(60,60,80)); r=random.Random(4); N='AYDIN,KAYA,DEMİR,ŞAHİN,ÇELİK,YILDIZ,ÖZTÜRK,ARSLAN,DOĞAN,KILIÇ,ASLAN,ÇETİN,KARA,KOÇ,KURT,ÖZDEMİR,ŞİMŞEK,POLAT'.split(','); G='E.,B.,H.,S.,O.,M.,A.,Z.,G.,D.'.split(',')
        for i,n in enumerate(N[:int((q.h-30)/10.4)]): q.text(14,27+i*10.4,f'{i+1:>2} {r.randint(100,999)} {n} {r.choice(G)}'.ljust(21)+f'{r.randint(1,5)}','cour',8.6,(66,66,90),'lm')
        a=q.a(); y=np.arange(q.H); a[(y%(K*2))<1]=a[(y%(K*2))<1]*.6+.4*np.array([.95,.97,.94]); q.put(a)
    def n6(q): q.text(66,16,'SINAV TAKVİMİ','courb',11,BK); [q.line([(8,28+k*15),(q.w-8,28+k*15)],BK,.8) for k in range(7)]; [q.line([(x,28),(x,118)],BK,.8) for x in (8,48,q.w-8)]; [(q.text(28,36+k*15,d,'cour',8.6,BK),q.text(90,36+k*15,s,'cour',8.6,BK)) for k,(d,s) in enumerate((('GÜN','DERS'),('6 Kas','Matematik'),('8 Kas','Fizik'),('9 Kas','Kimya'),('13 Kas','Türkçe'),('15 Kas','Tarih')))]
    def n7(q): q.fit(62,18,'GİTAR DERSİ','imp',20,(250,240,90),110,stroke=0); q.hw(12,40,'elektro - akustik','note',12,(255,255,255)); q.pen([(40,86),(84,58)],(255,255,255),2.6,.2); q.ell(34,90,11,9,(240,90,40)); q.ell(44,82,8,7,(240,90,40)); [q.line([(6+k*14.4,104),(6+k*14.4,130)],(200,200,200),.8) for k in range(9)]; [q.text(13+k*14.4,117,'0555 000 00','ar',4.6,(230,230,230),rot=90) for k in range(8)]
    def n8(q): q.fit(60,16,'KİTAP FUARI GEZİSİ','ab',12,(20,60,120),108); lines(q,8,32,104,5,9,'tr',8); q.text(60,84,'25 Kasım','type',12,RD)
    sheet('a',96,120,164,212,1.5,(250,249,243),n1,((.06,.04),(.94,.05))); sheet('b',288,104,190,172,-2,(222,240,214),n2,((.08,.06),(.92,.06))); sheet('c',474,94,148,156,2.5,(252,248,226),n3); sheet('d',620,124,150,226,-1.2,(250,252,248),n5,((.06,.02),(.94,.02)))
    sheet('e',98,330,170,112,-3,(255,246,160),n4,((.5,.07),)); sheet('f',286,282,150,150,2,(248,248,246),n6,((.07,.05),(.93,.05))); sheet('g',446,266,126,134,-4,(28,30,40),n7,((.5,.06),),curl=0); sheet('h',610,330,122,100,3,(238,244,252),n8)
    sheet('i',104,456,150,102,2,(252,214,214),lambda q:(q.hw(12,18,'SATILIK','marker',22,RD),q.hw(12,42,'discman (az kull.)','hand',13,BK),q.hw(12,60,'35 YTL','hand',18,BK),q.hw(12,82,'11-C  Volkan','hand',13,BL)))
    sheet('j',272,436,154,130,-1.5,(250,250,246),lambda q:(q.fit(77,18,'MÜNAZARA','goth',20,(80,20,90),140),lines(q,10,38,134,7,9.6,'type',7.6),q.ell(118,108,18,12,None,(60,60,170),1.4,alpha=.8),q.text(118,108,'ONAY','ab',8,(60,60,170),rot=12,alpha=.8)),((.06,.05),(.94,.05)))
    sheet('k',438,428,142,150,3,(196,224,248),lambda q:(q.fit(71,24,'TİYATRO','pho',30,(180,30,60),126),q.fit(71,50,'seçmeleri','brush',24,(40,40,90),110),q.ell(50,84,17,20,(255,250,240),(40,40,60),1.4),q.ell(92,90,17,20,(60,60,80),(20,20,40),1.4),q.pen([(42,90),(50,97),(58,90)],BK,1.6,.2),q.pen([(84,102),(92,95),(100,102)],(255,255,255),1.6,.2),q.text(71,128,'Salı 15.30 · salon','comic',11,BK)))
    sheet('l',606,454,130,92,-2.5,(255,255,252),lambda q:(q.hw(10,18,'Kantinde veresiye','hand',13,BL),q.hw(10,36,'defteri doldu!!','hand',15,RD),q.hw(10,60,'- Kantinci','hand',14,BL)))
    c.ell(196,262,4,4,(230,180,30)); c.ell(520,190,4,4,(30,130,60)); c.edge(10,.5,(50,28,10),rough=.2); end(c)
    # ------------------------------------------------ bags (the front is in the middle, the back at both ends)
    def bag(n,seed,base,pock,trim,teeth,dirt):
        c=C(n,base,seed,640); w,h=c.w,c.h; u0,u1,v0,v1=BAGPOCKET; X=lambda u:u*w; Y=lambda v:(1-v)*h
        c.rect(X(.72),0,X(.28)+1,h,pock); c.rect(0,0,X(.28),h,pock)
        arch=lambda u,t,b:[(X(.5-u),Y(b)),(X(.5-u),Y(t-.16)),(X(.5-u*.92),Y(t-.05)),(X(.5-u*.70),Y(t)),(X(.5+u*.70),Y(t)),(X(.5+u*.92),Y(t-.05)),(X(.5+u),Y(t-.16)),(X(.5+u),Y(b))]
        c.zip(arch(.262,.93,.12),trim,teeth,7); c.stitch(arch(.235,.88,.06),teeth,.8,alpha=.45)
        c.line([(X(.5-.215),h),(X(.5-.215),Y(.62)),(X(.5+.215),Y(.62)),(X(.5+.215),h)],(0,0,0),1.2,.6,.35)
        c.rect(X(u0),Y(v1),X(u1-u0),Y(v0)-Y(v1),pock,10); c.rect(X(u0),Y(v1),X(u1-u0),Y(v0)-Y(v1),None,10,(0,0,0),1.4,.5,.6); c.zip([(X(u0)+7,Y(v0)-20),(X(u0)+7,Y(v1)+16),(X(u0)+16,Y(v1)+8),(X(u1)-16,Y(v1)+8),(X(u1)-7,Y(v1)+16),(X(u1)-7,Y(v0)-20)],trim,teeth,6)
        return c,X,Y
    def bagend(c,dirt,ao=1):
        w,h=c.w,c.h; X,Y=c.grid(); V=1-Y; u0,u1,v0,v1=BAGPOCKET; c.weave(.16,1.7); c.mul(.90+.20*c.nz(70,31,4)); g=c.nz(30,12,3,.5,2.2); c.mul((1-.15*np.clip(np.abs(g-.5)*-5+1,0,1)*np.clip(1.15-V,0,1)).astype(np.float32))                      # creases
        s=np.exp(-np.clip((v0-V)/.06,0,9)**1)*(V<v0)*(X>u0)*(X<u1)*.45; s2=(np.exp(-np.abs(X-u0)/.012)*(X<u0)+np.exp(-np.abs(X-u1)/.012)*(X>u1))*(V>v0)*(V<v1)*.4; c.mul((1-s-s2).astype(np.float32))
        c.mul((.45+.55*np.clip(V/.16,0,1)**.7).astype(np.float32)); c.mul((1.10-.22*np.abs(np.sin(X*2*np.pi))**2).astype(np.float32)); c.mix(dirt,(.35+.65*c.nz(26,4,5))*np.clip(1-V/.34,0,1)**1.4*.50); c.mix((235,235,225),ss2(.5,1,c.nz(22,14,5))*.09); return end(c)
    c,X,Y=bag('bag_a',11,(36,46,84),(112,116,124),(26,30,50),(150,152,160),(140,120,92)); c.rect(X(.41),Y(.40),X(.18),34,(24,30,58),4); c.stitch([(X(.41)+3,Y(.40)+3),(X(.59)-3,Y(.40)+3),(X(.59)-3,Y(.40)+31),(X(.41)+3,Y(.40)+31),(X(.41)+3,Y(.40)+3)],(170,175,190),.7); c.fit(X(.5),Y(.40)+17,'KAMPÜS','tre',24,(220,222,230),100); c.poly([(X(.28),Y(.62)),(X(.33),Y(.62)),(X(.31),Y(.92)),(X(.265),Y(.86))],(112,116,124),.3,.9); c.poly([(X(.72),Y(.62)),(X(.67),Y(.62)),(X(.69),Y(.92)),(X(.735),Y(.86))],(112,116,124),.3,.9)
    c.hw(X(.43),Y(.76),'10-A','marker',18,(205,208,216)); c.line([(X(.34),Y(.70)),(X(.66),Y(.70))],(196,200,206),3.5,.2,.8); bagend(c,(150,132,104))
    c,X,Y=bag('bag_b',12,(30,30,33),(38,38,42),(16,16,18),(176,176,180),(150,140,124)); WH=(238,238,232)
    def patch(x,y,pts,bg,rim,f): c.poly([(x+a+1.5,y+b+2) for a,b in pts],(0,0,0),1.2,.6); c.poly([(x+a,y+b) for a,b in pts],bg); c.stitch([(x+a*.9,y+b*.9) for a,b in pts+pts[:1]],rim,.9,2,1.2,1); f(x,y)
    circ=lambda r_:[(r_*math.cos(k*.2618),r_*math.sin(k*.2618)) for k in range(24)]; bx=lambda a,b:[(-a,-b),(a,-b),(a,b),(-a,b)]
    patch(X(.42),Y(.30),circ(20),(176,26,30),(250,220,120),lambda x,y:(c.text(x,y,'KARA','imp',12,(250,240,220)),c.text(x,y+10,'KUTU','imp',9,(250,240,220)))); patch(X(.555),Y(.37),bx(30,13),(20,20,22),(230,230,230),lambda x,y:c.fit(x,y,'FIRTINA','lum',17,(235,235,235),54)); patch(X(.575),Y(.20),circ(14),(240,200,40),(30,30,30),lambda x,y:(c.ell(x-5,y-3,1.8,2.6,(20,20,20)),c.ell(x+5,y-3,1.8,2.6,(20,20,20)),c.pen([(x-7,y+4),(x-3,y+8),(x+3,y+8),(x+7,y+4)],(20,20,20),1.6,.1,1)))
    patch(X(.50),Y(.77),bx(38,13),(60,20,90),(200,170,240),lambda x,y:c.fit(x,y,'GÜRÜLTÜ','pho',21,(240,230,250),68)); c.hw(X(.365),Y(.585)-1,'PUNK ölmedi','marker',21,WH,1.5,1); c.hw(X(.565),Y(.59),'GOP','marker',22,WH,1.3,1); star(c,X(.36),Y(.70),11,WH,2.2,1); c.pen([(X(.62)+11*math.cos(k*.3),Y(.74)+11*math.sin(k*.3)) for k in range(22)],WH,2.2,.5,1); c.pen([(X(.62)-7,Y(.74)+9),(X(.62),Y(.74)-11),(X(.62)+7,Y(.74)+9)],WH,2.2,.5,1); c.pen([(X(.62)-10,Y(.74)+3),(X(.62)+10,Y(.74)+2)],WH,2.2,.5,1)
    c.hw(X(.155),Y(.50),'10-A','marker',24,WH,1.5,.95); c.pen([(X(.80),Y(.62)),(X(.84),Y(.50)),(X(.82),Y(.50)),(X(.86),Y(.36))],WH,2.4,.5,.95); heart(c,X(.80),Y(.25),20,WH,2.2,alpha=.95); [c.ell(X(.39),Y(.12)-k*10,2.8,2.8,(190,190,196)) for k in range(4)]; bagend(c,(150,140,124))
    c,X,Y=bag('bag_c',13,(158,32,36),(126,22,28),(40,20,22),(190,180,170),(120,98,76)); c.rect(X(.29),Y(.66),X(.42),13,(28,26,30)); c.fit(X(.5),Y(.66)+6.5,'S P O R T İ F','ab',11,(230,228,224),130); c.ell(X(.5),Y(.29),38,19,(28,26,30)); c.ell(X(.5),Y(.29),35.5,16.5,None,(220,216,210),1); c.fit(X(.5),Y(.29),'rüzgâr','brush',29,(236,232,226),60); c.hw(X(.37),Y(.80),'E. K.','marker',15,(60,10,12),1,.8); bagend(c,(120,104,84))
    # ------------------------------------------------ coats
    def coat(n,k,seed,base,f,sl,slf,lint):
        c=C(n,base,seed,390); X,Y=c.grid(); w,h=c.w,c.h; f(c); A=2*np.pi*X; V=1-Y; s=.25+.75*(1-V)
        g=s*(.50*np.sin(A*5+1.1+1.3*V)+.32*np.sin(A*8+4-2.1*V)+.22*np.sin(A*3+V*7)) if k=='a' else s*(.55*np.sin(A*4+.4-1.6*V)+.30*np.sin(A*7+2+1.7*V)+.28*np.sin(A*2+V*6+1))
        c.weave(.13,1.9 if k=='a' else 2.6); c.mul((1+.34*g).astype(np.float32)); c.mul(.92+.16*c.nz(60,3,4)); c.mul((1.08-.30*(np.sin(A*.5)<.5)*.6-.12*np.abs(np.cos(A*.5))).astype(np.float32)); c.mul((.70+.30*np.clip(V/.08,0,1)).astype(np.float32)); c.mix(lint,ss2(.55,1,c.nz(16,6,5))*.14); end(c)
        c=C(sl,base,seed+3); X,Y=c.grid(); slf(c); c.weave(.13,1.9); g=c.nz(13,2,3,2.6,.8); c.mul((.90+.26*g).astype(np.float32)); c.mul((.96+.12*np.sin(X*2*np.pi-.6)).astype(np.float32)); end(c)
    def ca(c):
        w,h=c.w,c.h; Yv=lambda v:(1-v)*h; c.rect(0,Yv(.80),w,3,(20,24,36),alpha=.6,blur=.5); c.rect(w*.5-9,0,18,h,(34,42,66)); c.zip([(w*.5,0),(w*.5,h)],(20,24,40),(190,190,196),7); c.stitch([(w*.5+12,0),(w*.5+12,h)],(120,130,160),.7); c.stitch([(w*.5-12,0),(w*.5-12,h)],(120,130,160),.7)
        for sd in (-1,1): x=w*.5+sd*50-16; c.rect(x,Yv(.42),32,44,(38,48,76),3); c.rect(x,Yv(.42),32,44,None,3,(10,12,22),1,.4,.8); c.rect(x-1,Yv(.44),34,12,(44,55,86),2); c.line([(x-1,Yv(.44)+12),(x+33,Yv(.44)+12)],(0,0,0),1.6,.7,.7); c.ell(x+16,Yv(.44)+7,2.2,2.2,(170,170,176)); c.stitch([(x+2,Yv(.42)+41),(x+30,Yv(.42)+41)],(120,130,160),.7)
        c.rect(w*.5-62,Yv(.68),34,12,(196,200,206),1); c.fit(w*.5-45,Yv(.68)+6,'poyraz','tre',9,(30,40,80),30)
    def cb(c):
        w,h=c.w,c.h; Yv=lambda v:(1-v)*h; c.rect(w*.5+7,0,1.6,h,(30,22,16),alpha=.8,blur=.4); c.rect(w*.5-14,0,21,h,(112,88,62)); c.stitch([(w*.5+3,0),(w*.5+3,h)],(190,166,130),.7)
        for k,v in enumerate((.84,.66,.48,.30)): y=Yv(v); c.line([(w*.5-22,y),(w*.5+22,y+1)],(40,28,20),2.4); c.ell(w*.5-22,y,4,3.4,(64,46,32)); c.ell(w*.5+22,y,4,3.4,(64,46,32)); c.rect(w*.5-9,y-2.6,18,5.2,(208,178,126),2.6); c.line([(w*.5-8,y+2.4),(w*.5+8,y+2.4)],(0,0,0),1,.5,.6)
        for sd in (-1,1): x=w*.5+sd*56-19; c.rect(x,Yv(.36),38,50,(116,92,64),4); c.rect(x,Yv(.36),38,50,None,4,(34,24,16),1.1,.4,.8); c.stitch([(x+3,Yv(.36)+5),(x+35,Yv(.36)+5)],(190,166,130),.8)
        for k in range(1,7): c.line([(0,k*h/7),(w,k*h/7)],(64,44,34),2.4,.5,.22); c.line([(k*w/7+18,0),(k*w/7+18,h)],(64,44,34),2.4,.5,.22)
    coat('coat_a','a',21,(36,45,72),ca,'slv_a',lambda c:(c.rect(0,c.h-16,c.w,16,(24,28,44)),c.stitch([(0,c.h-18),(c.w,c.h-18)],(120,130,160),.8)),(170,170,180)); coat('coat_b','b',22,(122,97,68),cb,'slv_b',lambda c:(c.rect(0,c.h-26,c.w,3,(40,28,20)),c.ell(20,c.h-17,3.6,3.6,(208,178,126))),(210,200,180))
    # ------------------------------------------------ television, recorder, projector
    c=C('tvscreen',(48,56,54),31); X,Y=c.grid(); c.mul((1.25-.9*((X-.5)**2+(Y-.5)**2)*1.6).astype(np.float32)); c.poly([(24,18),(74,12),(80,60),(26,68)],(172,190,192),2.4,.38); c.line([(50,14),(53,64)],(40,48,48),2.4,1,.7); c.line([(24,42),(78,36)],(40,48,48),2.4,1,.7); c.poly([(110,150),(190,96),(200,156)],(120,132,132),9,.22); c.mix((190,186,170),c.nz(60,3,2)*.08); [c.pen([(60+k*7,112),(66+k*8,84),(82+k*7,78)],(150,160,158),3,.6,.16) for k in range(3)]; c.hw(104,60,'SİL','comic',22,(150,160,158),1,.30); c.edge(9,.8,(8,9,9),rough=.1); end(c)
    c=C('tvpanel',(44,44,47),32); c.mul(.9+.2*c.nz(1,1,1)); c.text(10,20,'TELSAN','goth',15,(200,202,206),'lm'); c.text(10,32,'color 55 stereo','ar',6,(170,170,176),'lm'); [(c.rect(92+k*14,13,10,8,(26,26,28),1.5),c.line([(93+k*14,13),(101+k*14,13)],(120,120,124),.8),c.text(97+k*14,28,q,'ar',5,(180,180,184))) for k,q in enumerate(('AV','-','+','P','OK'))]; c.ell(176,20,8,8,(24,24,26),(110,110,114),1); c.ell(192,12,2,2,(230,40,30)); end(c)
    c=C('vcr',(58,58,62),33); c.mul(.9+.2*c.nz(1,1,1)); c.rect(0,0,300,3,(110,110,114)); c.rect(14,10,150,28,(24,24,26),2); c.rect(14,10,150,28,None,2,(8,8,9),1.2); c.line([(16,37),(162,37)],(130,130,134),.9); c.text(89,24,'V H S','ab',9,(120,120,124)); c.rect(178,10,86,24,(8,12,12),1.5)
    def seg(c,x,y,z,t,col):
        for ch in t:
            if ch==':': c.ell(x+z*.12,y-z*.25,z*.06,z*.06,col); c.ell(x+z*.12,y+z*.25,z*.06,z*.06,col); x+=z*.34; continue
            D=dict(zip('0123456789',('abcdef','bc','abged','abgcd','fgbc','afgcd','afgedc','abc','abcdefg','abfgcd')))[ch]; P=dict(a=((0,-.5),(.5,-.5)),b=((.5,-.5),(.5,0)),c=((.5,0),(.5,.5)),d=((0,.5),(.5,.5)),e=((0,0),(0,.5)),f=((0,-.5),(0,0)),g=((0,0),(.5,0)))
            for q in 'abcdefg': (ax,ay),(bx_,by)=P[q]; on=q in D; c.line([(x+ax*z+(bx_-ax)*z*.08,y+ay*z+(by-ay)*z*.08),(x+bx_*z-(bx_-ax)*z*.08,y+by*z-(by-ay)*z*.08)],col if on else tuple(v*.12 for v in col),z*.11)
            x+=z*.74
    seg(c,192,22,15,'00:00',(90,255,190)); c.rect(186,11,74,22,(90,255,190),4,blur=5,alpha=.16); c.text(272,16,'●','ab',7,(220,40,30)); [(c.rect(16+k*26,48,20,9,(78,78,82),1.5),c.line([(17+k*26,48),(35+k*26,48)],(150,150,154),.8),c.text(26+k*26,63,q,'ar',5.4,(190,190,194))) for k,q in enumerate(('REW','PLAY','FF','STOP','REC','EJECT'))]; c.text(290,52,'videon','tre',14,(196,198,204),'rm'); c.text(290,64,'HI-FI · SP/LP','ar',5.4,(170,170,174),'rm'); c.scr(30,(130,130,134),(5,30),.4,.3); c.worn(.06); end(c)
    c=C('vhs',(240,238,226),34); c.rect(0,0,8,30,(200,60,50)); c.hw(16,15,'Fizik - Optik 2','hand',15,BL); c.edge(6,.3,(140,120,80)); end(c)
    c=C('remote',(34,34,37),35); c.rect(4,4,44,162,(44,44,48),5); c.ell(26,16,6,6,(190,36,32)); [c.rect(8+k%3*13,30+k//3*14,10,9,(208,208,204) if k<9 else (120,130,150),2.4) for k in range(12)]; [c.text(13+k%3*13,34.5+k//3*14,str(k+1),'ab',6,(30,30,30)) for k in range(9)]; c.ell(26,104,15,15,(70,70,76)); c.ell(26,104,6,6,(150,150,156)); [c.ell(11+k*10,130,3.6,3.6,k_) for k,k_ in enumerate(((190,40,40),(40,140,60),(220,190,50),(50,90,190)))]; c.text(26,152,'videon','tre',9,(190,190,196))
    c.poly([(8,2),(20,2),(12,168),(4,168)],(255,255,255),1.5,.26); c.poly([(34,2),(38,2),(46,168),(40,168)],(255,255,255),.8,.22); [c.pen([(c.r.uniform(0,20),y),(c.r.uniform(20,34),y+c.r.uniform(-9,9)),(52,y+c.r.uniform(-9,9))],(255,255,255),.7,.6,.35) for y in (24,58,88,122,146,160)]; end(c)
    c=C('slide',(226,236,236),36); c.text(75,14,'HÜCRE','ab',12,(20,20,60)); c.ell(75,82,58,46,(196,226,200),(20,60,40),2); c.ell(75,82,54,42,None,(20,60,40),1); c.ell(66,84,18,16,(214,150,170),(120,20,60),1.6); c.ell(68,86,6,6,(120,20,60)); [c.ell(x,y,8,4,(240,180,110),(150,80,20),1.2) for x,y in ((106,68),(110,100),(44,58),(38,100))]; [c.hw(x,y,t,'hand',12,BL) for x,y,t in ((6,30,'çekirdek'),(100,34,'zar'),(92,136,'mitokondri'))]; c.pen([(38,38),(60,74)],BL,1); c.pen([(108,40),(112,54)],BL,1); c.pen([(116,130),(110,106)],BL,1); end(c)
    # ------------------------------------------------ exam books, magazines
    c=C('tb_cover',(22,54,128),41); X,Y=c.grid(); c.mix((60,120,200),(1-Y)*.6); c.poly([(0,180),(210,120),(210,290),(0,290)],(240,190,30)); c.poly([(0,196),(210,136),(210,146),(0,206)],(200,30,36)); c.text(105,40,'ÖSS','blk',62,(255,255,255),stroke=1,sc=(200,30,36)); c.fit(105,88,'SORU BANKASI','blk',26,(255,230,90),186); c.text(105,112,'SAYISAL · EŞİT AĞIRLIK','ab',10,(255,255,255)); c.ell(164,168,31,31,(200,30,36)); c.text(164,160,'5000','imp',21,(255,255,255)); c.text(164,177,'SORU','ab',10,(255,255,255)); c.text(16,232,'2007','imp',46,(22,54,128),'lm'); c.text(16,262,'Müfredata uygun, tamamı çözümlü','ab',9,(40,40,40),'lm'); c.text(194,276,'KUZEY IŞIĞI YAYINLARI','ab',8,(22,54,128),'rm')
    c.hw(18,140,'E. K.  12-F','marker',15,(255,255,255),1,.9); c.poly([(178,0),(210,0),(210,38)],(236,234,226)); c.line([(178,0),(210,38)],(60,60,60),1.6,.8,.5); c.scr(40,(230,230,230),(5,40),.5,.45); c.edge(5,.7,(232,228,214)); c.worn(.07); end(c)
    def spine(n,bg,t,f,z,col,pub,tag): c=C(n,bg,len(t)); c.rect(0,0,34,c.h,tag); c.text(17,c.h/2,'2007' if n!='tb2' else '9-10','imp',14,(255,255,255)); c.fit(132,c.h/2,t,f,z,col,170); c.fit(245,c.h/2,pub,'an',9,col,40); c.mul(.9+.2*c.nz(20,2,2,3,1)); X,Y=c.grid(); c.mul((.72+.5*np.sin(np.clip(Y,0,1)*np.pi)**.6).astype(np.float32)); [c.line([(x,0),(x+c.r.uniform(-1,1),c.h)],(240,236,226),.7,.2,.5) for x in (60,110,150,196,228)]; c.edge(3.5,.65,(232,228,214)); end(c)
    spine('tb0',(22,54,128),'ÖSS Soru Bankası','ab',22,(255,230,90),'Kuzey Işığı',(200,30,36)); spine('tb1',(188,36,34),'Matematik 1-2','ab',21,(255,255,255),'Dört İşlem',(30,30,40)); spine('tb2',(28,122,70),'Türkçe','ab',21,(255,250,220),'Pusulam',(230,170,30))
    c=C('pages',(232,224,202),44); g=np.random.default_rng(4).random((c.H//2+1,1)).repeat(2,0)[:c.H].astype(np.float32); c.mul((.80+.24*g).repeat(c.W,1)); c.worn(.10,20); c.mix((90,80,70),np.clip((c.nz(14,5)-.6)*3,0,1)*.4); end(c)
    def mag(n,bg,seed): c=C(n,bg,seed); return c
    def fin(c): c.scr(26,(250,250,250),(8,60),.6,.35); c.line([(c.w*.52,0),(c.w*.47,c.h)],(255,255,255),.9,.4,.4); c.edge(4,.6,(236,232,220)); c.worn(.06); end(c)
    c=mag('mag0',(250,214,40),45); c.fit(85,28,'KAVANOZ','blk',44,(200,24,30),156,stroke=1.4,sc=(20,20,20)); c.text(85,54,'haftalık mizah · 1,5 YTL','ab',8,BK); c.ell(84,140,44,48,(246,196,150),(20,20,20),2.4); c.ell(66,122,14,17,(255,255,255),(20,20,20),2); c.ell(98,120,16,19,(255,255,255),(20,20,20),2); c.ell(70,126,4,4,BK); c.ell(94,124,4,4,BK); c.ell(82,144,15,11,(232,130,100),(20,20,20),2); c.pen([(56,164),(74,176),(96,176),(114,160)],BK,2.6,.3,1); c.poly([(44,108),(50,84),(70,96),(78,76),(92,94),(110,78),(114,98),(130,104)],(50,34,24)); [c.ell(x,y,1.6,1.6,(150,90,60)) for x,y in ((60,152),(112,150),(118,142),(54,146))]; c.ell(132,82,30,15,(255,255,255),(20,20,20),1.6); c.poly([(112,90),(106,104),(122,94)],(255,255,255)); c.text(132,79,'yazılı mı','comic',9,BK); c.text(132,88,'vardı?!','comic',9,BK); c.rect(0,206,170,20,(20,20,20)); c.fit(85,216,'OKUL ÖZEL SAYISI','imp',13,(255,255,255),150); fin(c)
    c=mag('mag1',(26,22,30),46); X,Y=c.grid(); c.mix((170,30,40),np.exp(-((X-.5)/.4)**2-((Y-.62)/.35)**2)*.8); c.fit(85,28,'GÜRÜLTÜ','pho',46,(255,255,255),158); c.text(85,54,'rock · metal · punk    KASIM 2006','ab',7.4,(240,200,60)); 
    for x,z in ((44,.86),(86,1.05),(130,.9)): c.poly([(x-20*z,206),(x-18*z,140),(x-7*z,126),(x+7*z,126),(x+18*z,140),(x+20*z,206)],(12,10,14)); c.ell(x,112,10*z,13*z,(206,164,140)); c.poly([(x-13*z,134),(x-12*z,104),(x-4,94),(x+6,94),(x+13*z,104),(x+13*z,136),(x+8*z,112),(x-7*z,112)],(14,10,12))
    c.line([(60,176),(122,150)],(210,90,30),5); c.poly([(50,186),(56,168),(72,168),(70,184)],(210,90,30)); c.text(12,186,'POSTER','imp',18,(250,220,60),'lm',8); c.text(12,206,'FIRTINA: yeni albüm!','ab',9.5,(255,255,255),'lm'); c.text(12,217,'40 akor · tab · röportaj','ab',7,(230,230,230),'lm'); fin(c)
    c=mag('mag2',(120,196,222),47); c.fit(85,26,'köşeli','tra',50,(250,250,250),150,stroke=1.6,sc=(20,40,90)); c.text(85,54,'karikatür','ab',9,(20,40,90)); [c.rect(10+k%2*77,66+k//2*72,72,66,(252,250,240),0,(20,20,20),1.6) for k in range(4)]
    for k in range(4): x,y=46+k%2*77,110+k//2*72; c.ell(x-12,y-6,9,9,None,(20,20,20),1.6); c.pen([(x-12,y+3),(x-12,y+20)],BK,1.6,.2); c.pen([(x-22,y+10),(x-2,y+7)],BK,1.6,.3); c.ell(x+18,y,7,7,None,(20,20,20),1.6); c.pen([(x+18,y+7),(x+18,y+20)],BK,1.6,.2); c.text(x,y-34,('hocam?','oğlum!','ama...','...')[k],'comic',9,BK); c.line([(x-32,y+20),(x+32,y+20)],BK,1.2)
    fin(c)
    # ------------------------------------------------ phones, players, camera
    c=C('phone',(44,52,74),51); X,Y=c.grid(); c.mul((1.15-.4*np.abs(X-.5)*2).astype(np.float32)); c.rect(13,22,98,100,(24,26,34),16); [c.rect(48+k*6,11,4,3,(12,12,14),1) for k in range(5)]; c.rect(23,36,78,62,(150,176,84),3); g=np.zeros((c.H,c.W),np.float32); x0,y0,x1,y1=[int(q*K) for q in (23,36,101,98)]; g[y0:y1,x0:x1]=1; c.mul(1-g*.10*((np.indices((c.H,c.W))[0]%3==0)|(np.indices((c.H,c.W))[1]%3==0))); LC=(28,40,18); [c.rect(27,62-k*6+20,3+0*k,4,LC) for k in range(5)]; [c.rect(94-0,62-k*6+20,3,4,LC) for k in range(4)]; c.text(62,48,'HAT 34','mono',10,LC); c.text(62,64,'14:20','mono',19,LC); c.text(62,79,'1 yeni mesaj','mono',7.6,LC); c.text(40,91,'Menü','mono',7,LC); c.text(86,91,'Rehber','mono',7,LC); c.poly([(26,39),(56,39),(34,95),(26,95)],(255,255,255),1.5,.16)
    c.text(62,111,'· · ·','ab',8,(160,166,180)); 
    def key(c,x,y,w,h,t,sub='',col=(196,200,206)): c.rect(x-w/2,y-h/2+1.6,w,h,(0,0,0),h*.42,blur=1,alpha=.6); c.rect(x-w/2,y-h/2,w,h,col,h*.42); c.rect(x-w/2+2,y-h/2+1,w-4,h*.35,(255,255,255),h*.17,blur=.6,alpha=.45); c.text(x-(5 if sub else 0),y,t,'ab',9.5,(30,32,44)); sub and c.text(x+7,y+.6,sub,'ar',5.4,(30,32,44))
    key(c,62,134,34,15,'—',col=(120,160,220)); key(c,28,138,24,12,'','',(60,160,90)); key(c,96,138,24,12,'','',(190,60,56)); [key(c,28+k%3*34,164+k//3*25,29,17,'123456789*0#'[k],('','abc','def','ghi','jkl','mno','pqrs','tuv','wxyz','','','')[k]) for k in range(12)]; [c.ell(c.r.uniform(6,118),c.r.uniform(120,262),1.2,.8,(170,176,190)) for _ in range(16)]; c.edge(6,.30,(170,176,190),rough=.8); [c.ell(58+k*5,258,1.2,1.2,(8,8,10)) for k in range(3)]; end(c)
    c=C('flip',(168,176,190),52); X,Y=c.grid(); c.mul((1.12-.35*np.abs(X-.42)*2).astype(np.float32)); c.rect(24,34,68,54,(30,34,46),12); c.rect(24,34,68,54,None,12,(224,228,234),1.8); c.rect(33,44,50,30,(70,96,150),2); c.text(58,55,'14:20','mono',13,(16,22,50)); c.text(58,67,'Per 9 Kas','mono',7,(16,22,50)); c.ell(58,22,7,7,(20,20,26),(224,228,234),1.6); c.ell(56,20,2,2,(140,150,190)); c.text(58,112,'mini','sign',22,(90,98,116)); c.poly([(28,140),(88,134),(84,176),(34,180)],(250,220,60)); star(c,58,157,15,(210,40,60),2.4,1); c.rect(36,196,44,3,(110,118,134),1.5); c.scr(46,(226,230,238),(4,30),.5,.6); c.edge(5,.4,(100,104,116)); end(c)
    c=C('mp3',(206,212,218),53); X,Y=c.grid(); c.mul((1.1-.5*np.abs(Y-.4)).astype(np.float32)); c.rect(26,12,72,34,(20,26,40),3); c.rect(29,15,66,28,(96,140,190),2); c.text(32,23,'07 karisik.mp3','mono',6.2,(10,20,50),'lm'); c.text(32,35,'02:41  128k','mono',7,(10,20,50),'lm'); [c.rect(80+k*3,38-k*2,2,2+k*2,(10,20,50)) for k in range(4)]; c.ell(124,30,18,18,(236,240,244),(120,126,136),1.4); c.ell(124,30,7,7,(196,60,50)); c.text(124,18,'+','ab',7,BK); c.text(124,42,'-','ab',7,BK); c.text(110,30,'«','ab',8,BK); c.text(138,30,'»','ab',8,BK); c.text(60,55,'128 MB','ab',8,(60,66,80)); c.rect(8,20,8,18,(40,40,46),2); c.scr(26,(120,124,132),(4,24),.4,.5); end(c)
    c=C('discman',(176,182,192),54); X,Y=c.grid(); r_=np.hypot(X-.5,Y-.5); c.mul((1.02+.10*np.sin(np.arctan2(Y-.5,X-.5)*2+.6)).astype(np.float32)); [c.ell(104,104,q,q,None,k_,1.2,.3,.6) for q,k_ in ((98,(90,94,104)),(94,(236,240,246)),(66,(90,94,104)),(63,(230,234,240)))]; c.text(104,64,'DİSKO','fut',22,(60,70,110)); c.text(104,82,'portable cd · 40 sn anti-şok','ar',7.4,(70,74,90)); c.rect(66,112,76,36,(40,44,60),18); c.text(104,130,'G·BASS','tre',15,(230,170,50)); c.poly([(140,40),(166,56),(156,72),(130,56)],(230,60,60),.2,1); c.text(148,56,'YENİ','ab',8,(255,255,255),rot=-31); c.scr(70,(236,238,242),(8,50),.5,.5); c.scr(30,(100,104,114),(8,40),.5,.4); c.edge(6,.4,(90,94,104)); end(c)
    def cd(n,t,f,col,ex,seed):
        c=C(n,(200,206,210),seed); X,Y=c.grid(); w=c.w; a=np.arctan2(Y-.5,X-.5); r_=np.hypot(X-.5,Y-.5); hue=np.stack([.5+.5*np.sin(a*2+p) for p in (0,2.1,4.2)],2); A=c.a()*(1+.16*(hue-.5))*(1+.18*np.sin(a*2+.8))[...,None]; c.put(A); c.ell(w/2,w/2,w*.49,w*.49,None,(120,126,134),1.2); c.ell(w/2,w/2,w*.155,w*.155,(226,230,232),(140,146,154),1.2); c.ell(w/2,w/2,w*.062,w*.062,(30,30,34)); z=w/180; f_=f; tw=c.tw(t,f_,24*z); c.hw(w/2-tw/2,w*.24,t,f_,24*z,col,1.2,1); [c.hw(w/2-c.tw(e,'hand',14*z)/2,w*(.72+.10*i),e,'hand',14*z,col,1,1) for i,e in enumerate(ex)]; c.text(w*.80,w*.52,'700MB','ab',7,(110,116,124)); c.text(w*.19,w*.52,'CD-R','ab',8,(110,116,124)); c.scr(26,(240,244,246),(6,40),.4,.5); return end(c)
    cd('cd0','karışık 7','marker',(20,24,40),['(bunu geri ver!)','kasım 06'],61); cd('cd1','MP3 arşiv','comic',(30,40,150),['Fırtına - Kara Kutu','190 şarkı'],62); cd('cd2','ödev YEDEK','marker',(170,24,30),['+ oyun :)'],63)
    c=C('cam_f',(196,199,204),64); c.mul((.94+.12*c.nz(2,1,2,40,.5))); c.text(14,16,'optra','fut',15,(60,64,74),'lm'); c.text(202,118,'5.0 MEGAPİKSEL','ab',7,(80,84,94),'rm'); c.rect(150,10,44,17,(236,238,230),3); c.rect(150,10,44,17,None,3,(120,124,130),1.2); [c.line([(153+k*3,12),(153+k*3,25)],(200,204,200),.7) for k in range(14)]; c.ell(130,18,5,5,(20,20,26),(120,124,130),1); c.ell(114,18,2.6,2.6,(180,60,40)); c.ell(84,72,42,42,(170,173,178),(120,124,130),1.4); c.text(202,106,'3x zoom','tre',9,(80,84,94),'rm'); c.edge(5,.35,(110,112,118)); c.scr(26,(240,240,244),(5,30),.4,.5); end(c)
    c=C('cam_b',(190,193,198),65); c.mul((.94+.12*c.nz(2,1,2,40,.5))); c.rect(12,14,124,94,(24,24,28),4); X,Y=c.grid(); c.rect(18,20,112,80,(120,170,214)); c.poly([(18,74),(130,66),(130,100),(18,100)],(120,120,112)); c.rect(22,40,60,30,(230,214,176)); [c.rect(27+k*14,46,9,10,(60,80,110)) for k in range(4)]; [(c.ell(60+k*20,66,5.4,6.4,(226,180,150)),c.ell(60+k*20,62,6,4.4,(50,34,26)),c.rect(52+k*20,72,16,28,q,4)) for k,q in enumerate(((60,70,110),(160,40,44),(60,60,64)))]; c.text(124,94,'09.11.2006','mono',7,(250,150,40),'rm'); c.text(22,27,'12/36','mono',7,(255,255,255),'lm'); c.poly([(18,20),(60,20),(34,100),(18,100)],(255,255,255),2,.14)
    c.ell(174,58,19,19,(214,216,220),(120,124,130),1.2); c.ell(174,58,8,8,(180,183,188),(120,124,130),1); [c.rect(150+k*22,92,16,9,(214,216,220),4,(120,124,130),.8) for k in range(2)]; [c.text(158+k*22,107,q,'ar',5.6,(70,70,80)) for k,q in enumerate(('MENÜ','SİL'))]; [c.rect(150+k*22,18,18,9,(214,216,220),4,(120,124,130),.8) for k in range(2)]; c.edge(5,.35,(110,112,118)); end(c)
    c=C('watch',(28,30,34),66); c.rect(6,6,88,88,(40,42,48),14); c.rect(14,24,72,46,(160,172,140),4); seg(c,22,49,20,'14:20',(34,38,30)); c.text(50,33,'PE 9-11','mono',8,(34,38,30)); c.text(50,15,'KRONOS','ab',9,(210,212,216)); c.text(50,80,'WATER 30M · ALARM','ab',6,(200,170,60)); c.poly([(16,26),(44,26),(28,68),(16,68)],(255,255,255),1,.20); c.scr(12,(220,224,226),(4,24),.4,.5); end(c)
    def taso(n,bg,rim,f,seed): c=C(n,rim,seed); c.ell(44,44,41,41,bg,(20,20,20),1.4); f(c); c.poly([(0,0),(34,0),(10,88),(0,88)],(255,255,255),6,.22); c.scr(16,(255,255,255),(4,24),.4,.5); end(c)
    taso('taso0',(250,206,50),(210,40,50),lambda c:(c.ell(44,46,24,22,(90,180,90),(20,20,20),2),c.ell(35,38,8,9,(255,255,255),(20,20,20),1.6),c.ell(54,38,8,9,(255,255,255),(20,20,20),1.6),c.ell(37,40,3,3,BK),c.ell(52,40,3,3,BK),c.pen([(30,54),(44,62),(58,54)],BK,2,.2,1),c.text(44,78,'CANAVAR 12','ab',7.6,BK)),71)
    taso('taso1',(90,170,230),(40,60,150),lambda c:(star(c,44,42,26,(255,240,80),3.4,1),c.text(44,76,'YILDIZ 30','ab',7.6,(255,255,255))),72)
    taso('taso2',(230,90,60),(250,220,60),lambda c:(c.rect(24,26,40,32,(220,220,226),6,(20,20,20),2),c.rect(30,34,10,8,(60,220,230)),c.rect(48,34,10,8,(60,220,230)),[c.line([(30+k*6,48),(30+k*6,54)],BK,1.6) for k in range(5)],c.line([(44,26),(44,16)],BK,2),c.ell(44,14,3.4,3.4,(250,60,60)),c.text(44,74,'ROBO-X 07','ab',7.6,(255,255,255))),73)
    taso('taso3',(190,120,210),(240,240,240),lambda c:(c.poly([(24,60),(22,30),(34,40),(54,40),(66,30),(64,60),(44,70)],(250,170,60)),c.ell(36,50,3,4,BK),c.ell(52,50,3,4,BK),c.pen([(40,58),(44,61),(48,58)],BK,1.8,.1,1),c.text(44,78,'KEDİCAN 3','ab',7.4,(255,255,255))),74)
    c=C('kontor',(28,70,170),75); X,Y=c.grid(); c.mix((80,190,240),X*.7); c.ell(150,20,60,60,(255,255,255),blur=16,alpha=.35); c.text(12,22,'ALOMOBİL','tre',22,(255,255,255),'lm'); c.text(12,66,'100','blk',46,(255,220,50),'lm'); c.text(108,76,'KONTÖR','ab',14,(255,255,255),'lm'); c.text(12,100,'hazır kart · tüm hatlar','ab',8,(255,255,255),'lm'); c.rect(138,34,24,30,(250,220,60),3,(20,30,60),1.4); c.rect(142,38,16,12,(150,176,84)); c.scr(30,(240,240,250),(5,40),.5,.5); c.edge(3,.5,(230,232,236)); end(c)
    c=C('kontor2',(226,230,238),76); c.text(10,14,'KONTÖR YÜKLEME','ab',9,(28,70,170),'lm'); c.rect(10,30,150,22,(150,152,158),2); c.poly([(14,30),(150,30),(146,38),(154,44),(140,52),(18,52),(12,44)],(240,238,228),.4,1); c.text(82,41,'4471 0926 3318 05','mono',10.4,(30,30,34)); [c.ell(c.r.uniform(8,168),c.r.uniform(52,62),c.r.uniform(.5,1.6),.7,(130,132,138)) for _ in range(46)]; [c.text(10,66+k*9,t,'ar',7,(70,74,90),'lm') for k,t in enumerate(('1. Gümüş alanı kazıyın','2. *123*şifre# tuşlayın','3. Son kullanma: 31.12.2007'))]; [c.rect(112+k*2.1,86,1.1 if c.r.random()<.6 else .6,18,BK) for k in range(28)]; c.edge(3,.4,(150,150,150)); end(c)
    # ------------------------------------------------ globe: lon -180..180, lat 90..-90
    c=C('globe',(112,168,206),77); w,h=c.w,c.h; M=lambda p:[((lo+180)/360*w,(90-la)/180*h) for lo,la in p]; c.worn(.05,50)
    LAND=[((214,190,120),[(-168,66),(-156,71),(-125,70),(-95,72),(-82,68),(-94,60),(-92,57),(-82,55),(-79,52),(-76,62),(-64,59),(-56,52),(-66,49),(-65,44),(-70,42),(-76,36),(-81,31),(-80,25),(-83,29),(-90,30),(-97,27),(-97,21),(-91,18),(-87,21),(-88,16),(-83,14),(-83,9),(-78,8),(-82,8),(-92,14),(-105,20),(-113,30),(-118,34),(-124,41),(-123,48),(-133,56),(-148,60),(-160,57)]),((170,196,130),[(-78,8),(-72,12),(-62,10),(-51,4),(-35,-6),(-39,-16),(-48,-26),(-57,-36),(-65,-42),(-68,-52),(-74,-50),(-72,-32),(-70,-18),(-80,-5)]),((226,176,120),[(-16,14),(-17,21),(-10,30),(-6,35),(10,37),(20,32),(32,31),(37,22),(43,12),(51,12),(42,-1),(40,-12),(35,-22),(28,-33),(18,-34),(12,-18),(9,-1),(8,5),(-7,5)]),((196,160,176),[(-9,37),(-9,43),(-1,44),(-4,48),(3,51),(8,54),(11,57),(5,60),(12,66),(24,71),(40,67),(60,69),(75,73),(105,78),(140,73),(178,69),(178,64),(162,60),(156,52),(155,59),(140,59),(136,54),(140,48),(130,42),(129,35),(126,38),(121,39),(122,31),(116,23),(108,21),(109,12),(104,9),(100,13),(103,2),(98,10),(94,18),(88,22),(80,14),(77,8),(73,18),(67,25),(57,26),(50,30),(56,25),(59,22),(52,16),(43,13),(35,28),(36,36),(27,37),(27,41),(22,37),(19,42),(13,45),(18,40),(16,38),(9,44),(3,43),(-2,37)]),((230,170,110),[(114,-22),(122,-17),(130,-12),(136,-12),(141,-17),(142,-11),(153,-26),(150,-37),(140,-38),(131,-31),(116,-35)]),((240,240,240),[(-73,78),(-60,82),(-30,83),(-20,76),(-24,69),(-42,60),(-52,66)]),((206,190,120),[(95,5),(106,-6),(114,-8),(106,0)]),((206,190,120),[(109,1),(117,7),(118,0),(114,-4),(110,-2)]),((206,190,120),[(131,-1),(141,-3),(150,-9),(138,-8)]),((220,150,120),[(131,33),(136,35),(141,41),(145,44),(140,36)]),((220,150,120),[(-5,50),(1,51),(-2,57),(-6,58)]),((226,176,120),[(44,-16),(50,-15),(47,-25),(44,-24)]),((246,246,246),[(-180,-90),(-180,-74),(-120,-73),(-62,-66),(-50,-76),(0,-70),(60,-67),(120,-66),(180,-74),(180,-90)])]
    for k,p in LAND: q=M(p); c.poly(q,k); c.line(q+q[:1],(110,90,70),.9,.2,.8)
    c.poly(M([(27,41),(36,42),(43,41),(44,37),(36,36),(28,37)]),(210,60,60)); [c.line([(k*w/12,0),(k*w/12,h)],(70,110,150),.5,0,.5) for k in range(13)]; [c.line([(0,k*h/6),(w,k*h/6)],(70,110,150),.5,0,.5) for k in range(7)]; c.line([(0,h/2),(w,h/2)],(190,50,50),.9,0,.7); [c.text(x,y,t,'ab',z,(50,60,90)) for x,y,t,z in ((64,102,'BÜYÜK OKYANUS',7.5),(168,84,'ATLAS',7),(170,92,'OKYANUSU',6),(300,122,'HİNT OKYANUSU',6.4),(288,52,'ASYA',10),(232,82,'AFRİKA',8),(100,54,'K. AMERİKA',7),(140,110,'G. AMERİKA',6.4),(370,134,'AVUSTRALYA',6))]; c.mix((150,110,60),np.clip((c.nz(30,6)-.55)*2,0,1)*.2); end(c)
    # ------------------------------------------------ marble of the fountain
    c=C('marble',(214,213,207),81); [c.mix(k_,np.clip(1-np.abs(c.nz(q,s_,4)-.5)*t,0,1)*al) for k_,q,s_,t,al in (((150,152,156),60,1,20,.38),((172,170,164),24,2,16,.32),((136,138,144),90,3,40,.42))]; X,Y=c.grid(); c.mix((150,108,62),np.exp(-((X-.5)/.02)**2)*np.clip(Y*1.4-.1,0,1)*.4)
    for q in (.2,.5,.8): c.mix((158,122,76),np.exp(-((X-q-.01*np.sin(Y*20))/.022)**2)*np.clip(Y*1.3,0,1)*.42*(.5+.5*c.nz(12,int(q*7))))
    for x,y,z in ((4,216,20),(296,60,16),(120,220,22),(236,2,15),(2,90,12)): q=[(x+z*math.cos(a)*c.r.uniform(.6,1.2),y+z*.7*math.sin(a)*c.r.uniform(.6,1.2)) for a in [k*.5 for k in range(12)]]; c.poly([(a,b+1.5) for a,b in q],(250,250,246),.3); c.poly(q,(176,172,160),.2); c.poly([(x+(a-x)*.7,y+(b-y)*.7+1) for a,b in q],(192,188,176),.8)
    c.edge(8,.35,(110,104,90)); c.hw(24,190,'8-C','comic',13,(90,96,120),1,.55); end(c)
    c=C('musluk',(36,64,124),82); c.rect(3,3,144,38,None,3,(236,238,240),1); c.fit(75,16,'SU HAYATTIR','ab',14,(255,255,255),120); c.fit(75,32,'Musluğu açık bırakmayınız.','ar',9,(230,236,250),130); c.scr(20,(170,180,210),(4,30),.4,.5); c.edge(4,.4,(150,110,70)); end(c)
    # the cat's coat: twelve stripes from left to right, paler upwards
    c=C('fur',(150,116,78),84); X,Y=c.grid(); q=.5+.5*np.sin(X*12*2*np.pi+2.6*(c.nz(26,1,3)-.5)*2+1.4*(c.nz(6,2,2,1,.6)-.5)*2); c.mix((74,54,38),ss2(.45,1.0,q)*.86*(.6+.4*c.nz(20,8))*(1-ss2(.35,.75,1-Y))); c.mix((190,158,116),ss2(.70,1,1-q)*.28*(1-ss2(.25,.6,1-Y))); c.mix((236,220,192),ss2(.30,.85,1-Y)); c.mul(.80+.40*c.nz(1.6,5,2,2.6,.6)); c.mul(.88+.24*c.nz(12,7,3)); c.mix((226,196,150),ss2(.62,1,c.nz(1.3,6,1,3,.6))*.28); c.mix((232,216,190),ss2(.45,.85,1-Y)*.55); end(c)
    # ------------------------------------------------ canteen
    c=C('fridge',(196,24,36),82); X,Y=c.grid(); c.mix((255,240,220),np.exp(-((Y-.45)/.5)**2)*.18); c.text(150,38,'FIŞFIŞ','tre',54,(255,255,255),stroke=1.6,sc=(120,8,20)); [c.ell(x,y,z,z,None,(255,255,255),1.4,alpha=.8) for x,y,z in ((28,50,11),(46,28,7),(22,22,5),(272,24,10),(256,52,7),(282,54,5))]; c.text(150,68,'buz gibi gazoz','brush',13,(255,230,120)); end(c)
    for i,(t,f,bg,fg,b2) in enumerate((('FIŞFIŞ','tre',(200,24,36),(255,255,255),(255,220,60)),('Zıpzıp','comic',(250,140,20),(255,255,255),(40,120,40)),('limonix','brush',(250,220,40),(20,110,50),(255,255,255)),('BUZKAYA','imp',(60,140,210),(255,255,255),(220,240,255)),('ayran','tra',(250,250,250),(30,70,160),(30,70,160)),('vişnem','brush',(120,16,50),(255,230,220),(240,90,120)))): c=C('lab%d'%i,bg,83+i); c.rect(0,0,96,8,b2); c.rect(0,56,96,8,b2); c.fit(48,32,t,f,25,fg,84); X,Y=c.grid(); end(c)
    c=C('toaster',(24,24,26),90); c.rect(2,2,146,40,None,3,(200,196,186),1.4); c.text(75,17,'DEMİR USTA','rock',18,(226,196,110)); c.text(75,33,'tost makinesi · 220V 3000W','ar',7,(210,210,206)); c.scr(20,(120,120,120),(4,30),.4,.5); c.edge(6,.4,(110,70,30)); end(c)
    PK=(('ÇITIRIK','blk',(230,160,20),(200,30,30),'patates cipsi'),('Patlangaç','tre',(40,120,190),(250,220,60),'mısır çerezi'),('DEVMİS','imp',(190,40,120),(255,255,255),'peynirli'),('Gofretto','brush',(90,46,24),(255,220,150),'fındıklı gofret'),('Zıpkek','comic',(250,224,190),(150,60,20),'kakaolu'),('ÜÇKAT','blk',(200,24,30),(255,255,255),'çikolatalı'),('BİSKO','rock',(40,110,60),(255,240,200),'pötibör'),('Tuzlutop','marker',(120,190,60),(30,60,20),'susamlı çubuk'))
    for i,(t,f,bg,fg,sb) in enumerate(PK):
        c=C('pk%d'%i,bg,91+i); X,Y=c.grid(); c.ell(48,64,54,38,fg,alpha=.24,blur=7); c.fit(48,38,t,f,26,fg,86,rot=8 if i%2 else 0,stroke=1 if i in (0,1,2) else 0,sc=(20,20,60)); c.text(48,58,sb,'ab',8,fg)
        if i in (0,1,2,7): [c.ell(26+k*11+c.r.uniform(-4,4),88+c.r.uniform(-9,9),11,8,(250,206,90),(190,120,30),1.2) for k in range(5)]
        elif i in (3,5): [(c.rect(16+k*4,76+k*8,58,9,(226,176,100),1.5,(120,70,30),1)) for k in range(3)]
        else: [c.ell(30+k*18,90-(k%2)*7,13,12,(170,100,50),(90,50,20),1.4) for k in range(3)]
        c.text(48,118,('YENİ!','bol taso!','','','','','','')[i],'ab',10,(255,255,255)); [(c.rect(0,y,96,5,(222,224,228)),[c.line([(x,y),(x,y+5)],(140,144,150),.7) for x in range(0,96,3)]) for y in (0,125)]; g=c.nz(18,3,3,.6,1.6); c.mul((.80+.42*g).astype(np.float32)); c.poly([(12,6),(24,6),(18,124),(8,124)],(255,255,255),3,.35); end(c)
    c=C('gum',(250,110,170),99); c.fit(75,24,'SAKIZCAN','tre',26,(255,255,255),136,stroke=1.2,sc=(150,20,80)); c.text(75,46,'tutti frutti · 5 YKr','comic',10,(120,10,60)); c.ell(16,46,9,9,(255,220,60)); c.ell(134,46,9,9,(90,200,230)); end(c)
    c=C('rack',(236,40,44),100); c.fit(110,28,'AFİYET OLSUN','tre',28,(255,240,120),196,stroke=1,sc=(110,10,16)); end(c)
    # ------------------------------------------------ card telephone
    c=C('pay',(38,82,164),101); X,Y=c.grid(); c.mul(.92+.16*c.nz(40,1)); c.rect(8,8,174,234,(48,96,184),6); c.rect(60,16,120,38,(18,24,34),3); c.rect(66,22,108,26,(140,166,84),2); c.text(120,31,'KARTINIZI TAKINIZ','mono',8,(26,40,16)); c.text(120,42,'-- kontör','mono',7,(26,40,16)); [c.rect(66+k%3*30,64+k//3*25,25,20,(196,200,204),3,(90,94,100),1.4) for k in range(12)]; [c.text(78.5+k%3*30,74+k//3*25,'123456789*0#'[k],'ab',13,(24,26,34)) for k in range(12)]; c.rect(158,66,20,92,(240,130,30),4); c.rect(166,72,4,64,(16,16,18)); c.text(168,148,'KART','ab',6.4,(255,255,255)); c.poly([(162,142),(174,142),(168,136)],(255,255,255)); c.rect(60,172,118,40,(238,238,232),2)
    [c.text(66,180+k*10,t,'ar',7.6,(30,30,40),'lm') for k,t in enumerate(('Polis 155   İtfaiye 110','Acil 112   Bilinmeyen 118','Kart: büfe ve kantinden'))]; c.text(118,228,'KONUŞ','fut',17,(255,150,40)); c.hw(16,196,'Ali','marker',15,(20,20,24),1.4); heart(c,30,216,12,(20,20,24),1.4); c.scr(60,(196,206,226),(5,40),.5,.5); c.poly([(12,96),(44,92),(46,126),(14,130)],(240,236,200),.3,.9); c.text(29,111,'ŞOK!','imp',12,RD,rot=-4); c.edge(7,.35,(24,40,80)); end(c)
    c=C('paysign',(240,122,24),102); c.rect(0,0,64,64,(38,82,164)); c.poly([(16,20),(26,16),(30,26),(25,30),(36,42),(41,38),(50,46),(42,54),(28,46),(16,32)],(255,255,255)); c.text(74,26,'KONUŞ','fut',33,(255,255,255),'lm'); c.text(76,50,'kartlı telefon','ab',13,(38,60,120),'lm'); c.edge(4,.35,(90,50,20)); end(c)
    # ------------------------------------------------ trophies
    c=C('photo',(150,150,148),103); X,Y=c.grid(); c.mul((1.25-.6*Y).astype(np.float32)); c.rect(0,96,220,54,(96,96,94)); c.rect(10,14,200,70,(176,176,172)); [c.rect(18+k*28,24,18,24,(96,98,100)) for k in range(7)]
    for r_,(y,n,x0,dx) in enumerate(((62,6,34,30),(92,5,50,30))):
        for k in range(n):
            x=x0+k*dx; g=210 if r_ else 60; c.ell(x,y-11,6.4,8,(186,186,182)); c.ell(x,y-15,6.8,5.4,(40,40,40)); c.rect(x-10,y-3,20,30,(g,g,g),5); (r_==0) and c.rect(x-1.5,y-3,3,24,(210,210,210)); r_ and (c.rect(x-11,y+20,22,9,(60,60,60),4),c.text(x,y+9,str(k+7),'ab',9,(40,40,40)))
    c.ell(110,124,8,8,(214,214,210),(40,40,40),1.4); c.poly([(110,120),(114,123),(112,128),(108,128),(106,123)],(40,40,40)); c.text(110,140,'1987 · İLÇE BİRİNCİSİ','type',8,(230,230,226)); c.mul(.9+.2*c.nz(1,3,1)); c.mix((210,190,150),np.full((c.H,c.W),.16)); c.rect(0,0,220,150,None,0,(236,232,220),5); c.pen([(160,4),(176,60),(170,148)],(240,238,230),.8,.8,.7); end(c)
    for i,(bg,fg,t) in enumerate((((150,24,40),(250,210,80),'1987'),((24,60,130),(255,255,255),'2003'))): c=C('penn%d'%i,bg,104+i); c.rect(0,0,84,9,fg); c.text(42,28,'GOP','blk',22,fg); c.text(42,46,'ANADOLU','an',11,fg); c.text(42,62,t,'imp',18,fg); star(c,42,82,9,fg,2,1); c.weave(.12); end(c)
    c=C('plaque',(196,158,76),106); c.mul(.86+.28*c.nz(3,1,2,20,.6)); c.text(75,16,'VOLEYBOL','goth',14,(50,34,10)); c.text(75,32,'LİSELERARASI 3.LÜK 2004','ab',7,(50,34,10)); c.edge(4,.5,(80,56,20)); end(c)
    # ------------------------------------------------ street
    c=C('plate',(244,244,240),111); c.rect(0,0,22,44,(24,60,160)); c.text(11,32,'TR','ab',12,(255,255,255)); c.fit(101,23,'34 GOP 06','din',42,(14,14,16),146); c.rect(0,0,180,44,None,3,(20,20,22),2); c.mix((130,110,84),np.clip((c.nz(16,2)-.45)*2,0,1)*.4); end(c)
    c=C('taksi',(255,206,40),112); c.text(90,28,'TAKSİ','blk',42,(16,16,18)); c.ell(90,27,90,30,(255,246,190),blur=9,alpha=.22); c.edge(3,.5,(60,44,0),rough=0); end(c)
    c=C('check',(20,20,22),113); [c.rect(k*10,(k%2)*10,10,10,(244,240,226)) for k in range(16)]; end(c)
    c=C('grille',(30,30,33),114); [c.rect(3,6+k*8.6,244,3.6,(92,94,98)) for k in range(7)]; [c.rect(3,6+k*8.6,244,1,(170,172,176)) for k in range(7)]; c.rect(0,0,250,64,None,3,(190,192,196),2.6); c.ell(125,32,12,9,(150,152,158),(210,212,216),1.4); c.edge(8,.5,(10,10,12)); end(c)
    c=C('route',(250,246,230),115); c.rect(0,0,300,62,None,0,(180,24,30),4); c.fit(150,24,'TAKSİM - KARAKÖY','blk',30,(180,24,30),276); c.text(150,49,'dolmuş · beklemez','ab',11,(24,50,120)); c.edge(5,.25,(150,120,60)); end(c)
    c=C('ogr',(250,220,50),116); c.text(55,14,'ÜCRET TARİFESİ','ab',10,BK); [(c.text(8,32+k*17,a,'ab',11,BK,'lm'),c.text(102,32+k*17,b,'ab',11,RD,'rm')) for k,(a,b) in enumerate((('Tam','1,25'),('Öğrenci','0,90'),('Kısa','0,75')))]; c.edge(4,.4,(140,110,30)); end(c)
    c=C('masal',(120,16,24),117); c.fit(100,24,'Maşallah','snell',42,(255,226,120),180); c.rect(3,3,194,40,None,4,(255,226,120),1.4); end(c)
    def neon(c,x,y,t,f,z,col,w,**k):
        lt=tuple(min(255,v+110) for v in col); c.fit(x,y,t,f,z,col,w,blur=7,alpha=.9,**k); c.fit(x,y,t,f,z,col,w,blur=3,alpha=.9,**k); c.fit(x,y,t,f,z,lt,w,**k); return c
    c=C('netcafe',(16,40,120),121); X,Y=c.grid(); c.mix((60,140,250),np.exp(-((X-.5)/.46)**4-((Y-.5)/.55)**4)*.75); [c.line([(0,k*19),(660,k*19)],(120,190,255),.8,0,.18) for k in range(12)]; [c.line([(k*22,0),(k*22,206)],(120,190,255),.8,0,.18) for k in range(31)]
    c.fit(330,72,'İNTERNET CAFE','blk',84,(255,230,60),556,stroke=2.6,sc=(16,30,90)); c.text(330,150,'saati 1 YTL','tre',50,(255,255,255),stroke=1.6,sc=(16,30,90)); c.ell(62,150,38,38,(80,200,120),(255,255,255),3); c.poly([(40,136),(58,126),(66,140),(56,158),(44,152)],(240,220,130)); c.poly([(70,150),(90,144),(88,166),(74,172)],(240,220,130)); c.ell(62,150,58,16,None,(255,90,60),4); c.rect(556,112,74,56,(228,228,220),4,(60,60,70),2.4); c.rect(564,119,58,42,(30,60,170)); c.text(593,140,'www','ab',20,(255,255,255)); c.rect(574,170,38,9,(210,210,204)); c.fit(330,191,'oyun · chat · çıktı alınır · CD yazılır','ab',16,(214,232,255),420)
    c.mix((10,20,60),np.clip((c.nz(60,4)-.6)*3,0,1)*.25); c.edge(12,.55,(6,10,40),rough=.1); end(c)
    c=C('kaset',(30,10,34),122); X,Y=c.grid(); c.mix((150,20,90),np.exp(-((X-.5)/.5)**2-((Y-.5)/.5)**2)*.7); neon(c,214,58,'KASET · CD','pho',76,(255,70,150),372); neon(c,236,122,'plak alınır satılır','brush',30,(80,220,255),240); c.rect(24,100,70,42,None,5,(255,210,80),3); [c.ell(44+k*30,120,8,8,None,(255,210,80),2.6) for k in range(2)]; c.line([(36,140),(42,132),(76,132),(82,140)],(255,210,80),2.4); c.edge(7,.6,(8,2,10),rough=.1); end(c)
    c=C('atari',(8,12,26),123); X,Y=c.grid(); c.mix((20,60,60),np.exp(-((X-.5)/.5)**2-((Y-.5)/.5)**2)*.8); neon(c,210,52,'ATARİ SALONU','blk',56,(70,255,110),386); I=["00100000100","00010001000","00111111100","01101110110","11111111111","10111111101","10100000101","00011011000"]
    for ox,col in ((30,(255,80,80)),(108,(255,220,70)),(270,(90,200,255)),(348,(255,110,230))): [c.rect(ox+a*4,100+b*4,4,4,col) for b,l in enumerate(I) for a,q in enumerate(l) if q=='1']
    c.text(210,116,'jeton','mono',20,(255,255,255)); c.text(210,136,'25 YKr','mono',14,(255,255,255)); c.edge(7,.6,(2,4,10),rough=.1); end(c)
    c=C('aircon',(214,212,202),124); c.worn(.05,40); cx,cy=98,95; c.ell(cx,cy,80,80,(34,35,37)); 
    for k in range(5): a=k*1.2566+.3; c.poly([(cx+14*math.cos(a),cy+14*math.sin(a)),(cx+70*math.cos(a+.1),cy+70*math.sin(a+.1)),(cx+72*math.cos(a+.75),cy+72*math.sin(a+.75)),(cx+18*math.cos(a+1.0),cy+18*math.sin(a+1.0))],(84,86,90),.6)
    [c.ell(cx,cy,q,q,None,(196,195,186),1.5) for q in range(14,82,7)]; [c.line([(cx+10*math.cos(k*.3927),cy+10*math.sin(k*.3927)),(cx+80*math.cos(k*.3927),cy+80*math.sin(k*.3927))],(196,195,186),1.5) for k in range(16)]; c.ell(cx,cy,12,12,(214,212,202),(120,118,110),1.2); c.ell(cx,cy,82,82,None,(150,148,140),2.4); c.line([(196,0),(196,190)],(130,128,120),1.4,.3,.8); c.text(238,24,'esinti','tre',18,(40,80,150)); [c.rect(210,120+k*8,56,2.4,(110,108,100)) for k in range(6)]; c.rect(212,54,50,34,(236,234,226),0,(150,148,140),.8); [c.line([(216,61+k*6),(216+c.r.uniform(26,42),61+k*6)],(90,90,90),1) for k in range(4)]
    X,Y=c.grid(); c.mix((122,84,50),np.clip((c.nz(10,7,3,.6,4)-.5)*3,0,1)*np.clip((Y-.45)*2,0,1)*.6); [c.line([(x,y),(x+c.r.uniform(-2,2),y+l)],(130,80,40),2,1,.45) for x,y,l in ((20,170,20),(204,96,40),(262,96,60),(150,176,14))]; c.edge(6,.4,(110,92,66)); end(c)
    c=C('kestane',(140,22,28),125); c.rect(4,4,292,68,None,5,(240,200,90),2.4); c.fit(150,32,'KESTANE KEBAP','rock',34,(255,232,170),270); c.text(150,60,'100 gr  2 YTL','ab',15,(255,255,255)); c.edge(5,.4,(50,10,10)); end(c)
    # ------------------------------------------------ put it together, edges stretched outwards so that small mip levels stay clean
    A=np.zeros((S,S,3),np.uint8)+90
    for n,(x,y,w,h) in POS.items(): A[y-PAD:y+h+PAD,x-PAD:x+w+PAD]=np.pad(np.asarray(out[n]),((PAD,PAD),(PAD,PAD),(0,0)),mode='edge')
    im=Image.fromarray(A); p=R+'/assets/textures/atlas2006.jpg'; im.save(p,quality=88,subsampling=0,optimize=True); print('atlas',os.path.getsize(p)//1024,'KB, used',round(sum(w*h for w,h in CELLS.values())/S/S,3)); 
    if len(sys.argv)>1: im.save(sys.argv[1])
