"""Music and sound effects. Everything is computed here from simple waves (no samples), with the melodies of the film
played on warm instruments: marimba, pizzicato, electric piano, double bass, brushes.
usage: <python with numpy, scipy, soundfile> art/audio.py"""
import os,numpy as np,soundfile as sf
from scipy.signal import fftconvolve,butter,sosfilt
SR=44100; OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/assets/audio/'; os.makedirs(OUT,exist_ok=True); rng=np.random.default_rng(11)
hz=lambda m:440*2**((m-69)/12); ax=lambda d:np.arange(int(SR*d))/SR
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def bp(x,a,b): return sosfilt(butter(2,(a,b),'band',fs=SR,output='sos'),x)
def ed(n,a=.003,r=.03):
    e=np.ones(n); k=min(n,int(SR*a)); e[:k]=np.linspace(0,1,k); k=min(n,int(SR*r)); e[n-k:]*=np.linspace(1,0,k); return e
def marimba(m,d): t=ax(max(d,.9)); f=hz(m); x=np.sin(2*np.pi*f*t)*np.exp(-4.5*t)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-16*t)+.12*np.sin(2*np.pi*f*9.2*t)*np.exp(-40*t); return (x+.05*bp(rng.uniform(-1,1,len(t)),600,3000)*np.exp(-90*t))*ed(len(t),.001,.1)
def pizz(m,d):
    t=ax(max(.6,min(d,.8))); f=hz(m); x=sum(np.sin(2*np.pi*f*k*t*(1+.0004*k*k))*np.exp(-(5+2.6*k)*t)/k**1.15 for k in range(1,9)); return x*ed(len(t),.002,.1)*.7
def bass(m,d): t=ax(max(d,.45)); f=hz(m); x=sum(np.sin(2*np.pi*f*k*t+.3*k)*np.exp(-(1.8+1.7*k)*t)/k**1.3 for k in range(1,7)); return x*ed(len(t),.006,.08)
def epiano(m,d): t=ax(d+.5); f=hz(m); return np.sin(2*np.pi*f*t+1.1*np.exp(-5*t)*np.sin(2*np.pi*f*t)+.35*np.exp(-18*t)*np.sin(2*np.pi*f*14*t))*np.exp(-1.7*t)*ed(len(t),.004,.4)
def flute(m,d):
    t=ax(d+.12); f=hz(m)*(1+.006*np.clip(t*4-.6,0,1)*np.sin(2*np.pi*5.2*t)); p=2*np.pi*np.cumsum(f)/SR; x=np.sin(p)+.22*np.sin(2*p)+.08*np.sin(3*p)+.05*bp(rng.uniform(-1,1,len(t)),900,5000); return x*ed(len(t),.05,.12)*.6
def pad(m,d): t=ax(d+.8); f=hz(m); x=sum(np.sin(2*np.pi*f*(1+c)*k*t+c*999)/k**2 for k in(1,2,3) for c in(-.0025,.0031)); return x*ed(len(t),.6,.8)*.4
def kick(): t=ax(.22); return np.sin(2*np.pi*(48*t+3.2*(1-np.exp(-t*34))))*np.exp(-16*t)
def brush(d=.16): t=ax(d); return bp(rng.uniform(-1,1,len(t)),1500,7000)*np.exp(-26*t)*ed(len(t),.004)
def shaker(): t=ax(.06); return hp(rng.uniform(-1,1,len(t)),6000)*np.exp(-70*t)*ed(len(t),.006)
def tick(): t=ax(.05); return np.sin(2*np.pi*2300*t)*np.exp(-140*t)+.5*np.sin(2*np.pi*3700*t)*np.exp(-200*t)
def sweep(a,b,d,k=0): t=ax(d); f=a*(b/a)**(t/d); return np.sin(2*np.pi*np.cumsum(f)/SR)*ed(len(t),.004,.03)*np.exp(-k*t)
IR=lambda d,b: np.stack([lp(rng.normal(0,1,int(SR*d)),b)*np.exp(-6.2*ax(d)/d)*ed(int(SR*d),.004) for _ in(0,1)],1)
class Track:
    def __init__(s,d): s.n=int(SR*d); s.x=np.zeros((s.n+SR*4,2)); s.w=np.zeros((s.n+SR*4,2))
    def put(s,at,x,g=1.,p=0.,wet=.25):
        i=int(at*SR); n=min(len(x),len(s.x)-i); 
        if n<=0: return
        q=np.stack([x[:n]*np.sqrt(.5-.5*p),x[:n]*np.sqrt(.5+.5*p)],1)*g*1.41; s.x[i:i+n]+=q; s.w[i:i+n]+=q*wet
    def out(s,name,peak=.8,loop=False,room=1.1,bright=5200):
        h=IR(room,bright); h/=np.sqrt((h**2).sum(0)); y=s.x+np.stack([fftconvolve(s.w[:,c],h[:,c])[:len(s.x)] for c in(0,1)],1)*.8
        if loop: y[:len(y)-s.n]+=y[s.n:]; y=y[:s.n]
        else: y=y[:s.n]; k=int(SR*.05); y[-k:]*=np.linspace(1,0,k)[:,None]
        y=np.tanh(y/np.abs(y).max()*1.25)/np.tanh(1.25)*peak; f=sf.SoundFile(OUT+name+'.ogg','w',SR,y.shape[1],format='OGG',subtype='VORBIS'); [f.write(y[i:i+SR].astype(np.float32)) for i in range(0,len(y),SR)]; f.close(); print(name,round(len(y)/SR,1))
