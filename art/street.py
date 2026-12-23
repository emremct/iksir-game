"""The way home: from the quay of Karaköy up the steps, past the Galata tower, along the avenue to Taksim. Evening light, baked like the school's.
usage: blender -b -P art/street.py -- <preview|street|counts> [samples] [preview dir] [names]"""
import os
_s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'school.py')).read(); exec(_s.split('# ------------------------------------------------------------------ openings')[0])
SUN=Vector((-.80,-.52,.30)).normalized()
P_=dict(fa=(.86,.74,.56),fb=(.72,.44,.34),fc=(.60,.66,.62),fd=(.90,.86,.76),fe=(.80,.60,.36),ff=(.62,.52,.58)); [M.__setitem__(k,('plaster',2.4,v,.85,0)) for k,v in P_.items()]
M.update(cobble=('cobble',2.6,(.36,.35,.34),.7,0),stone=('plaster',2.0,(.62,.55,.45),.9,0),slate=(None,1,(.13,.16,.21),.6,0),glow_a=(None,1,(1,.78,.45),.5,0),glow_b=(None,1,(1,.60,.30),.5,0),glass=(None,1,(.10,.14,.20),.06,0),marble=('plaster',3.0,(.86,.84,.80),.5,0),bronze=(None,1,(.10,.12,.09),.4,.7),awn_r=('cloth_n',1,(.55,.06,.05),.9,0),awn_g=('cloth_n',1,(.06,.28,.18),.9,0),awn_w=('cloth_n',1,(.80,.74,.62),.9,0),rail=(None,1,(.30,.31,.33),.35,.8),soilg=(None,1,(.10,.19,.06),.95,0),neon=(None,1,(1,.25,.35),.5,0))
EM.update(glow_a=((1,.70,.34),2.6,1.15),glow_b=((1,.50,.20),2.2,.95),lamp=((1,.80,.52),16,3.0),bulb=((1,.62,.25),9,2.4),neon=((1,.12,.22),4,1.9))
Z.clear(); Z['street']=Zone('street'); zone('street'); COL.clear(); rnd=random.Random(12)
def gz(y): return 0. if y<8 else ((y-8)*.3125 if y<40 else (10. if y<54 else (10+(y-54)*.125 if y<62 else 11.)))
def lq(m,rot,off,a,b,c,d,rect=None): quad(m,*xf([a,b,c,d],rot,off),rect)
def facade(off,rot,w,floors,col,sign=None,awn='awn_r',shop=True,depth=2.6,seed=0,balcony=False,z0=-1.5):
    """front stands on y=0 of its own space and looks towards -y; off = left front corner on the ground"""
    r=random.Random(seed*7+3); gh=3.5; fh=3.15; H_=gh+fh*floors; B=lambda m,lo,hi,bev=0,skip='n': box(m,lo,hi,rot,off,bev,skip)
    lq(col,rot,off,(0,0,gh),(w,0,gh),(w,0,H_),(0,0,H_)); lq(col,rot,off,(w,0,z0),(w,depth,z0),(w,depth,H_),(w,0,H_)); lq(col,rot,off,(0,depth,z0),(0,0,z0),(0,0,H_),(0,depth,H_)); lq('slate',rot,off,(0,0,H_),(w,0,H_),(w,depth,H_),(0,depth,H_))
    B('white',(-.05,-.22,H_-.18),(w+.05,.02,H_+.12)); B('white',(-.03,-.12,H_-.34),(w+.03,.01,H_-.24)); B(col,(0,-.10,gh-.12),(w,.0,gh+.12)); B('white',(-.02,-.16,gh+.12),(w+.02,.0,gh+.20))
    if shop:
        gl='glow_a' if r.random()<.6 else 'glow_b'; dw=1.0; x=.35; B(col,(0,-.06,z0),(.3,.0,gh)); B(col,(w-.3,-.06,z0),(w,.0,gh)); lq(gl,rot,off,(.3,.35,.55),(w-.3,.35,.55),(w-.3,.35,2.65),(.3,.35,2.65)); B('door',(.3,-.02,z0),(w-.3,.06,.55)); lq('door',rot,off,(.3,.0,2.65),(w-.3,.0,2.65),(w-.3,.0,gh),(.3,.0,gh)); lq('dark',rot,off,(.3,.36,.55),(.3,.0,.55),(.3,.0,2.65),(.3,.36,2.65)); lq('dark',rot,off,(w-.3,.0,.55),(w-.3,.36,.55),(w-.3,.36,2.65),(w-.3,.0,2.65)); lq('oak',rot,off,(.3,.0,.56),(w-.3,.0,.56),(w-.3,.36,.56),(.3,.36,.56))
        n=max(2,int(w/1.5)); [B('door',(.3+(w-.6)*k/n-.03,-.02,.55),(.3+(w-.6)*k/n+.03,.04,2.65)) for k in range(1,n)]; B('dark',(w*.5-dw/2,-.03,z0),(w*.5+dw/2,-.015,2.3)); lq(gl,rot,off,(w*.5-dw/2+.12,-.034,.5),(w*.5+dw/2-.12,-.034,.5),(w*.5+dw/2-.12,-.034,2.15),(w*.5-dw/2+.12,-.034,2.15))
        for zz in(1.15,1.75): B('oak',(.3,.22,zz),(w-.3,.34,zz+.04))
        for k in range(int(w*2.6)):                # goods on the shelves
            q=r.uniform(.4,w-.45); 
            if abs(q-w/2)<.6: continue
            hh=r.uniform(.15,.42); zz=r.choice((.57,1.19,1.79)); ww=r.uniform(.04,.13); B(r.choice(('red','plastic_blue','paint_y','oak','green','white','dark')),(q-ww,.20,zz),(q+ww,.30,zz+hh),0,'nd')
        if sign: sw=min(w-.6,2.56); lq('atlas',rot,off,(w/2-sw/2,-.09,2.74),(w/2+sw/2,-.09,2.74),(w/2+sw/2,-.09,2.74+sw*.28),(w/2-sw/2,-.09,2.74+sw*.28),sign); B('dark',(w/2-sw/2-.04,-.08,2.70),(w/2+sw/2+.04,.0,2.78+sw*.28))
        if awn:
            n=int((w-.5)/.30)
            for k in range(n): a=.25+k*(w-.5)/n; b=a+(w-.5)/n; m=awn if k%2 else 'awn_w'; lq(m,rot,off,(a,-.95,2.28),(b,-.95,2.28),(b,-.02,2.72),(a,-.02,2.72)); lq(m,rot,off,(a,-.02,2.70),(b,-.02,2.70),(b,-.95,2.26),(a,-.95,2.26)); lq(m,rot,off,(a,-.95,2.12),(b,-.95,2.12),(b,-.95,2.28),(a,-.95,2.28))
    else: lq(col,rot,off,(0,0,z0),(w,0,z0),(w,0,gh),(0,0,gh)); B('door',(w*.5-.6,-.04,z0),(w*.5+.6,.02,2.5)); [B('glass',(q-.45,-.03,1.0),(q+.45,.02,2.5)) for q in(w*.2,w*.8)]
    n=max(2,int(w/1.65)); 
    for f in range(floors):
        z=gh+f*fh+.85
        for k in range(n):
            x=w*(k+.5)/n; ww=.50; on=r.random()<.36; lq(('glow_a' if r.random()<.5 else 'glow_b') if on else 'glass',rot,off,(x-ww,-.012,z),(x+ww,-.012,z),(x+ww,-.012,z+1.72),(x-ww,-.012,z+1.72))
            for lo,hi,sk in(((x-ww-.10,-.07,z-.02),(x-ww,.01,z+1.74),'nud' if f<2 else 'nudw'),((x+ww,-.07,z-.02),(x+ww+.10,.01,z+1.74),'nud' if f<2 else 'nude'),((x-ww-.16,-.13,z+1.74),(x+ww+.16,.01,z+1.88),'n' if f<1 else 'nuew'),((x-ww-.14,-.15,z-.12),(x+ww+.14,.01,z-.02),'n' if f<1 else 'nuew')): B('white',lo,hi,0,sk)
            B('white',(x-.025,-.035,z),(x+.025,-.01,z+1.72),0,'nudew'); B('white',(x-ww,-.035,z+1.15),(x+ww,-.01,z+1.20),0,'nudew')
            if balcony and k%2==(f%2): 
                B('stone',(x-.8,-.75,z-.25),(x+.8,.0,z-.13)); B('steel',(x-.8,-.75,z+.68),(x+.8,-.71,z+.72)); [B('steel',(x-.8+q*.196,-.74,z-.13),(x-.8+q*.196+.02,-.722,z+.68),0,'nud' if f<1 else 'nudew') for q in range(9)]; [B('steel',(x+sd*.79-.01,-.74,z+.68),(x+sd*.79+.01,0,z+.72)) for sd in(-1,1)]
    return H_
