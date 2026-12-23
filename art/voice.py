"""Records every line of the game with Piper (tr_TR-dfki-medium, CC BY-NC-SA 4.0: non-commercial).
usage: <piper venv python> art/voice.py <model.onnx> [only=id,id] ; writes assets/voice/*.ogg and assets/voice/voice.json"""
import json,os,sys,subprocess,tempfile,wave,numpy as np,soundfile as sf
from piper import PiperVoice
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=R+'/assets/voice/'; os.makedirs(OUT,exist_ok=True)
V={'omer':(1.24,1.04),'onur':(1.13,1.02),'emre':(1.0,.98),'ghost':(1.13,1.0),'n':(.90,.90),'cafer':(.80,.98),'kantinci':(.86,1.06),'elif':(1.46,1.0),'mert':(1.33,1.1),'guzin':(1.34,.96),'sedat':(.91,1.0),'zeynep':(1.52,1.05),'can':(1.08,1.02),'burak':(1.20,1.06),'crowd':(1.1,.98),'w6':(1.38,1.0)}
# (id, who, text on the screen, text for the voice when it differs). Lines that already have a recording with the same text are kept.
AND=['Türküm, doğruyum, çalışkanım.','İlkem; küçüklerimi korumak, büyüklerimi saymak, yurdumu, milletimi özümden çok sevmektir.','Ülküm; yükselmek, ileri gitmektir.','Ey büyük Atatürk! Açtığın yolda, gösterdiğin hedefe durmadan yürüyeceğime ant içerim.','Varlığım Türk varlığına armağan olsun.','Ne mutlu Türküm diyene!']
L=[('y1','n','2008. Lise son sınıf. Üçü de on sekizini doldurmuş.','İki bin sekiz. Lise son sınıf. Üçü de on sekizini doldurmuş.'),('y2','emre','Koşun, geç kaldık! Cafer Hoca kürsüde!'),('y3','onur','Of ya... Sabahın köründe sıra mı olunur?','Of ya. Sabahın köründe sıra mı olunur?'),('y4','omer','Arkadan girelim. Görmez.'),
('cafer1','cafer','Günaydın arkadaşlar!'),('crowd1','crowd','Sağ ol!'),('cafer2','cafer','Şimdi hep birlikte... Andımız!','Şimdi hep birlikte, andımız!'),('cafer3','cafer','İyi dersler! Dağılabilirsiniz.'),('cafer4','cafer','Onur! Sen dur bakayım.')]
L+=[('and%d'%(i+1),'elif',t) for i,t in enumerate(AND)]+[('andk%d'%(i+1),'crowd',t) for i,t in enumerate(AND)]
L+=[('kose1','emre','Köşemize kimse dokunmamış. Güzel.'),('kose2','omer','Ders boş! Güzin Hoca gelene kadar takılalım.'),('kose3','onur','Dergi, resim, müzik... Hepsini istiyorum!','Dergi, resim, müzik. Hepsini istiyorum!'),
('dergi1','omer','Yeni sayı! Boş balonu sen doldur.'),('dergi2','omer','Oğlum, çok iyiydi bu!'),('dergi3','emre','Eh. İdare eder.'),('dergi4','omer','Kimse gülmedi Onur.'),
('resim1','omer','Cafer Hoca\'yı çizsene.'),('resim2','emre','Aynısı! Gözlüğü bile kızgın.'),('resim3','omer','Duvara asıyoruz bunu.'),
('muzik1','emre','Yavaş çevir. Cızırtı bitince dur.'),('muzik2','onur','İşte bu! Kutup Işığı!'),('muzik3','omer','Uykusuz Şehir. İçim karardı... Harika.','Uykusuz Şehir. İçim karardı. Harika.'),('muzik4','emre','Paslı Makas! Sesi aç!'),
('dans1','emre','Sıkı durun. Yeni karışık kasetim.'),('dans2','onur','Sıraları çekin, pist açılıyor!'),('dans3','onur','Bu okulda sanata yer yok.'),('dans4','guzin','Yerinize! Ders başlıyor.'),
('para1','onur','Acıktım. Bol mayonezli bir sosisli şart.'),('para2','omer','Sosisli bir buçuk lira. Sende kaç var?'),('para3','onur','Sıfır. Ama yirmi beş kuruş istesem, kim hayır der?'),
('iste1','onur','Yirmi beş kuruşun var mı ya?'),('iste2','onur','Bir yirmi beş kuruş versene. Yarın veririm.'),('iste3','onur','Yirmi beş kuruş lazım. Hayat memat meselesi!'),('iste4','onur','Hocam, yirmi beş kuruşunuz var mı?'),
('elif1','elif','Al. Ama bu son, Onur.'),('can1','can','Bozuğum yok ki... Aa, varmış!','Bozuğum yok ki. Aa, varmış!'),('burak1','burak','Bilirsen veririm. Yedi kere sekiz?'),('burak2','burak','Doğru! Al bakalım.'),('burak3','burak','Elli altı olacaktı! Neyse, al.'),
('mert1','mert','Gol at, vereyim!'),('mert2','mert','Golün hakkı! Al.'),('zeynep1','zeynep','Dans etmişsin. Göster, vereyim.'),('zeynep2','zeynep','Rezaletti. Ama değdi.'),
('sedat1','sedat','Yüz yirmi beşin yüzde yirmisi kaç, Onur?'),('sedat2','sedat','Aferin! Al yirmi beş kuruşunu.'),('sedat3','sedat','Yirmi beş, Onur. Yirmi beş! Al, acıdım.'),
('guzin1','guzin','Önce söyle: herkes mi, herkez mi?'),('guzin2','guzin','Doğru. Al, güle güle harca.'),('guzin3','guzin','Sonu s harfiyle, Onur! Of... Al.','Sonu se harfiyle, Onur! Of. Al.'),
('para4','onur','Yerde yirmi beş kuruş! Şansa bak.'),('para5','onur','Bir buçuk lira tamam! Kantine!'),('sos1','onur','Abi, bir sosisli! Bol mayonezli!'),('sos2','kantinci','Bunların hepsi yirmi beşlik mi?'),('sos3','kantinci','Mayonez senden. Acıma, bas!'),
('sos4','kantinci','Sosis nerede? Mayonezden göremiyorum.'),('sos5','kantinci','Eline sağlık. Güzel oldu.'),('sos6','kantinci','Bu ne cimrilik? Hani bol olacaktı?'),('sos7','onur','Sosislim! Bir ısırık bile almadım!'),('sos8','kantinci','Korkma, saklarım.'),
('tahta1','sedat','Ne oluyor burada?'),('tahta2','emre','Sedat Hoca geliyor!'),
('geri1','omer','Onur! Geri geldin!'),('geri2','onur','Ne güzel görünmüyordum ya...','Ne güzel görünmüyordum ya.'),('geri3','emre','Etkisi bir ders saatiymiş.'),('geri4','omer','Hadi. Karaköy\'den Taksim\'e çıkıyoruz.'),
('yol1','n','O akşam, Karaköy.'),('yol2','omer','Kaç dal kaldı?'),('yol3','emre','Bir.'),('yol4','onur','Bir dal, üç kişi. Dönüyoruz.'),('yol21','onur','Of ya, bu yokuş bitmiyor.'),('yol22','emre','Az kaldı. Kule göründü!'),('yol23','omer','Galata Kulesi. Mola!'),('yol5','emre','Ne gündü be.'),('yol6','omer','Görünmez oldun oğlum. Görünmez!'),('yol7','onur','Bir tek ayakkabılar kaldı. Kırmızı diye laf ediyorlardı.'),
('yol8','emre','Uçan sosisliyi unutmam.'),('yol9','omer','Mezun olunca ne yapacağız?'),('yol10','onur','Grup kurarız. Adı da İksir.'),('yol11','emre','Ben davul çalarım.'),('yol12','omer','Davul çalmayı bilmiyorsun ki.'),('yol13','emre','Öğrenirim. Zaman çok.'),
('yol14','onur','Bu son. Bırakıyorum ben.'),('yol15','omer','Dün de öyle dedin.'),('yol16','kantinci','Simit! Taze simit!'),('yol17','emre','Taksim! Geldik.'),('yol18','onur','Yarın yine çıkalım mı?'),('yol19','omer','Çıkalım.'),('yol20','n','O yokuşu hep birlikte çıktılar.')]
# on a bench on the avenue: marks out of ten for the women who walk by, and one who gives them back
L+=[('puan1','omer','Ayaklarım koptu. Şuraya oturalım.'),('puan2','emre','Geçen kızlara puan verelim mi? Birden ona kadar.'),('puan3','onur','Olur. Bu işte iyiyimdir.'),
('puan4','emre','Vay be. Çok güzeldi.'),('puan5','omer','Gülüşü yeter. Çok tatlı.'),('puan6','onur','Ne kadar zarif ya.'),('puan7','emre','Rock yıldızı gibi. Aşık oldum.'),('puan8','omer','Film yıldızı mıydı o?'),
('puan9','w6','Siz ne yapıyorsunuz burada?'),('puan10','onur','Şey... Puan veriyorduk.','Şey, puan veriyorduk.'),('puan11','w6','Öyle mi? O zaman ben de size vereyim.'),('puan12','w6','Üçünüze toplam... üç!','Üçünüze toplam, üç!'),('puan13','emre','Kişi başı bir.'),('puan14','omer','Kalkın. Taksim\'e gidiyoruz.')]
# arguments: teacher, three answers of Onur, what the teacher says to each. id = set + round + 0..6
ARG=dict(ay=('cafer',[('O kırmızı ayakkabılar ne Onur?',['Ayakkabı hocam. Yürümeye yarıyor.','Siyahlar ıslaktı, yemin ederim.','Of ya! Herkesin ayağına mı bakıyorsunuz?'],['Bana laf yetiştirme!','Üç aydır mı ıslak bunlar?','Of\'lama bana! Of\'lama!']),('Yarın siyah giyeceksin!',['Yarın cumartesi hocam.','Tamam be hocam...','Kırmızı benim kişiliğim!'],['O zaman... pazartesi giyeceksin!','Be mi? Be mi dedin sen?','Kişiliğini de boyarsın!'])]),
gz=('guzin',[('Bu ne gürültü? Burası diskotek mi?',['Hocam bu gürültü değil, sanat.','Ders başlamadı ki ya!','Bas az geldi, değil mi hocam?'],['Sanatını teneffüste yap!','Ya mı? Ya ne demek?','Az gelen senin aklın, Onur!']),('Şiiri ezberledin mi bari?',['Ezberledim ama kendime saklıyorum.','Ezber yaratıcılığı öldürüyor hocam.','Hangi şiiri ya?'],['Ben de notunu kendime saklarım.','Ben de sözlü notunu öldürürüm!','Hangi mi? Otur! Sıfır!'])]),
kt=('cafer',[('Kantin kapandı! Herkes sınıfa!',['Parasını verdim ama!','Bir ısırık hocam. Tek ısırık!','Bu insan haklarına aykırı!'],['Para bende geçmez! Sınıfa!','Isırığını evde alırsın!','Zil çaldı, haklar bitti!'])]),
sd=('sedat',[('Tahtadaki bu ne? Küp mü, çorba mı?',['Siz anlamazsınız hocam. İleri seviye.','Matematik işte. Sizin işiniz bu.','Emre yazdı. Ben geçiyordum.'],['On beş yıldır hocayım ben!','Benim işim buysa, senin işin ne?','Bir derslerden geçemiyorsun zaten!']),('Yarın sözlüye kalkıyorsun.',['Yine mi ben ya?!','Yarın beni göremezsiniz hocam.','Bu hayatta ne işime yarayacak?'],['Yine sen! Hep sen!','Göreceğiz bakalım.','Sosisli alırken anlarsın.'])]))
for k,(who,rs) in ARG.items():
    for r,(q,a,b) in enumerate(rs): L+=[(f'{k}{r+1}0',who,q)]+[(f'{k}{r+1}{i+1}','onur',t) for i,t in enumerate(a)]+[(f'{k}{r+1}{i+4}',who,t) for i,t in enumerate(b)]
