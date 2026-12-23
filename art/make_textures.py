"""Prepares the tiling textures (from Poly Haven, CC0) and draws the signs/posters atlas. Run with any Python that has Pillow + numpy.
usage: python art/make_textures.py <polyhaven download dir>"""
import sys,os,math,random,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
PH=sys.argv[1]; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=R+'/assets/textures/'; os.makedirs(OUT,exist_ok=True)
F='/System/Library/Fonts/Supplemental/'
def ph(n,k='Diffuse',s=1024): return Image.open(f'{PH}/tex/{n}_{k}.jpg').convert('RGB').resize((s,s),Image.LANCZOS)
def arr(i): return np.asarray(i).astype(np.float32)/255
def save(a,n,q=90): Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(OUT+n,quality=q)
def detail(n,amt=1.0,sat=0.0,s=1024):
    """texture divided by its mean: a neutral detail map around 0.5 grey, tinted later in the shader"""
    a=arr(ph(n,s=s)); g=a.mean(2,keepdims=True); a=g+(a-g)*sat; a=a/a.mean((0,1),keepdims=True); return np.clip(.62*(1+(a-1)*amt),0,1)
save(detail('beige_wall_001',1.2),'wall.jpg'); save(detail('plastered_wall',1.0),'plaster.jpg'); save(detail('terrazzo_tiles',.8,.25),'floor.jpg')
save(arr(ph('oak_wood_planks'))*1.05,'oak.jpg'); save(arr(ph('plywood'))**.9*1.15,'ply.jpg'); save(detail('clean_asphalt',.9),'asphalt.jpg'); save(detail('concrete_pavers',.8,.4),'pavers.jpg'); save(detail('cobblestone_floor_04',1.0,.3),'cobble.jpg')
save(detail('square_tiled_wall',.0),'white.jpg') if 0 else None
for n,o in (('beige_wall_001','wall'),('terrazzo_tiles','floor'),('oak_wood_planks','oak'),('fabric_pattern_07','cloth'),('plastered_wall','plaster'),('cobblestone_floor_04','cobble')):
    ph(n,'nor_gl',512).save(OUT+o+'_n.jpg',quality=90)
# ---- atlas 2048: rects are written to art/atlas.json in pixels
S=2048; im=Image.new('RGB',(S,S),(236,230,214)); d=ImageDraw.Draw(im); rects={}
fnt=lambda s,n='Arial Bold.ttf': ImageFont.truetype(F+n,s)
def cell(name,x,y,w,h,bg): rects[name]=(x,y,w,h); d.rectangle((x,y,x+w-1,y+h-1),fill=bg); return x,y,w,h
def ctext(x,y,w,t,f,c): b=d.textbbox((0,0),t,font=f); d.text((x+(w-(b[2]-b[0]))/2-b[0],y),t,font=f,fill=c)
# flag
x,y,w,h=cell('flag',0,0,768,512,(214,20,32)); G=h
d.ellipse((x+G*.5-G*.25,y+G*.5-G*.25,x+G*.5+G*.25,y+G*.5+G*.25),fill='white'); d.ellipse((x+G*.5625-G*.2,y+G*.5-G*.2,x+G*.5625+G*.2,y+G*.5+G*.2),fill=(214,20,32))
cx,cy,r=x+G*.8208,y+G*.5,G*.125; d.polygon([(cx-(r if i%2==0 else r*.382)*math.cos(i*math.pi/5),cy+(r if i%2==0 else r*.382)*math.sin(i*math.pi/5)) for i in range(10)],fill='white')
# framed anthem page (only the title, the text is suggested by lines)
x,y,w,h=cell('mars',768,0,384,512,(247,242,228)); d.rectangle((x+14,y+14,x+w-15,y+h-15),outline=(150,30,35),width=6); ctext(x,y+36,w,'İSTİKLÂL MARŞI',fnt(34,'Times New Roman Bold.ttf'),(140,25,30))
random.seed(3)
for i in range(10):
    for c in range(2):
        for k in range(4): 
            if i*4+k<36: yy=y+98+i*39+k*8; d.line((x+40+c*160,yy,x+40+c*160+random.randint(95,140),yy),fill=(90,80,80),width=2)