def seq(T,part,ins,bt,total,g,p=0,wet=.25,start=0,hum=.006):
    t=start;i=0
    while t<total-1e-6:
        n,b=part[i%len(part)]
        if n is not None: [T.put(max(0,t*bt+rng.normal(0,hum)),ins(k,b*bt*.95),g*rng.uniform(.85,1.05),p,wet) for k in(n if isinstance(n,tuple) else(n,))]
        t+=b;i+=1
def drums(T,bars,pat,bt,sw=0,g=1):
    for b in range(bars):
        for k,c in enumerate(pat[b%len(pat)]):
            at=(b*4+k/4+(sw/4 if k%2 else 0))*bt; {'k':lambda:T.put(at,kick(),.75*g,0,.05),'s':lambda:T.put(at,brush(),.30*g,.15,.3),'h':lambda:T.put(at,shaker(),.16*g*rng.uniform(.6,1),-.3,.1),'t':lambda:T.put(at,tick(),.16*g,.3,.6)}.get(c,lambda:0)()
C,D,E,F,G,A,B=60,62,64,65,67,69,71; R=None; o=12
# break time: easy, curious, a little cheeky
L=[(E+o,1),(R,.5),(G+o,.5),(R,1),(E+o,.5),(D+o,.5),(C+o,1),(R,1),(D+o,.5),(E+o,.5),(R,1),(F+o,1),(R,.5),(A+o,.5),(R,1),(G+o,.5),(F+o,.5),(E+o,1),(R,1),(D+o,1),(R,1)]
BS=[(C-o,1),(R,1),(G-o,1),(R,1),(A-24,1),(R,1),(E-o,1),(R,1),(F-o,1),(R,1),(C-o,1),(R,1),(G-24,1),(R,1),(G-o,1),(B-24,1)]
CH=[(R,1),((E,G,C+o),.6),(R,1.4),((E,G,C+o),1),(R,1),((C,E,A),.6),(R,1.4),((C,E,A),1),(R,1),((F,A,C+o),.6),(R,1.4),((E,G,C+o),1),(R,1),((D,G,B),.6),(R,1.4),((D,F,B),1)]
bt=60/96; T=Track(48*bt); seq(T,L,marimba,bt,48,.5,-.15,.3); seq(T,BS,bass,bt,48,.55,0,.08); seq(T,CH,epiano,bt,48,.10,.25,.35,16); seq(T,[(R,2),(C+24,.5),(R,1.5),(R,4),(R,2),(A+o,.5),(R,1.5),(R,4)],pizz,bt,48,.3,.4,.4,32); drums(T,12,['k...h...k...h.h.','k...h...k.h.s...'],bt,.3,.8); T.out('idle',.7,True)
# the work: quick and busy
arp=[]
for r in(A,F,C+o,G):
    t3=3 if r==A else 4; arp+=[(r+q,.25) for q in(0,t3,7,12,7,t3,12,7)]*2