def lampost(x,y,z,arm=0):
    cyl('green',(x,y,z),(x,y,z+.5),.10,10,.07); cyl('green',(x,y,z+.5),(x,y,z+3.7),.04,8,.032); [cyl('green',(x,y,z+3.55),(x+s*.42,y,z+3.75),.018,5) for s in(-1,1)]
    for s in(-1,1): cyl('lamp',(x+s*.42,y,z+3.46),(x+s*.42,y,z+3.72),.085,10,.12); cyl('green',(x+s*.42,y,z+3.72),(x+s*.42,y,z+3.84),.135,10,.02)
def bulbs(a,b,sag,n):
    P=[Vector(a).lerp(Vector(b),i/n)-Vector((0,0,sag*4*(i/n)*(1-i/n))) for i in range(n+1)]; [cyl('dark',P[i],P[i+1],.008,3,cap=False) for i in range(n)]; [box('bulb',(p.x-.045,p.y-.045,p.z-.13),(p.x+.045,p.y+.045,p.z-.03),bev=.03) for p in P[1:-1]]
# ---- the quay
quad('cobble',(-40,-9,0),(44,-9,0),(44,8,0),(-40,8,0)); quad('pavers',(-40,-10.2,.0),(44,-10.2,.0),(44,-9,.0),(-40,-9,.0)); quad('stone',(-40,-10.2,-2.2),(44,-10.2,-2.2),(44,-10.2,0),(-40,-10.2,0))
for x in range(-40,44,2): cyl('rail',(x,-10,0),(x,-10,1.05),.03,6)
for z in(.55,1.05): cyl('rail',(-40,-10,z),(44,-10,z),.025,6)
for x in(-14,-5,5,14): lampost(x,-8.3,0)
for x in(-9,9): 
    for k in range(4): box('oak',(-.85,-.22+k*.115,.43),(.85,-.12+k*.115,.465),math.pi,(x,-7.6,0),.006)
    for k in range(3): box('oak',(-.85,.25+k*.02,.56+k*.13),(.85,.275+k*.02,.66+k*.13),math.pi,(x,-7.6,0),.006)
    for s in(-.65,.65): box('steel',(s-.025,-.2,0),(s+.025,.25,.43),math.pi,(x,-7.6,0))