# calendar / periodic table / map / notices
x,y,w,h=cell('periodic',1152,0,896,512,(240,240,236)); ctext(x,y+14,w,'ELEMENTLERİN PERİYODİK TABLOSU',fnt(34),(30,50,90)); cols=[(240,140,130),(250,200,120),(170,210,240),(170,220,170),(220,190,235),(250,240,150)]
el='H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn'.split()
pos=[(0,0),(17,0)]+[(c,1) for c in (0,1,12,13,14,15,16,17)]+[(c,2) for c in (0,1,12,13,14,15,16,17)]+[(c,r) for r in (3,4,5) for c in range(18)]
for i,(c,r) in enumerate(pos): X=x+25+c*47; Y=y+70+r*66; d.rectangle((X,Y,X+44,Y+62),fill=cols[0 if c==0 else 1 if c==1 else 2 if c<12 else 3 if c<16 else 4 if c==16 else 5],outline=(90,90,90)); d.text((X+7,Y+18),el[i],font=fnt(22),fill=(30,30,40))
x,y,w,h=cell('map',0,512,768,448,(158,200,226))
land=[(60,200),(110,130),(170,150),(230,120),(330,135),(430,95),(540,120),(650,110),(715,170),(700,240),(720,300),(640,310),(560,330),(470,325),(440,360),(400,330),(320,345),(230,350),(160,330),(110,290),(95,240)]
d.polygon([(x+a,y+b) for a,b in land],fill=(214,205,150),outline=(120,100,60)); d.polygon([(x+20,y+90),(x+90,y+70),(x+120,y+110),(x+60,y+150)],fill=(214,205,150),outline=(120,100,60)); im2=im.crop((x,y,x+w,y+h)).filter(ImageFilter.GaussianBlur(1)); im.paste(im2,(x,y)); d=ImageDraw.Draw(im)
for i in range(60):
    a,b=random.randint(120,680),random.randint(150,310); 
    if im.getpixel((x+a,y+b))[0]>200: d.ellipse((x+a-26,y+b-11,x+a+26,y+b+11),fill=random.choice([(190,160,100),(160,185,120),(205,185,120),(176,140,90)]))