bt=60/144; T=Track(48*bt); seq(T,arp,marimba,bt,48,.34,-.25,.2); seq(T,[(A-24,.5),(A-o,.5)]*4+[(F-24,.5),(F-o,.5)]*4+[(C-o,.5),(C,.5)]*4+[(G-24,.5),(G-o,.5)]*4,bass,bt,48,.5,0,.05); seq(T,[((A,C+o,E+o),4),((A,C+o,F+o),4),((G,C+o,E+o),4),((G,B,D+o),4)],pad,bt,48,.12,0,.4); seq(T,[(E+24,1.5),(D+24,.5),(C+24,2),(A+o,1.5),(C+24,.5),(D+24,2),(E+24,1),(G+24,1),(E+24,2),(D+24,1.5),(B+o,.5),(D+24,2)],pizz,bt,48,.32,.3,.4,16); drums(T,12,['k.h.s.h.k.k.s.h.','k.h.s.h.k.k.s.hh'],bt,0,.8); T.out('work',.7,True)
# drawing lots: a slow clock and a low held note
bt=60/72; T=Track(16*bt); seq(T,[(R,2),(E+o,.5),(R,.5),(F+o,.5),(R,.5),(R,2),(E+o,.5),(R,.5),(D+13,.5),(R,.5)],pizz,bt,16,.5,.1,.6); seq(T,[(E-24,4),(E-24,4),(F-24,4),(E-24,4)],lambda m,d:bass(m,d)+.5*pad(m,d)[:int(SR*(d+.8))][:len(bass(m,d))] if 0 else pad(m,d),bt,16,.55,0,.3); drums(T,4,['t...t...t...t...'],bt,0,2.2); T.out('tense',.6,True,1.8)
# invisible: a sneaky tune that is not really scary
SP=[(A+o,1.5),(C+24,.5),(B+o,1),(G+13,1),(A+o,2),(R,2),(F+o,1.5),(A+o,.5),(G+13,1),(E+o,1),(F+o,2),(R,2),(D+o,1.5),(F+o,.5),(E+o,1),(C+o,1),(B,1),(D+o,1),(E+o,2)]
SB=[(A-24,1),(R,1),(E-o,1),(R,1)]*2+[(F-24,1),(R,1),(C-o,1),(R,1)]*2+[(D-o,1),(R,1),(A-24,1),(R,1)]+[(E-24,1),(R,1),(E-o,1),(R,1)]
bt=60/92; T=Track(48*bt); seq(T,SP,pizz,bt,48,.55,-.1,.4); seq(T,SP,flute,bt,48,.16,.3,.7,24); seq(T,SB,bass,bt,48,.55,0,.08); seq(T,[(R,.5),((A,C+o),.5)]*4+[(R,.5),((A,C+o),.5)]*4+[(R,.5),((A,C+o),.5)]*4+[(R,.5),((A,C+o),.5)]*4+[(R,.5),((A,D+o),.5)]*4+[(R,.5),((G+1,B),.5)]*4,pizz,bt,48,.12,.35,.3); drums(T,12,['k.....h...t.h...','k.....h...t.h.h.'],bt,.2,.7); T.out('sneak',.68,True,1.6)
# title: bubbles, then a mysterious chord; loops into a soft bed
bt=60/76; T=Track(32*bt); seq(T,[((A-o,E,A,C+o),4),((F-o,C,A,C+o),4),((D-o,A-o,F,C+o),4),((E-o,B-o,E,G+1),4)],pad,bt,32,.20,0,.5); seq(T,[(A+o,1.5),(C+24,.5),(B+o,1),(G+13,1),(A+o,4),(F+o,1.5),(A+o,.5),(G+13,1),(E+o,1),(E+o,4)],marimba,bt,32,.42,.1,.7); seq(T,[(A-24,4),(F-24,4),(D-o,4),(E-24,4)],bass,bt,32,.5); [T.put(rng.uniform(0,32*bt),sweep(f,f*1.8,.07,14),.05,rng.uniform(-.7,.7),.6) for f in rng.uniform(300,1200,46)]; T.out('title',.62,True,2.2)
T=Track(4.2)
for k,(m,at) in enumerate(((G,0),(C+o,.16),(E+o,.32),(G+o,.48),(E+o,.72),(G+o,.88),(C+24,1.1))): T.put(at,marimba(m,1),.5,-.2,.4); T.put(at,epiano(m-12,.3 if k<6 else 2),.2,.2,.4)
[T.put(1.1,epiano(m,2.2),.16,0,.5) for m in(C,E,G)]; T.put(1.1,bass(C-24,2),.6); T.out('end',.75)
# ambience
T=Track(24); x=bp(rng.normal(0,1,SR*28),200,900); lfo=1+.5*np.sin(2*np.pi*ax(28)/12); T.put(0,(x*lfo)[:SR*24]*np.ones(SR*24),.05,0,0)
for _ in range(26):
    at=rng.uniform(0,22); f=rng.uniform(2600,4600); g=rng.uniform(.03,.14); p=rng.uniform(-.9,.9)
    for k in range(rng.integers(2,6)): d=rng.uniform(.05,.11); T.put(at+k*rng.uniform(.11,.16),sweep(f*rng.uniform(.9,1.1),f*rng.uniform(.8,1.3),d,6),g,p,.8)