# tram rails along the quay, a stop sign
for y in(1.0,2.44): box('rail',(-40,y-.03,.0),(44,y+.03,.012))
cyl('steel',(-3.4,-1.2,0),(-3.4,-1.2,2.7),.04,8); [quad('atlas',*(q if s>0 else (q[1],q[0],q[3],q[2])),'sign0') for s in(1,-1) for q in[((-4.6,-1.2-.03*s,2.1),(-2.2,-1.2-.03*s,2.1),(-2.2,-1.2-.03*s,2.775),(-4.6,-1.2-.03*s,2.775))]]; box('dark',(-4.64,-1.225,2.06),(-2.16,-1.175,2.815))
# fish sandwich stand
box('plastic_blue',(6.2,3.4,.15),(8.6,4.6,1.0),bev=.02); box('chrome',(6.1,3.3,1.0),(8.7,4.7,1.05)); [cyl('chrome',(x,y,1.05),(x,y,2.4),.02,6) for x in(6.2,8.6) for y in(3.4,4.6)]
for k in range(8): m='awn_g' if k%2 else 'awn_w'; a,b=6.0+k*.35,6.35+k*.35; quad(m,(a,3.0,2.35),(b,3.0,2.35),(b,4.9,2.75),(a,4.9,2.75)); quad(m,(a,4.9,2.74),(b,4.9,2.74),(b,3.0,2.34),(a,3.0,2.34)); quad(m,(a,3.0,2.15),(b,3.0,2.15),(b,3.0,2.35),(a,3.0,2.35))
quad('atlas',(6.3,3.385,.35),(8.5,3.385,.35),(8.5,3.385,.92),(6.3,3.385,.92),'sign11'); box('lamp',(7.3,3.9,2.2),(7.5,4.1,2.32),bev=.03)
# houses along the quay
x=-31; k=0; cols=list(P_)
while x<-3.2: w=min(7.2,-3.0-x); w=w if -3-x-w>3 or -3-x-w<.1 else -3.-x; facade((x,8,0),0,w,3+k%2,cols[k%6],'sign%d'%((9,7,8,4,6,3)[k%6]),('awn_r','awn_g')[k%2],seed=k,balcony=k%3==1); x+=w; k+=1
x=3.0
while x<31: w=6.6; facade((x,8,0),0,w,3+(k+1)%2,cols[(k+2)%6],'sign%d'%((7,8,5,4,3,2)[k%6]),('awn_g','awn_r')[k%2],seed=k,balcony=k%3==0); x+=w; k+=1
# ---- the steps: 40 of them
for i in range(40):
    y0=8+i*.8; z=i*.25+.25; quad('pavers',(-3,y0,z),(3,y0,z),(3,y0+.8,z),(-3,y0+.8,z)); quad('stone',(-3,y0,z-.25),(3,y0,z-.25),(3,y0,z),(-3,y0,z))
