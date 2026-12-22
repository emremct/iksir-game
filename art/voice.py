"""Records every line of the game with Piper (tr_TR-dfki-medium, CC BY-NC-SA 4.0: non-commercial).
usage: <piper venv python> art/voice.py <model.onnx> <film script.json> ; writes assets/voice/*.ogg and assets/voice/voice.json"""
import json,os,sys,subprocess,tempfile,wave,numpy as np,soundfile as sf
from piper import PiperVoice
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=R+'/assets/voice/'; os.makedirs(OUT,exist_ok=True)
film=json.load(open(sys.argv[2],encoding='utf-8'))['lines']; V={'omer':(1.24,1.04),'onur':(1.13,1.02),'emre':(1.0,.98),'ghost':(1.13,1.0),'n':(.90,.90),'hoca':(.80,.98),'kantinci':(.86,1.06),'elif':(1.46,1.0),'mert':(1.33,1.1)}
new=[(a,b,c,d) for a,b,c,d in [
 ('m1','omer','Tamam, önce malzemeler. İki kola, tebeşir tozu, silgi kırıntısı... Bir de bardak!',None),('m2','emre','Ben formülü tahtada hesaplarım. Sen topla gel.',None),('m3','onur','Kolanın biri bahçede. Dün bankta unutmuştum.',None),
 ('m4','omer','Tebeşir tozu tamam.',None),('m5','omer','Silgi kırıntısı... Kimin bunlar ya?','Silgi kırıntısı. Kimin bunlar ya?'),('m6','kantinci','Bardak mı? Al oğlum, al.',None),('m7','kantinci','Kola bir lira. Veresiye yok!',None),('m8','omer','Abi, bilim için...','Abi, bilim için.'),('m9','kantinci','Of... İyi, al bakalım.','Of. İyi, al bakalım.'),
 ('m10','omer','Biraz ısınmış ama olur.',None),('m11','elif','Siz yine ne karıştırıyorsunuz?',None),('m12','mert','Tost bitiyor, koşun!',None),('m13','hoca','Koridorda koşmak yok!',None),('m14','omer','Hepsi tamam! Sınıfa dönelim.',None),
 ('f1','emre','Sıra bende. Formülü yazıyorum.',None),('f2','emre','Yok, yok... Silelim bunu.','Yok, yok. Silelim bunu.'),('f3','emre','Oldu! Matematikten geçerim artık.',None),('x1','onur','Oldu galiba. Fokurduyor!',None),
 ('g1','ghost','Dur bir dakika... Kimse beni göremiyor!','Dur bir dakika. Kimse beni göremiyor!'),('g2','ghost','Önce sınav soruları. Öğretmenler odası koridorun sonunda.',None),('g3','ghost','Biri bakarken kıpırdamam. Ben sadece bir çift ayakkabıyım.',None),('g4','ghost','Sınav soruları! Ama hiçbir şey anlamadım.',None),('g5','ghost','Şimdi sıra bedava tostta!',None),('g6','ghost','Hâlâ sıcak! Nefis!','Hala sıcak! Nefis!'),
 ('h1','hoca','Kimin bu ayakkabılar?!','Kimin bu ayakkabılar?'),('h2','hoca','Hayırdır inşallah... Ayakkabı yürüyor!','Hayırdır inşallah. Ayakkabı yürüyor!'),('h3','hoca','Burada bir ses vardı sanki...','Burada bir ses vardı sanki.'),('k1','kantinci','Tost nereye gitti yahu?!','Tost nereye gitti yahu?'),
 ('e1','n','Ama Onur görünmezliğin tadını çıkarır.',None),('e2','emre','Ömer... Şu tost uçuyor.','Ömer. Şu tost uçuyor.'),('e3','omer','Boş ver. Ye tostunu.',None)]]
lines=[dict(l) for l in film]+[dict(id=a,who=b,text=c,**({'say':d} if d else {})) for a,b,c,d in new]
voice=PiperVoice.load(sys.argv[1]); tmp=tempfile.mkdtemp(); res={}
TR='silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse'
for l in lines:
    raw=f'{tmp}/r.wav'; w=wave.open(raw,'wb'); voice.synthesize_wav(l.get('say',l['text']),w) if hasattr(voice,'synthesize_wav') else voice.synthesize(l.get('say',l['text']),w); w.close(); rate=wave.open(raw).getframerate(); k,t=V[l['who']]; t*=l.get('tempo',1)
    f=[f'asetrate={int(rate*k)}','aresample=32000',f'atempo={max(.5,t/k):.4f}',TR]+(['aecho=0.8:0.7:90|180:0.28|0.14'] if l['who']=='ghost' else [])
    pcm=subprocess.run(['ffmpeg','-v','error','-i',raw,'-af',','.join(f),'-ar','32000','-ac','1','-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout; x=np.frombuffer(pcm,np.float32).copy(); q=640; r=np.array([np.sqrt(np.mean(x[i:i+q]**2)) for i in range(0,max(1,len(x)-q),q)]); x*=.12/r[r>r.max()*.25].mean(); x=np.tanh(x*1.4)/1.4; x/=max(1,np.abs(x).max()/.92)
    sf.write(OUT+l['id']+'.ogg',x.astype(np.float32),32000,format='OGG',subtype='VORBIS')
    s=1600; e=np.array([np.sqrt(np.mean(x[i:i+s]**2)) for i in range(0,len(x),s)]); e=np.clip(e/(np.percentile(e,92)+1e-9),0,1); res[l['id']]=dict(who=l['who'],text=l['text'],dur=round(len(x)/32000,3),env=[round(float(v),2) for v in e])
json.dump(res,open(OUT+'voice.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print(len(res),'lines',round(sum(v['dur'] for v in res.values())),'s')