ctext(x,y+18,w,'TÜRKİYE FİZİKİ HARİTASI',fnt(32),(40,40,60)); ctext(x+60,y+395,w,'A K D E N İ Z',fnt(20),(60,100,140)); ctext(x,y+62,w,'K A R A D E N İ Z',fnt(20),(60,100,140))
# kantin sign + menu, year 2008 prices in YTL
x,y,w,h=cell('kantin',768,512,768,192,(196,38,32)); ctext(x,y-10,w,'KANTİN',fnt(140,'Arial Black.ttf'),(255,246,220))
x,y,w,h=cell('menu',1536,512,512,640,(38,44,42)); ctext(x,y+22,w,'FİYAT LİSTESİ',fnt(46,'Chalkduster.ttf'),(250,236,170))
for i,(a,b) in enumerate([('Sosisli','1,50'),('Mayonez','bol!'),('Simit','0,50'),('Ayran','0,75'),('Kola','1,00'),('Çay','0,35'),('Gofret','0,40')]): d.text((x+34,y+112+i*66),a,font=fnt(36,'Chalkduster.ttf'),fill=(238,238,230)); d.text((x+378,y+112+i*66),b,font=fnt(36,'Chalkduster.ttf'),fill=(160,230,170))
ctext(x,y+584,w,'YTL · Veresiye yok!',fnt(28,'Chalkduster.ttf'),(240,150,140))
x,y,w,h=cell('lise',768,704,768,128,(250,248,240)); ctext(x,y+4,w,'GAZİOSMANPAŞA',fnt(62),(150,24,30)); ctext(x,y+72,w,'ANADOLU LİSESİ',fnt(42),(150,24,30))
for i,t in enumerate(['10-A','9-B','ÖĞRETMENLER ODASI','WC','LABORATUVAR','MÜDÜR YRD.']): x,y,w,h=cell('door%d'%i,768+(i%3)*256,832+(i//3)*64,256,64,(28,62,120)); ctext(x,y+(12 if len(t)<8 else 20),w,t,fnt(34 if len(t)<8 else 19),(255,255,255))
# notice sheets
P=[('SESSİZ OLALIM',(255,240,150)),('GEZİ KULÜBÜ',(190,225,250)),('SINAV TAKVİMİ',(250,250,245)),('SATRANÇ',(250,205,205)),('KAYIP KALEM',(215,245,205)),('BİLİM FUARI',(230,215,250))]
for i,(t,c) in enumerate(P):
    x,y,w,h=cell('note%d'%i,(i%3)*256,960+(i//3)*320,256,320,c); ctext(x,y+22,w,t,fnt(24),(50,40,60))
    if i==2:
        for r in range(6): d.line((x+20,y+80+r*36,x+236,y+80+r*36),fill=(120,120,120),width=2)
        for q in range(4): d.line((x+20+q*72,y+80,x+20+q*72,y+260),fill=(120,120,120),width=2)
    elif i==5: d.polygon([(x+110,y+90),(x+146,y+90),(x+146,y+150),(x+196,y+260),(x+60,y+260),(x+110,y+150)],outline=(80,60,120),fill=(240,240,255)); d.polygon([(x+92,y+190),(x+164,y+190),(x+194,y+256),(x+64,y+256)],fill=(110,220,120))
    elif i==3:
        for a in range(6):
            for b in range(6): d.rectangle((x+50+a*26,y+90+b*26,x+75+a*26,y+115+b*26),fill=(60,50,60) if (a+b)%2 else (250,250,250))
    else:
        for r in range(7): d.line((x+28,y+80+r*28,x+28+random.randint(120,200),y+80+r*28),fill=(100,90,110),width=3)
# exam paper, cup label, cola label, chalk box
x,y,w,h=cell('exam',768,960,384,512,(252,251,246)); ctext(x,y+18,w,'MATEMATİK SINAVI',fnt(32),(30,30,40)); ctext(x,y+58,w,'SORULAR · GİZLİ',fnt(24),(190,30,30))
for q in range(5):
    Y=y+104+q*78; d.text((x+22,Y),'%d)'%(q+1),font=fnt(24),fill=(30,30,40)); d.line((x+60,Y+14,x+330,Y+14),fill=(80,80,90),width=3); d.line((x+60,Y+32,x+random.randint(180,300),Y+32),fill=(80,80,90),width=3); [d.ellipse((x+62+k*62,Y+46,x+76+k*62,Y+60),outline=(80,80,90),width=2) for k in range(4)]
x,y,w,h=cell('cup',1152,960,384,256,(250,250,248)); ctext(x,y+58,w,'görünmezlik',fnt(54,'Bradley Hand Bold.ttf'),(40,45,90)); ctext(x,y+118,w,'iksiri',fnt(64,'Bradley Hand Bold.ttf'),(40,45,90))
x,y,w,h=cell('cola',1152,1216,384,256,(198,24,30)); ctext(x,y+52,w,'KOLA',fnt(120,'Arial Rounded Bold.ttf'),(255,255,255)); d.arc((x-60,y+110,x+w+60,y+330),200,340,fill=(255,255,255),width=10)
x,y,w,h=cell('chalk',1536,1152,256,160,(70,110,180)); ctext(x,y+28,w,'TEBEŞİR',fnt(46),(255,255,255)); ctext(x,y+92,w,'100 adet',fnt(28),(230,240,255))
x,y,w,h=cell('white',1792,1152,256,160,(245,245,242))
# book spines and covers
for i in range(16):
    c=random.choice([(170,50,45),(40,80,140),(50,120,80),(200,150,50),(110,70,130),(60,60,70),(190,95,50)]); x,y,w,h=cell('book%d'%i,1536+(i%8)*64,1312+(i//8)*144,64,144,c); d.rectangle((x+8,y+16,x+55,y+56),fill=tuple(min(255,v+70) for v in c)); d.line((x+8,y+124,x+55,y+124),fill=(240,220,160),width=4)
# soft drinks front for the fridge, shelf boxes
for i,(t,c) in enumerate([('GOFRET',(120,60,30)),('CİPS',(240,180,30)),('BİSKÜVİ',(230,200,150)),('SAKIZ',(60,170,200))]): x,y,w,h=cell('box%d'%i,(i%4)*192,1600,192,192,c); ctext(x,y+64,w,t,fnt(34,'Arial Black.ttf'),(255,255,255)); d.rectangle((x+10,y+10,x+w-11,y+h-11),outline=(255,255,255),width=4)
# blackboard (dusty green)
bb=np.zeros((448,1280,3),np.float32)+np.array([.105,.235,.185]); rng=np.random.default_rng(2)
no=np.asarray(Image.fromarray((rng.random((14,40))*255).astype(np.uint8)).resize((1280,448),Image.BICUBIC)).astype(np.float32)/255; st=np.asarray(Image.fromarray((rng.random((448,30))*255).astype(np.uint8)).resize((1280,448),Image.BICUBIC)).astype(np.float32)/255
bb+=((no*.55+st*.25)**2*.13)[...,None]; im.paste(Image.fromarray((np.clip(bb,0,1)*255).astype(np.uint8)),(768,1600)); rects['board']=(768,1600,1280,448)
x,y,w,h=cell('clockface',0,1792,256,256,(250,250,248)); d.ellipse((x+4,y+4,x+251,y+251),outline=(30,30,30),width=8)
for i in range(12): a=i*math.pi/6; d.line((x+128+100*math.sin(a),y+128-100*math.cos(a),x+128+112*math.sin(a),y+128-112*math.cos(a)),fill=(20,20,20),width=7)
d.line((x+128,y+128,x+170,y+70),fill=(20,20,20),width=10); d.line((x+128,y+128,x+128,y+34),fill=(20,20,20),width=6)
im.save(OUT+'atlas.png'); import json; json.dump({k:[a/S,1-(b+h)/S,w_/S,h/S] for k,(a,b,w_,h) in rects.items()},open(R+'/art/atlas.json','w'))
# ---- foliage card: leaf cluster with alpha
L=512*2; lf=Image.new('RGBA',(L,L),(70,110,40,0)); random.seed(8)
def leaf(im,cx,cy,l,a,c):
    n=14; pts=[]
    for s in (1,-1):
        for i in range(n+1):
            t=i/n if s==1 else 1-i/n; wd=.23*l*math.sin(math.pi*t**.8)*s; px,py=l*t,wd; pts.append((cx+px*math.cos(a)-py*math.sin(a),cy+px*math.sin(a)+py*math.cos(a)))
    dd=ImageDraw.Draw(im); dd.polygon(pts,fill=c+(255,)); dd.line((cx,cy,cx+l*.95*math.cos(a),cy+l*.95*math.sin(a)),fill=tuple(min(255,int(v*1.25)) for v in c)+(255,),width=3)
for i in range(330):
    r=math.sqrt(random.random())*L*.37; a=random.random()*6.283; k=.55+.45*i/330+random.uniform(-.08,.08); leaf(lf,L/2+r*math.cos(a),L/2+r*math.sin(a),random.uniform(80,125),a+random.uniform(-1.1,1.1),(int(118*k),int(158*k),int(58*k)))
a=np.asarray(lf).copy(); bg=np.asarray(lf.convert('RGB').filter(ImageFilter.GaussianBlur(20))); m=a[...,3]<128; a[m,:3]=(74,104,38); Image.fromarray(a).resize((512,512),Image.LANCZOS).save(OUT+'leaves.png')
print('ok',sorted(os.listdir(OUT)))