for i in range(0,40,5): y=8+i*.8+.4; z=i*.25+.25; cyl('rail',(-1.9,y,z),(-1.9,y,z+1.0),.025,6)
cyl('rail',(-1.9,8.4,1.25),(-1.9,39.6,1.25+31.2*.3125),.025,8)
Y=[16.5,21.8,27.2,33.0,40.0]; y=8.2
for i,(sl,sr) in enumerate((('sign2','sign3'),('sign4','sign2'),('sign3','sign8'),('sign7','sign2'),('sign5','sign4'),('sign2','sign7'))):
    w=5.3; z=gz(y+w*.62)
    facade((-3.0,y+w,z),-math.pi/2+math.pi,w,3+i%2,cols[(i+1)%6],None,None,shop=False,seed=40+i) if 0 else None
    # west side looks east, east side looks west
    facade((-3.0,y,z),math.pi/2,w,2+i%3,cols[(i*2+1)%6],sl,('awn_g','awn_r')[i%2],seed=20+i,balcony=i%2==0,z0=-2.6); facade((3.0,y+w,z),-math.pi/2,w,2+(i+1)%3,cols[(i*2+4)%6],sr,('awn_r','awn_g')[i%2],seed=30+i,balcony=i%2==1,z0=-2.6); y+=w
    if i in(0,2,4): bulbs((-3.0,y-2,z+4.6),(3.0,y-1,z+4.8),.7,12)
for y_ in(14.0,24.6,35.2): z=gz(y_)+.12; lampost(-2.55,y_,z); lampost(2.55,y_+3.2,gz(y_+3.2)+.12)
# guitars in front of the music shops
for gx,gy,s in((-2.86,11.2,1),(2.86,16.0,-1),(-2.86,12.0,1),(2.86,25.9,-1),(2.86,26.7,-1)):
    z=gz(gy)+1.45; c_=rnd.choice(('red','oak','paint_y','dark')); [cyl(c_,(gx-s*.04,gy,z+dz),(gx+s*.05,gy,z+dz),r_,18) for dz,r_ in((0,.19),(.25,.145))]; cyl('dark',(gx+s*.05,gy,z+.10),(gx+s*.055,gy,z+.10),.055,14); box('door',(gx-.0,gy-.028,z+.3),(gx+s*.05 if s>0 else gx+.05,gy+.028,z+.88)) if 0 else box('door',(min(gx,gx+s*.05),gy-.028,z+.3),(max(gx,gx+s*.05),gy+.028,z+.88)); box('dark',(min(gx,gx+s*.045),gy-.045,z+.88),(max(gx,gx+s*.045),gy+.045,z+1.03))
