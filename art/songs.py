"""The second version's music: an original electro track with a robot voice, one song each for the bands on the posters, the evening walk, and new effects.
usage: <python with numpy, scipy, soundfile> art/songs.py [names]   (art/words/*.wav are Piper recordings of the robot's words)"""
import os,sys
_s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'audio.py')).read(); exec(_s.split("\nC,D,E,F,G,A,B=")[0]); from scipy.signal import resample_poly,lfilter
exec("def fx("+_s.split("def fx(")[1].split("fx('ding'")[0]); ONLY=sys.argv[1:]; W_=os.path.dirname(os.path.abspath(__file__))+'/words/'
def want(n): return not ONLY or n in ONLY
def saw(f,t,h=40): p=2*np.pi*np.cumsum(np.broadcast_to(f,t.shape))/SR; mx=max(1,int(min(h,9000/np.max(f)))); return sum(np.sin(p*k)/k for k in range(1,mx+1))*.6
def env(t,a,d,s,r,l): return np.interp(t,[0,a,a+d,max(a+d+.001,l-r),l],[0,1,s,s,0])
def ks(m,d,b=.5,dec=.996,pk=.13):
    """plucked string (Karplus-Strong)"""
    f=hz(m); n=int(SR*d); N=SR/f-.5; L_=int(N); x=np.zeros(n); e=rng.uniform(-1,1,L_); e=lp(np.tile(e,3),6000)[L_:2*L_]; q=max(1,int(L_*pk)); e=e-np.roll(e,q); x[:min(L_,n)]=e[:n]; a=np.zeros(L_+2); a[0]=1; a[L_]=-dec*(1-b*.5); a[L_+1]=-dec*b*.5; return lfilter([1],a,x)*ed(n,.001,.06)
def amp(x,g=8,cab=4200): y=np.tanh(x*g+.15)-.15; y=np.tanh(y*1.6); return lp(hp(y,90),cab,3)
def chord(ms,d,g=9,mute=False): t=sum(ks(m+q,d,.35,.93 if mute else .9975) for m in ms for q in(0,.06)); return amp(t/len(ms),g)
def kick2(): t=ax(.30); return np.tanh(2.2*np.sin(2*np.pi*(46*t+5.5*(1-np.exp(-t*42))))*np.exp(-9*t))+.25*hp(rng.uniform(-1,1,len(t)),2000)*np.exp(-300*t)
def snare(): t=ax(.24); return .6*np.sin(2*np.pi*(190*t+2*(1-np.exp(-t*50))))*np.exp(-22*t)+bp(rng.uniform(-1,1,len(t)),900,8500)*np.exp(-17*t)
def clap(): t=ax(.26); x=bp(rng.uniform(-1,1,len(t)),900,4200); return x*sum(np.exp(-90*np.abs(t-o))*(t>=o-.001) for o in(0,.011,.022))+x*np.exp(-20*t)*(t>.03)*.7
def hat(o=False): t=ax(.22 if o else .05); return hp(rng.uniform(-1,1,len(t)),7500)*np.exp(-(14 if o else 80)*t)
def crash(): t=ax(1.8); return hp(rng.uniform(-1,1,len(t)),4500)*np.exp(-2.6*t)
def tom(f): t=ax(.32); return np.sin(2*np.pi*(f*t+1.4*(1-np.exp(-t*26))))*np.exp(-10*t)
def robot(word,m,d):
    """a voice squeezed through the synth: sixteen bands of a saw follow the loudness of the word"""
    v,r=sf.read(W_+word+'.wav'); v=v if v.ndim==1 else v[:,0]; v=resample_poly(v,SR,r); v=np.interp(np.linspace(0,len(v)-1,int(SR*d)),np.arange(len(v)),v) if len(v)>SR*d else v; t=np.arange(len(v))/SR; c=saw(hz(m),t)+saw(hz(m+7)*1.003,t)*.5+saw(hz(m-12)*.998,t)*.7+.10*rng.normal(0,1,len(t)); o=np.zeros(len(v)); ed_=np.geomspace(110,7600,19)
    for a,b in zip(ed_,ed_[1:]): e=lp(np.abs(bp(v,a,b)),38); o+=bp(c,a,b)*e
    return o/np.abs(o).max()*ed(len(o),.004,.04)