# the toast of the film is a sosisli now
L+=[('omer3','omer','Bir düşünsene! Görünmez olursak sınav sorularına bakarız. Kantinden de bol mayonezli sosisli alırız!'),('onur2','onur','Bol mayonezli mi? Tamam, ben varım.'),('emre12','emre','Kantinde sosisli bitmeden gidelim mi?'),('m12','mert','Sosisli bitiyor, koşun!'),('g5','ghost','Şimdi sıra sosislimde. Parasını verdim sonuçta!'),('g6','ghost','Hâlâ sıcak! Mayonezi de bol!','Hala sıcak! Mayonezi de bol!'),('k1','kantinci','Sosisli nereye gitti yahu?!','Sosisli nereye gitti yahu?'),('e2','emre','Ömer... Şu sosisli uçuyor.','Ömer. Şu sosisli uçuyor.'),('e3','omer','Boş ver. Ye sosislini.')]
old=json.load(open(OUT+'voice.json',encoding='utf-8')); res={k:dict(v,who={'hoca':'cafer'}.get(v['who'],v['who'])) for k,v in old.items()}
lines=[dict(id=q[0],who=q[1],text=q[2],say=(q[3] if len(q)>3 else q[2]).replace('...','.').replace('?!','?')) for q in L if not(q[0] in old and old[q[0]]['text']==q[2] and os.path.exists(OUT+q[0]+'.ogg'))]
voice=PiperVoice.load(sys.argv[1]); tmp=tempfile.mkdtemp()
TR='silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse'
def crowd(l):
    """the whole yard: sixteen voices of different heights, not quite together"""
    r=np.random.default_rng(3); raw=f'{tmp}/c.wav'; X=[]
    for i in range(16):
        if i<6: w=wave.open(raw,'wb'); voice.synthesize_wav(l['say'],w); w.close(); src=wave.open(raw).getframerate(); base=f'{tmp}/c{i}.wav'; os.replace(raw,base)
        k=r.uniform(.92,1.5); X.append(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{tmp}/c{i%6}.wav','-af',f'asetrate={int(src*k)},aresample=32000,atempo={max(.5,.98/k):.4f},{TR}','-ar','32000','-ac','1','-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,np.float32))
    m=int(np.median([len(x) for x in X])); o=np.zeros(m+9600)
    for x in X: x=np.interp(np.linspace(0,1,m),np.linspace(0,1,len(x)),x) if abs(len(x)/m-1)<.12 else x[:m]; d=int(r.uniform(0,1300)); o[d:d+len(x)]+=x[:len(o)-d]*r.uniform(.5,1)
    e=np.exp(-np.arange(9600)/2600)*r.normal(0,1,9600); e/=np.sqrt((e**2).sum()); return (o+.55*np.convolve(o,e)[:len(o)])