# ---- the tower and its square
quad('cobble',(-26,40,10),(14,40,10),(14,54,10),(-26,54,10)); T0=(-5.6,47.6,10)
def ring(m,r0,r1,z0,z1,n=40): v=[(T0[0]+r*math.cos(2*math.pi*i/n),T0[1]+r*math.sin(2*math.pi*i/n),T0[2]+z) for r,z in((r0,z0),(r1,z1)) for i in range(n)]; cur.add(m,v,[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)])
R0=4.3; ring('stone',R0*1.12,R0*1.12,-1,1.2); ring('stone',R0*1.12,R0,1.2,1.5); ring('stone',R0,R0*.96,1.5,21); ring('stone',R0*.96,R0*1.07,21,21.5); ring('stone',R0*1.07,R0*1.07,21.5,22); ring('stone',R0*1.07,R0*.93,22,22.02); ring('stone',R0*.93,R0*.93,22.02,25.4); ring('stone',R0*.93,R0*1.10,25.4,25.8); ring('rail',R0*1.10,R0*1.10,25.8,26.8); ring('stone',R0*1.10,R0*.78,25.82,25.83); ring('stone',R0*.80,R0*.80,25.8,29.4); ring('slate',R0*.95,.12,29.3,38); ring('paint_y',.12,.02,38,40.2)
for z_,rr,n,h_,ww in((4.5,R0*.995,8,1.5,.35),(9,R0*.985,8,1.5,.35),(14,R0*.975,8,1.5,.35),(18.3,R0*.967,8,1.4,.35),(22.8,R0*.932,14,1.9,.55),(26.6,R0*.802,14,1.9,.5)):
    for i in range(n):
        a=2*math.pi*(i+.5)/n; c,s_=math.cos(a),math.sin(a); p=lambda u,z,k=.03: (T0[0]+c*(rr+k)-s_*u,T0[1]+s_*(rr+k)+c*u,T0[2]+z_+z); g_='glow_a' if z_>20 or i%3==0 else 'glass'; quad(g_,p(-ww,0),p(ww,0),p(ww,h_),p(-ww,h_)); cur.add(g_,[p(-ww,h_),p(ww,h_),p(ww*.7,h_+ww*.65),p(0,h_+ww*.95),p(-ww*.7,h_+ww*.65)],[[0,1,2,3,4]])
for k,xx in enumerate((-26.5,-19.5,-12.5)): facade((xx,56.5,10),0,7,3,cols[(k+3)%6],'sign%d'%(5+k),'awn_g',seed=60+k)
facade((5.6,53.8,10),-math.pi/2,6.5,4,'fc','sign4','awn_g',seed=66,balcony=True); facade((5.6,47.2,10),-math.pi/2,7.0,3,'fe','sign5','awn_r',seed=67)
facade((-26,40,10),0,.1,1,'fa',None,None,shop=False) if 0 else None
for x_,y_ in((-3.6,41.2),(.6,53.4),(4.4,42.0)): lampost(x_,y_,10)
for tx,ty in((3.9,49.0),(4.1,45.6)):
    cyl('white',(tx,ty,10.72),(tx,ty,10.75),.36,20); cyl('steel',(tx,ty,10),(tx,ty,10.72),.03,8); [ (cyl('red',(tx+.62*math.cos(a),ty+.62*math.sin(a),10.42),(tx+.62*math.cos(a),ty+.62*math.sin(a),10.46),.17,14),cyl('steel',(tx+.62*math.cos(a),ty+.62*math.sin(a),10),(tx+.62*math.cos(a),ty+.62*math.sin(a),10.42),.02,6)) for a in(.4,2.5,4.4)]; [cyl('glow_b',(tx+q,ty+.05,10.75),(tx+q,ty+.05,10.83),.022,8) for q in(-.12,.1)]