T.out('birds',.35,True,1.8)
T=Track(16); m=np.zeros(SR*16)
for _ in range(300):   # a distant murmur of pupils: vowel-like blips
    at=rng.uniform(0,15.4); d=rng.uniform(.1,.35); t=ax(d); f=rng.uniform(140,330)*(1+rng.uniform(-.1,.12)*t/d); src=sum(np.sin(2*np.pi*np.cumsum(f*k)/SR)/k for k in range(1,14)); v=bp(src,*rng.choice([(300,900),(400,1200),(500,1900)]))*np.sin(np.pi*t/d); T.put(at,v,rng.uniform(.02,.07),rng.uniform(-.8,.8),1.2)
T.out('murmur',.3,True,2.0,2600)
# ------------------------------------------------------------- effects
def fx(name,d,items,peak=.7,room=.5,wet=.15,bright=6000):
    T=Track(d); [T.put(at,x,g,0,wet) for at,x,g in items]; T.out(name,peak,False,room,bright)
nz=lambda d,k,a,b,att=.003: bp(rng.uniform(-1,1,int(SR*d)),a,b)*np.exp(-k*ax(d))*ed(int(SR*d),att)
fx('ding',1.4,[(0,marimba(E+24,1),.6),(.09,marimba(B+24,1.1),.7)],.6,1.2,.4); fx('pop',.25,[(0,sweep(300,1100,.07,10),1)],.6)
fx('poof',2.0,[(0,nz(1.4,3.6,200,2600,.02),1.6),(0,sweep(900,110,.5,5),.6)]+[(.25+i*.09,marimba(84+int(rng.integers(0,12)),.4),.22) for i in range(9)],.75,1.6,.5)
fx('glug',1.7,[q for i in range(4) for q in((i*.36,sweep(150,320,.13,6),.9),(i*.36+.13,sweep(420,210,.09,12),.5))],.7)
t=ax(2.4); fx('bell',3.0,[(0,sum(np.sin(2*np.pi*f*t)*g for f,g in((1190,.6),(2090,1),(2630,.7),(3410,.5),(4170,.3)))*(.55+.45*np.sign(np.sin(2*np.pi*24*t)))*ed(len(t),.005,.25),1)],.42,1.6,.5)
fx('chalk',.35,[(0,nz(.3,7,1800,6500,.01),1),(0,nz(.05,60,500,2000),.7),(.0,sweep(1500,1350,.2,16),.06)],.5); fx('erase',.7,[(0,nz(.3,5,300,1800,.08),1),(.28,nz(.3,6,300,1600,.08),.9)],.4)
fx('whoosh',.55,[(0,bp(rng.uniform(-1,1,int(SR*.45)),300,2400)*np.sin(np.pi*ax(.45)/.45)**2,1)],.4); fx('pull',.55,[(0,sweep(260,980,.28,3),.6),(.26,marimba(B+o,.4),.6)],.6); fx('longpull',1.8,[(0,sweep(200,1500,1.15,.6),.45),(1.15,marimba(E+24,.8),.7),(1.15,marimba(B+o,.8),.5)],.6,1.1,.3)
fx('fanfare',2.6,[q for m,at,d in((C+o,0,.12),(C+o,.13,.12),(C+o,.26,.12),(E+o,.39,.2),(D+o,.6,.12),(E+o,.73,.12),(G+o,.86,1.1)) for q in((at,epiano(m,d),.5),(at,epiano(m-5,d),.3),(at,bass(m-24,d),.5),(at,marimba(m+12,.5),.3))],.75,1.2,.35)
def trom(a,b,d): t=ax(d); f=hz(a)*(hz(b)/hz(a))**(t/d)*(1+.008*np.sin(2*np.pi*5*t)); p=2*np.pi*np.cumsum(f)/SR; return lp(sum(np.sin(p*k)/k for k in range(1,12)),1300)*ed(len(t),.04,.08)
fx('wah',2.6,[(0,trom(D-12,D-12.3,.36),.5),(.4,trom(D-13,D-13.3,.36),.5),(.8,trom(C-12,C-12.3,.36),.5),(1.2,trom(B-24,B-26,1.1),.55)],.6,1.,.25)
for i in range(4): fx('step%d'%i,.22,[(0,nz(.05,70,300+90*i,2400),.45),(0,sweep(170+14*i,80,.07,24),.8),(.03,nz(.06,60,1200,5000),.12)],.5,.5,.25)
for i in range(3): fx('squeak%d'%i,.25,[(0,sweep(1150+210*i,1650+160*i,.07,10),.12),(0,nz(.05,70,300,2600),.5),(0,sweep(200,90,.05,30),.6)],.42,.5,.3)
fx('sparkle',1.7,[(i*.07,marimba(79+(i*5)%17,.5),.4) for i in range(10)],.5,1.4,.5); fx('bubble',1.6,[(i*.12+rng.uniform(0,.04),sweep(f,f*1.9,.06,20),.5) for i,f in enumerate(rng.uniform(250,750,12))],.5)
fx('pour',2.4,[(0,(bp(rng.uniform(-1,1,int(SR*2.3)),500,3800)*.5+bp(rng.uniform(-1,1,int(SR*2.3)),250,700))*ed(int(SR*2.3),.1,.2)*(1+.4*np.sin(2*np.pi*9*ax(2.3))),1)]+[(q,sweep(260,520,.05,12),.25) for q in np.arange(.1,2.2,.11)],.45)
fx('fizz',2.5,[(0,hp(rng.uniform(-1,1,int(SR*2.4)),5200)*(rng.uniform(0,1,int(SR*2.4))**9)*np.exp(-1.2*ax(2.4)),1)],.3); fx('shake',.2,[(0,nz(.12,24,1500,6000,.02),1)],.35); fx('stir',.4,[(0,nz(.3,6,300,1500,.08),.6),(.05,marimba(96,.2),.12)],.35)
fx('click',.12,[(0,marimba(88,.1)[:int(SR*.1)],1)],.4,.2,.05); fx('tab',.2,[(0,pizz(76,.15),1)],.45); fx('alert',.9,[(0,pizz(C+24,.3),.6),(.0,pizz(F+19,.3),.6),(.12,pizz(C+25,.5),.7)],.65,.8,.3); fx('bite',.35,[(0,nz(.09,34,700,5200),1),(.07,nz(.07,40,500,3500),.7),(.15,nz(.09,34,900,4600),.5)],.55)
fx('paper',.5,[(0,nz(.16,10,1500,8000,.03),.8),(.15,nz(.25,9,1200,7000,.05),.7)],.4); fx('star',1.0,[(0,marimba(A+24,.6),.6),(.07,marimba(E+36,.7),.5)],.55,1.2,.4); [fx('note%d'%i,1.0,[(0,marimba(m,.8),.8),(0,epiano(m,.4),.2)],.65,.9,.3) for i,m in enumerate((C+o,E+o,G+o,C+24))]
