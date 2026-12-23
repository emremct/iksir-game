"""Cuts the recordings of the actors' lines (made with ElevenLabs, eleven_v4, from art/lines.py) into one file per line.
usage: <python with numpy and soundfile> art/voice.py <folder with takes.json and raw/*.mp3> ; writes assets/voice/*.ogg and voice.json.
The lines of the crowd keep the recording they have (Piper, tr_TR-dfki-medium, many voices at once)."""
import json,os,re,sys,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from lines import L
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=R+'/assets/voice/'; T=sys.argv[1]+'/'; SR=44100; HZ=32000
old=json.load(open(OUT+'voice.json',encoding='utf-8')); res={}
key=lambda t: re.sub(r'[^a-zçğıöşü]','',re.sub(r'\[[^\]]*\]','',t).replace('İ','i').replace('I','ı').lower().replace('â','a').replace('î','i'))
SOUND=('laugh','sigh','chuckle')
bank={}
for t in json.load(open(T+'takes.json',encoding='utf-8')):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f"{T}raw/{t['id']}.mp3",'-ar',str(SR),'-ac','1','-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,np.float32)
    q=SR//200; e=np.array([np.sqrt(np.mean(x[i:i+q]**2)) for i in range(0,len(x)-q,q)]); e=np.convolve(e,np.ones(7)/7,'same')
    W=t['words']; k=0; spans=[]
    # tags with a space inside come as several words: walk the text of the prompt and the words together
    for line in t['prompt'].split('\n\n'):
        need=len(line.split()); w=W[k:k+need]; k+=need
        inside=False; talk=[]; head=None
        for a,s in zip(w,line.split()):
            if s.startswith('['): inside=True; head=a if s.startswith(tuple('['+q for q in SOUND)) else head
            if not inside: talk.append((s,a))
            if s.endswith(']'): inside=False
        assert talk and all(s==a['text'] for s,a in zip(line.split(),w)),(line,[a['text'] for a in w])
        spans.append((line,(head or talk[0][1])['start'],talk[-1][1]['end'],talk[0][1]['start']))
    assert k==len(W),(k,len(W))
    def quiet(a,b): # the most silent moment between two lines
        i=max(0,int(a*200)); j=max(i+1,int(b*200)); return (i+int(np.argmin(e[i:j])))/200
    cut=[0.]+[quiet(spans[i][2]-.06,spans[i+1][1]+.10) for i in range(len(spans)-1)]+[len(x)/SR]
    for i,sp in enumerate(spans): bank[key(sp[0])]=(x[int(cut[i]*SR):int(cut[i+1]*SR)],t['voice'],sp)
miss=[]
for l in L:
    id_,who,text,say=l[0],l[1],l[2],l[-1]
    if who=='crowd': res[id_]=old[id_]; continue
    k=key(say)
    if k not in bank: miss.append((id_,say)); continue
    x=bank[k][0].copy()
    th=np.abs(x).max()*.018; on=np.flatnonzero(np.convolve(np.abs(x),np.ones(200)/200,'same')>th); x=x[max(0,on[0]-int(.03*SR)):min(len(x),on[-1]+int(.10*SR))]
    n=int(.012*SR); x[:n]*=np.linspace(0,1,n); n=min(len(x)//3,int(.05*SR)); x[-n:]*=np.linspace(1,0,n)
    f=['highpass=f=75']+(['aecho=0.8:0.6:70|150:0.24|0.12'] if who=='ghost' else [])
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',','.join(f),'-ar',str(HZ),'-ac','1','-f','f32le','-'],input=x.astype(np.float32).tobytes(),stdout=subprocess.PIPE,check=True).stdout,np.float32).copy()
    q=640; r=np.array([np.sqrt(np.mean(x[i:i+q]**2)) for i in range(0,max(1,len(x)-q),q)]); x*=.12/r[r>r.max()*.25].mean(); x=np.tanh(x*1.4)/1.4; x/=max(1,np.abs(x).max()/.92)
    sf.write(OUT+id_+'.ogg',x.astype(np.float32),HZ,format='OGG',subtype='VORBIS')
    s=1600; e=np.array([np.sqrt(np.mean(x[i:i+s]**2)) for i in range(0,len(x),s)]); e=np.clip(e/(np.percentile(e,92)+1e-9),0,1); res[id_]=dict(who=who,text=text,dur=round(len(x)/HZ,3),env=[round(float(v),2) for v in e])
assert not miss,miss
json.dump(res,open(OUT+'voice.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print(len(res),'lines',round(sum(v['dur'] for v in res.values())),'s')
r=sorted((len(re.sub(r'\W','',v['text']))/v['dur'],k,v['dur'],v['text']) for k,v in res.items() if v['who']!='crowd'); print(r[:8]); print(r[-8:])