# ---- the avenue
for a,b in((54,62),(62,98)): quad('cobble',(-5.5,a,gz(a)),(5.5,a,gz(a)),(5.5,b,gz(b-.001)),(-5.5,b,gz(b-.001)))
for xx in(-.72,.72): 
    for a,b in((54,62),(62,98)): cur.add('rail',[(xx-.03,a,gz(a)+.006),(xx+.03,a,gz(a)+.006),(xx+.03,b,gz(b)+.006),(xx-.03,b,gz(b)+.006)],[[0,1,2,3]])
y=54; k=0
while y<97:
    w=(8.4,6.6,7.6)[k%3]; w=min(w,98-y); 
    if w<3: break
    z=gz(y+w*.4); facade((-5.5,y,z),math.pi/2,w,3+(k*2)%3,cols[(k*2)%6],'sign%d'%((5,6,3,4,7,2)[k%6]),(None,'awn_r','awn_g')[k%3],seed=80+k,balcony=k%2==0,z0=-1.8); facade((5.5,y+w,z),-math.pi/2,w,3+(k*2+1)%3,cols[(k*2+3)%6],'sign%d'%((6,4,5,2,3,7)[k%6]),('awn_g',None,'awn_r')[k%3],seed=100+k,balcony=k%2==1,z0=-1.8)
    bulbs((-5.5,y+w*.5,z+6.3),(5.5,y+w*.5,z+6.3),.9,20); lampost(-4.5 if k%2 else 4.5,y+1.2,gz(y+1.2)); y+=w; k+=1
# ---- the square
quad('pavers',(-34,98,11),(34,98,11),(34,140,11),(-34,140,11)); x=-34
for k in range(4): facade((-34+k*7.1,98.0,11),math.pi,.1,1,'fa',None,None,shop=False) if 0 else None
for sx in(-1,1):
    for k in range(3): w=8.6; facade((sx*5.5 - (w*(k+1) if sx<0 else -w*k)*1.0 + (w if 0 else 0) + (0 if sx<0 else w),98,11),math.pi,w,4,cols[(k+sx)%6],None,None,shop=False,seed=140+k*sx)
    for k in range(4): facade((sx*26,(108+k*8) if sx<0 else (116+k*8),11),math.pi/2*(1 if sx<0 else -1),8,4+k%2,cols[(k+2)%6],'sign%d'%(5+k%3),'awn_r',seed=160+k*sx)
for k in range(7): facade((-28+k*8,136,11),0,8,5-(k%3),cols[(k*2+1)%6],'sign%d'%((8,6,5,8,4,7,8)[k]),None,seed=180+k,balcony=k%2==0)
C0=Vector((0,117,11)); 
for r_,h0,h1 in((5.6,0,.18),(4.8,.18,.36),(4.0,.36,.54)): cyl('marble',C0+Vector((0,0,h0)),C0+Vector((0,0,h1)),r_,40)
ring_=[(C0.x+7.2*math.cos(i*math.pi/20),C0.y+7.2*math.sin(i*math.pi/20)) for i in range(41)]
for i in range(40):
    a,b=ring_[i],ring_[i+1]; q=(5.9/7.2); f=lambda p,k:(C0.x+(p[0]-C0.x)*k,C0.y+(p[1]-C0.y)*k); cur.add('soilg',[(*a,11.20),(*b,11.20),(*f(b,q),11.20),(*f(a,q),11.20)],[[0,1,2,3]]); cur.add('marble',[(*a,11),(*b,11),(*b,11.25),(*a,11.25)],[[0,1,2,3]])
    for c_ in range(3): p=f(a,rnd.uniform(.86,.97)); cyl(rnd.choice(('red','paint_y','white')),(*p,11.2),(*p,11.32),.07,6,.03)
for sx in(-1,1): 
    for sy in(-1,1): box('marble',(sx*2.0-.55,C0.y+sy*.9-.42,11.54),(sx*2.0+.55,C0.y+sy*.9+.42,16.4),bev=.05)