def put(name,T,peak,loop=True,room=.5,bright=6000): T.out(name,peak,loop,room,bright)
# ------------------------------------------------- the dance: 126 beats a minute, 26 bars
if want('dance'):
    bt=60/126; bars=26; T=Track(bars*4*bt+1.2); st=bt/4
    # the riff: E minor, sixteen steps, twice different
    RF=[[28,0,28,40,0,28,31,0,33,0,33,31,0,28,0,26],[28,0,28,40,0,28,31,0,35,0,33,31,0,26,28,0]]; RG=[[24,0,24,36,0,24,28,0,31,0,31,28,0,24,0,26],[26,0,26,38,0,26,30,0,33,0,30,26,0,26,30,31]]
    def lead(m,d,br):
        t=ax(d); f=hz(m+12)*(1+.03*np.exp(-t*60)); x=saw(f,t)+.8*saw(f*1.006,t)+.7*np.sign(np.sin(2*np.pi*np.cumsum(f*.5)/SR)); n=len(x)//4; y=np.concatenate([lp(x,c,2)[i*n:(i+1)*n if i<3 else None] for i,c in enumerate(np.geomspace(br,br*.35,4))]); return np.tanh(y*1.3)*env(t,.002,.05,.75,.02,d)
    for b in range(bars):
        t0=b*4*bt; full=b>=4 and b not in(12,13,24,25); br=700+3300*min(1,b/8) if b<12 else (900+700*(b-12) if b<14 else 4600); rf=(RF if (b//4)%2==0 or b<4 else RG)[b%2]
        if b<24:
            for k,m in enumerate(rf):
                if m: T.put(t0+k*st,lead(m,st*(1.7 if rf[(k+1)%16]==0 else .95),br),.30,0,.06); (full and T.put(t0+k*st,np.sin(2*np.pi*hz(m)*ax(st*.95))*ed(int(SR*st*.95),.004,.02),.34,0,.0))
        for k in range(4):
            if b not in(12,13,25): T.put(t0+k*bt,kick2(),.80,0,.02)
            if full and k%2: T.put(t0+k*bt,clap(),.42,.05,.25)
            if b>=2 and b<24: T.put(t0+k*bt+bt/2,hat(True),.17,.2,.1); [T.put(t0+k*bt+q*st,hat(),.10,-.2,.05) for q in(1,3)] if full else None
        if b in(4,8,14,20): T.put(t0,crash(),.22,.2,.4)
        if b in(3,13): x=ax(4*bt); T.put(t0,bp(rng.uniform(-1,1,len(x)),700,7000)*(x/x[-1])**2.5,.22,0,.3); [T.put(t0+2*bt+q*st,snare(),.10+.035*q,0,.2) for q in range(8)]
        if b>=14 and b<24: [T.put(t0+k*st*2,np.tanh(3*saw(hz([64,67,71,76,74,71,67,66][k]),ax(st*1.5)))*np.exp(-9*ax(st*1.5)),.055,.5*(-1)**k,.5) for k in range(8)]
    words=['dok','calkala','karistir','ic']
    for b in list(range(4,12))+list(range(12,24)):
        w=words[(b//1)%4]; T.put(b*4*bt+(0 if b%4<3 else 0),robot(w,52 if b%4!=3 else 47,1.15),.42 if b not in(12,13) else .55,0,.22)
        if b>=16 and b%4==3: [T.put(b*4*bt+(2+q*.5)*bt,robot('ic',52+[0,3,7,12][q],.4),.34,(-1)**q*.4,.2) for q in range(4)]
    T.put(24*4*bt,robot('iksir',40,1.7),.7,0,.6); T.put(25*4*bt,kick2(),.9); T.put(25*4*bt,crash(),.3,0,.5); T.put(25*4*bt,lead(28,1.4,2500),.4,0,.4); put('dance',T,.86,False,.7)
# ------------------------------------------------- KUTUP ISIGI: galloping space rock
if want('band0'):
    bt=60/138; T=Track(32*bt); R_=[(40,(64,67,71,76)),(36,(60,64,67,72)),(43,(62,67,71,74)),(38,(62,66,69,74))]
    for b in range(8):
        r,ch=R_[b//2]; t0=b*4*bt
        for k in range(16): t=ax(bt/4*1.4); n=ch[[0,1,2,3,2,1,2,3][k%8]]+(12 if b>=4 else 0); T.put(t0+k*bt/4,lp(saw(hz(n),t),900+600*b)*np.exp(-8*t),.13,.55*np.sin(k*.8),.5)
        for k in range(4): [T.put(t0+k*bt+o*bt,np.tanh(3*lp(saw(hz(r-12),ax(bt*.24)),700))*ed(int(SR*bt*.24),.003,.03),.30,0,.04) for o in(0,.5,.75)]
        T.put(t0,chord((r,r+7,r+12),4*bt,10),.20,-.5,.2); T.put(t0,chord((r,r+7,r+12),4*bt,11),.20,.5,.2); [T.put(t0+k*bt,kick2(),.55) for k in(0,1,2,2.75)]; [T.put(t0+k*bt,snare(),.42,.05,.25) for k in(1,3)]; [T.put(t0+k*bt/2,hat(),.12,-.3) for k in range(8)]
        t=ax(bt*3.8); n=[76,79,72,74,71,74,78,74][b]; v=hz(n)*(1+.012*np.clip(t*2-.3,0,1)*np.sin(2*np.pi*5.6*t)); T.put(t0,lp(saw(v,t,14),2600)*env(t,.09,.2,.8,.3,bt*3.8),.15,.1,.9)
    T.put(0,crash(),.2,.3,.4); T.put(16*bt,crash(),.2,-.3,.4); put('band0',T,.78,True,1.3)
# ------------------------------------------------- uykusuz sehir: slow, clean, a little sad
if want('band1'):
    bt=60/84; T=Track(24*bt); CH=[(45,57,60,64,71),(41,57,60,65,67),(36,55,60,64,71),(40,56,59,64,66),(45,57,60,64,69),(38,57,60,65,69)]
    for b,c in enumerate(CH):
        t0=b*4*bt; [T.put(t0+k*bt/2,lp(ks(c[[0,2,3,4,3,2,1,3][k]]+(0 if k else 0),2.2,.4,.998),3600),.30,-.25+.1*(k%4),.5) for k in range(8)]; T.put(t0,bass(c[0]-12,3.6*bt),.42,0,.1); T.put(t0,pad(c[2]+12,3.4*bt),.07,.4,.6); T.put(t0,pad(c[3]+12,3.4*bt),.07,-.4,.6)
        T.put(t0,kick2(),.35); T.put(t0+2.5*bt,kick2(),.28); [T.put(t0+k*bt,lp(snare(),3800),.22,.1,.4) for k in(1,3)]; [T.put(t0+k*bt/2,hat(),.055,.3) for k in range(8)]
        t=ax(3.2*bt); T.put(t0+.5*bt,np.sin(2*np.pi*np.cumsum(hz([76,72,71,68,69,65][b])*(1+.006*np.sin(2*np.pi*4.6*t)))/SR)*env(t,.3,.3,.7,.8,3.2*bt)*(1+.25*np.sin(2*np.pi*5*t)),.13,0,1.1)
    put('band1',T,.7,True,2.0,4200)
# ------------------------------------------------- PASLI MAKAS: heavy
if want('band2'):
    bt=60/112; T=Track(32*bt); RI=[(40,1,0),(40,.5,1),(43,.5,0),(45,1,0),(46,.5,0),(45,.5,0)]; R2=[(36,1.5,0),(38,.5,0),(40,2,0)]
    for b in range(8):
        t0=b*4*bt; q=0
        for m,d,mu in(RI if b%4!=3 else R2): [T.put(t0+q*bt,chord((m-12,m-5,m),d*bt*.96,15,bool(mu)),.32,p,.12) for p in(-.6,.6)]; T.put(t0+q*bt,np.tanh(4*lp(saw(hz(m-12),ax(d*bt*.9)),500))*ed(int(SR*d*bt*.9),.004,.03),.28,0,.03); q+=d
        [T.put(t0+k*bt,kick2(),.62) for k in((0,.5,1.5,2,2.5) if b%2 else(0,.75,2,2.75))]; [T.put(t0+k*bt,snare(),.50,.05,.22) for k in(1,3)]; [T.put(t0+k*bt,hat(True),.13,.3,.1) for k in range(4)]
        if b==7: [T.put(t0+(2+k*.25)*bt,tom(170-18*k),.4,(k-4)/6,.2) for k in range(8)]
    T.put(0,crash(),.24,.3,.3); T.put(16*bt,crash(),.24,-.3,.3); put('band2',T,.82,True,.6)
# ------------------------------------------------- the evening walk
if want('evening'):
    bt=60/80; T=Track(64*bt); CH=[(48,60,64,67,71),(45,60,64,67,72),(41,57,60,65,69),(43,59,62,67,71)]*3+[(41,57,60,64,69),(40,55,59,64,67),(38,57,60,65,69),(43,59,62,65,71)]
    ME=[(76,2),(79,1),(74,1),(72,3),(None,1),(69,1),(72,1),(76,2),(74,3),(None,1)]
    for b,c in enumerate(CH):
        t0=b*4*bt; [T.put(t0+k*bt/2+(0.012 if k%2 else 0),lp(ks(c[[0,1,2,3,4,3,2,3][k]],2.4,.45,.998),4200),.30*(1.1 if k==0 else .85),-.2+.08*(k%5),.4) for k in range(8)]; T.put(t0,bass(c[0]-12,3.4*bt),.38,0,.08)
        if b>=4: T.put(t0+bt,brush(),.13,.2,.4); T.put(t0+3*bt,brush(),.13,.2,.4); T.put(t0,kick(),.30); [T.put(t0+k*bt/2,shaker(),.06,-.3) for k in range(8)]
        if b>=8: [T.put(t0,pad(m,3.6*bt),.05,p,.6) for m,p in((c[2]+12,.4),(c[4],-.4))]
    seq(T,ME,flute,bt,48,.17,.15,.7,16); seq(T,[(None if m is None else m-12,d) for m,d in ME],epiano,bt,64,.16,-.2,.5,48); put('evening',T,.72,True,1.5,4600)
# ------------------------------------------------- places and effects
if want('static'):
    T=Track(6); x=rng.normal(0,1,SR*6); T.put(0,bp(x,500,6500)*(.7+.3*np.sin(2*np.pi*ax(6)*.5))+.6*(rng.uniform(0,1,SR*6)>.9996)*8+.18*np.sin(2*np.pi*np.cumsum(900+500*np.sin(2*np.pi*ax(6)/3))/SR),.5,0,0); put('static',T,.45)
if want('sea'):
    T=Track(20); n=lp(rng.normal(0,1,SR*20),700); w=.45+.55*np.clip(np.sin(2*np.pi*ax(20)/5)+.4*np.sin(2*np.pi*ax(20)/4),0,2)/1.4; T.put(0,n*w,.7,0,0)
    for _ in range(9):
        at=rng.uniform(0,18); p=rng.uniform(-.8,.8); g=rng.uniform(.03,.09)
        for k in range(rng.integers(3,7)): t=ax(.26); f=1500*(1+.55*np.exp(-((t-.07)/.06)**2))*(1-.05*k); T.put(at+k*.30,(np.sin(2*np.pi*np.cumsum(f)/SR)+.5*np.sin(4*np.pi*np.cumsum(f)/SR))*np.sin(np.pi*t/.26),g,p,.9)
    t=ax(2.6); T.put(12,lp(sum(np.sin(2*np.pi*f*t)/(i+1) for i,f in enumerate((139,185,278,371,417))),900)*env(t,.15,.2,.9,.5,2.6),.13,-.5,1.0); put('sea',T,.4,True,1.8,3500)
def cheer(d,n,seed):
    r=np.random.default_rng(seed); X=np.zeros(int(SR*d))
    for _ in range(n): L_=r.uniform(.5,d*.8); t=ax(L_); f=r.uniform(170,420)*(1+.35*np.sin(np.pi*t/L_)*r.uniform(.3,1)); s=sum(np.sin(2*np.pi*np.cumsum(f*k)/SR)/k for k in range(1,12)); v=bp(s,600,2000)*np.sin(np.pi*t/L_)**.6; i=int(r.uniform(0,d-L_)*SR*.6); X[i:i+len(v)]+=v
    return X
nz=lambda d,k,a,b,att=.003: bp(rng.uniform(-1,1,int(SR*d)),a,b)*np.exp(-k*ax(d))*ed(int(SR*d),att)
if want('fx'):
    fx('cheer',2.4,[(0,cheer(2.2,26,1),.4)]+[(rng.uniform(0,1.7),clap(),.35) for _ in range(40)],.6,.9,.3); fx('laugh',1.5,[(i*.15+j*.03,bp(saw(hz(57+j*4)*(1-.03*i),ax(.10)),600,2600)*np.sin(np.pi*ax(.10)/.10),.5) for i in range(7) for j in range(3)],.45,.6,.25)
    fx('coin',.9,[(0,sum(np.sin(2*np.pi*f*ax(.7))*np.exp(-k*ax(.7)) for f,k in((3950,9),(6120,13),(9300,20))),.5),(.11,sum(np.sin(2*np.pi*f*ax(.6))*np.exp(-k*ax(.6)) for f,k in((4300,10),(6700,15))),.35)],.5,.6,.2)
    fx('squirt',.5,[(0,bp(rng.uniform(-1,1,int(SR*.42)),180,1300)*(1+.8*np.sign(np.sin(2*np.pi*31*ax(.42)))*rng.uniform(.3,1,int(SR*.42)))*ed(int(SR*.42),.03,.12),1)],.45); fx('pencil',.30,[(0,nz(.24,4,2500,8000,.06),.7),(0,nz(.24,5,700,1600,.06),.3)],.28); fx('page',.5,[(0,nz(.35,7,900,7000,.10),1)],.4)
    fx('lighter',.9,[(0,nz(.05,60,2500,9000),1),(.09,nz(.05,60,2500,9000),1),(.16,nz(.7,4,200,1400,.06),.5)],.4); fx('exhale',1.5,[(0,bp(rng.uniform(-1,1,int(SR*1.4)),350,2100)*np.sin(np.pi*ax(1.4)/1.4)**1.5,1)],.22); fx('trambell',1.6,[(i*.22,sum(np.sin(2*np.pi*f*ax(.9))*np.exp(-k*ax(.9)) for f,k in((1830,5),(2760,7),(4900,12))),.4) for i in(0,1,3)],.4,1.2,.4); fx('good',.5,[(0,marimba(83,.3),.6),(0,clap(),.25)],.5); fx('clap',.4,[(0,clap(),1)],.45); fx('miss',.35,[(0,sweep(240,120,.2,9),.7)],.4)