for l in lines:
    if l['who']=='crowd': x=crowd(l); r_=np.sqrt(np.mean(x**2)); x=np.tanh(x*.13/r_*1.3)/1.3
    else: x=None
    raw=f'{tmp}/r.wav'
    if x is None:
      raw=f'{tmp}/r.wav'; w=wave.open(raw,'wb'); voice.synthesize_wav(l.get('say',l['text']),w) if hasattr(voice,'synthesize_wav') else voice.synthesize(l.get('say',l['text']),w); w.close(); rate=wave.open(raw).getframerate(); k,t=V[l['who']]; t*=l.get('tempo',1)
      f=[f'asetrate={int(rate*k)}','aresample=32000',f'atempo={max(.5,t/k):.4f}',TR]+(['aecho=0.8:0.7:90|180:0.28|0.14'] if l['who']=='ghost' else [])
      pcm=subprocess.run(['ffmpeg','-v','error','-i',raw,'-af',','.join(f),'-ar','32000','-ac','1','-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout; x=np.frombuffer(pcm,np.float32).copy(); q=640; r=np.array([np.sqrt(np.mean(x[i:i+q]**2)) for i in range(0,max(1,len(x)-q),q)]); x*=.12/r[r>r.max()*.25].mean(); x=np.tanh(x*1.4)/1.4; x/=max(1,np.abs(x).max()/.92)
    sf.write(OUT+l['id']+'.ogg',x.astype(np.float32),32000,format='OGG',subtype='VORBIS')
    s=1600; e=np.array([np.sqrt(np.mean(x[i:i+s]**2)) for i in range(0,len(x),s)]); e=np.clip(e/(np.percentile(e,92)+1e-9),0,1); res[l['id']]=dict(who=l['who'],text=l['text'],dur=round(len(x)/32000,3),env=[round(float(v),2) for v in e])
json.dump(res,open(OUT+'voice.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print(len(res),'lines',round(sum(v['dur'] for v in res.values())),'s')