box('marble',(-2.75,C0.y-1.45,16.4),(2.75,C0.y+1.45,16.8),bev=.05); box('marble',(-2.6,C0.y-1.35,16.8),(2.6,C0.y+1.35,18.9),bev=.08); box('marble',(-2.8,C0.y-1.5,18.9),(2.8,C0.y+1.5,19.25),bev=.05); box('marble',(-1.45,C0.y-.35,11.54),(1.45,C0.y+.35,16.4)); 
for sx in(-1,1):
    for i in range(6): a0,a1=math.pi/2*i/6,math.pi/2*(i+1)/6; cur.add('marble',[(sx*1.45*math.cos(a),C0.y-1.33,14.95+1.45*math.sin(a)) for a in(a0,a1)]+[(sx*1.45,C0.y-1.33,16.4)],[[0,1,2] if sx<0 else [2,1,0]])
def fig(x,y,z,s,seed):
    r=random.Random(seed); t=r.uniform(-.1,.1); cyl('bronze',(x-.09*s,y,z),(x-.08*s,y,z+.85*s),.085*s,8,.10*s); cyl('bronze',(x+.12*s,y-.08*s,z),(x+.08*s,y,z+.85*s),.085*s,8,.10*s); cyl('bronze',(x,y,z+.78*s),(x+t*.4,y,z+1.42*s),.19*s,10,.24*s); cyl('bronze',(x+t*.4,y,z+1.42*s),(x+t*.4,y,z+1.52*s),.23*s,10,.08*s); [cyl('bronze',(x+t*.4,y-.0,z+1.5*s+q0*s),(x+t*.4,y,z+1.5*s+q1*s),r0*s,10,r1*s) for q0,q1,r0,r1 in((.02,.12,.08,.125),(.12,.22,.125,.12),(.22,.31,.12,.03))]; a=r.uniform(-.2,.5); cyl('bronze',(x+.25*s,y,z+1.38*s),(x+.38*s,y-.15*s,z+1.05*s+a*.3),.065*s,8,.055*s); cyl('bronze',(x-.25*s,y,z+1.38*s),(x-.36*s,y-.12*s,z+.98*s),.065*s,8,.055*s); cyl('bronze',(x-.36*s,y-.12*s,z+.98*s),(x-.30*s,y-.32*s,z+.92*s),.055*s,8,.045*s)
for i,(fx_,fy_,s_) in enumerate(((0,-1.15,1.28),(-.62,-.95,1.1),(.62,-.95,1.12),(-1.05,-.75,1.0),(1.05,-.75,1.0),(-.35,-.7,1.05),(.36,-.7,1.02))): fig(fx_,C0.y+fy_-.25,11.54,s_*1.15,i)
for a in(.6,1.6,2.6,3.7,4.7,5.7): lampost(12*math.cos(a),C0.y+12*math.sin(a),11)
cyl('steel',(5.2,104,11),(5.2,104,14.2),.05,8); [quad('atlas',*(q if s>0 else (q[1],q[0],q[3],q[2])),'sign1') for s in(1,-1) for q in[((3.9,104-.03*s,13.3),(6.5,104-.03*s,13.3),(6.5,104-.03*s,14.03),(3.9,104-.03*s,14.03))]]; box('dark',(3.86,103.975,13.26),(6.54,104.025,14.07))
for sx in(-1,1):                    # litter bins; the last one is where the cigarette ends
    cyl('green',(sx*3.0,107,11.12),(sx*3.0,107,11.85),.22,16,.26); cyl('dark',(sx*3.0,107,11.84),(sx*3.0,107,11.852),.24,16); cyl('steel',(sx*3.0,107,11),(sx*3.0,107,11.12),.05,8)
def weld(z):
    out=[]
    for m,(V,F,U) in z.g.items():
        me=bpy.data.meshes.new(z.n+'_'+m); me.from_pydata(V,[],F); l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.array([c for f in U for c in f],np.float32).ravel()); me.materials.append(mat(m)); me.validate(); me.update(); o=bpy.data.objects.new(me.name,me); S.collection.objects.link(o); out.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in out]; bpy.context.view_layer.objects.active=out[0]; bpy.ops.object.join(); o=out[0]; o.name=z.n; o.data.name=z.n; return o
o=weld(Z['street']); OB={'street':o}; print('STREET faces',len(o.data.polygons),'tris',sum(len(p.vertices)-2 for p in o.data.polygons),'mats',len(o.data.materials),'area',round(sum(p.area for p in o.data.polygons)))
f=R+'/assets/light/materials.json'; J=json.load(open(f)); J.update({n:dict(tex=v[0],tile=v[1],tint=v[2],rough=v[3],metal=v[4],glow=EM[n][2] if n in EM else 0) for n,v in M.items() if n not in('lamp','bulb')}); json.dump(J,open(f,'w'))
s=bpy.data.lights.new('sun','SUN'); s.energy=3.4; s.angle=.03; s.color=(1,.56,.27); so=bpy.data.objects.new('sun',s); so.rotation_euler=SUN.to_track_quat('Z','Y').to_euler(); S.collection.objects.link(so)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.52,.50,.86,1); bg.inputs[1].default_value=.62
S.render.engine='CYCLES'; P=bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type='METAL'; P.get_devices(); [setattr(d,'use',d.type=='METAL') for d in P.devices]; S.cycles.device='GPU'; S.cycles.samples=SPP; S.cycles.use_denoising=MODE=='preview'; S.cycles.max_bounces=5; S.cycles.diffuse_bounces=4; S.cycles.caustics_reflective=False; S.cycles.sample_clamp_indirect=4; S.view_settings.view_transform='AgX'
tail=_s.split('def shot(path')[1]; exec('def shot(path'+tail.split("if MODE=='preview':")[0]); exec('def encode(img'+tail.split('def encode(img')[1].split("if MODE in OB or MODE=='all':")[0])
if MODE=='preview':
    for n,a,b,l in(('q',(10,-7,2.4),(-2,9,3.0),17),('s',(1.2,6,2.0),(-.2,26,8.5),20),('u',(1.6,30,8.8),(-8,48,17),16),('i',(2.6,60,12.6),(-1,96,13.4),19),('t',(4.5,99,12.8),(-1,118,14.6),20),('b',(0,38,12.5),(0,-10,0),20)):
        if len(A)<4 or n in A[3].split(','): shot(f'{A[2]}/{n}.png',a,b,l,(800,450))
if MODE=='street': exec("if MODE in OB or MODE=='all':"+tail.split("if MODE in OB or MODE=='all':")[1].split("if MODE=='probe':")[0])

if MODE=='probe':
    ys=np.linspace(-10,125,271); g=bpy.data.meshes.new('pr'); g.from_pydata([(x,float(y),gz(y)+1.05) for y in ys for x in(-3.,5.)],[],[[2*i,2*i+1,2*i+3,2*i+2] for i in range(270)]); u=g.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array([c for i in range(270) for c in(0,i/270,1,i/270,1,(i+1)/270,0,(i+1)/270)],np.float32)); pm=bpy.data.materials.new('pm'); pm.use_nodes=True; nd=pm.node_tree.nodes.new('ShaderNodeTexImage'); pm.node_tree.nodes.active=nd; g.materials.append(pm); o=bpy.data.objects.new('pr',g); S.collection.objects.link(o)
    for a in('visible_diffuse','visible_glossy','visible_shadow','visible_transmission'): setattr(o,a,False)
    im=bpy.data.images.new('p',8,270,alpha=False,float_buffer=True); im.colorspace_settings.name='Non-Color'; nd.image=im; S.render.bake.use_pass_direct=S.render.bake.use_pass_indirect=True; S.render.bake.use_pass_color=False; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='DIFFUSE',use_clear=True,margin=0); q=np.empty(8*270*4,np.float32); im.pixels.foreach_get(q); q=q.reshape(270,8,4)[...,:3]; k=np.ones(9)/9; q=np.stack([[np.convolve(np.pad(q[:,i,c],4,'edge'),k,'valid') for c in range(3)] for i in range(8)]).transpose(2,0,1)
    json.dump([[[round(float(v),3) for v in q[j,i]] for i in(1,3,5,7)] for j in range(0,270,2)],open(R+'/assets/light/street.json','w')); print('PROBE street',q.mean((0,1)),flush=True)
