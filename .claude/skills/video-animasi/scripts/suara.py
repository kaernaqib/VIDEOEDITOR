"""python3 suara.py <folder job> [--baru]
skrip.txt + job.json -> vo.mp3, align.json, vo.wav, job.js, dan cetak masa setiap perkataan.
Suara dijana sekali je (jimat kredit); --baru untuk jana semula lepas skrip berubah.
Key: env ELEVENLABS_API_KEY. Dalam sesi cloud proxy yang isi, jadi tak payah key."""
import base64,json,os,subprocess,sys,urllib.request as u
J=sys.argv[1];p=lambda f:os.path.join(J,f);c=json.load(open(p('job.json'),encoding='utf-8'))
API='https://api.elevenlabs.io/v1/';K=os.environ.get('ELEVENLABS_API_KEY','dummy')
TEMA={ # merah = warna asal
'merah':{},
'hijau':{'css':{'bg':'#128a48','kotak':'#07401f','glow':'rgba(120,230,140,.25)','gelap':'rgba(0,50,22,.6)','kad1':'#0c5a2d','kad2':'#063318','aksen':'#0f7a3f'},'tone':{'red':'#1f9a4d'},'base':{'red':'#58c47c'},'pen':'#0f7a3f','penGaris':'#07401f'},
'oren':{'css':{'bg':'#cf5c0a','kotak':'#5e2503','glow':'rgba(255,190,90,.30)','gelap':'rgba(90,30,0,.6)','kad1':'#8a3a06','kad2':'#4a1c02','aksen':'#c2540a'},'tone':{'red':'#e07b12'},'base':{'red':'#ffb347'},'pen':'#c2540a','penGaris':'#5e2503'},
'biru':{'css':{'bg':'#1257b8','kotak':'#06265a','glow':'rgba(120,190,255,.28)','gelap':'rgba(0,18,60,.6)','kad1':'#0b3a80','kad2':'#051d45','aksen':'#0f4ea8'},'tone':{'red':'#2b78e0'},'base':{'red':'#7db4ff'},'pen':'#0f4ea8','penGaris':'#06265a'}}
if '--baru' in sys.argv or not os.path.exists(p('vo.mp3')):
    t=open(p('skrip.txt'),encoding='utf-8').read().strip()
    r=json.load(u.urlopen(u.Request(API+f"text-to-speech/{c.get('suara','A25nd4FfvMM8RUpuDPmV')}/with-timestamps?output_format=mp3_44100_128",data=json.dumps({'text':t,'model_id':'eleven_v4','language_code':c.get('bahasa','ms')}).encode(),headers={'xi-api-key':K,'Content-Type':'application/json'}),timeout=180))
    open(p('vo.mp3'),'wb').write(base64.b64decode(r['audio_base64']));json.dump(r['alignment'],open(p('align.json'),'w'))
    d=subprocess.run(['curl','-s','-m','90',API+'speech-to-text','-H','xi-api-key: '+K,'-F','model_id=scribe_v2','-F','language_code=msa','-F','file=@'+p('vo.mp3')],capture_output=True,text=True).stdout
    try: print('DENGAR BALIK:',json.loads(d)['text'],'\n')
    except Exception: print('Semakan suara gagal, dengar sendiri:',d[:200])
a=json.load(open(p('align.json')));w=[];x=''
for ch,s0,e0 in zip([*a['characters'],' '],[*a['character_start_times_seconds'],0],[*a['character_end_times_seconds'],0]):
    if ch.isspace():
        if x:w.append({'w':x,'s':round(s,3),'e':round(e,3)})
        x=''
    else:
        if not x:s=s0
        x+=ch;e=e0
for q in w:                                   # sebut lain, eja lain
    for k,v in c.get('eja',{}).items(): q['w']=q['w'].replace(k,v)
subprocess.run(['ffmpeg','-v','error','-y','-i',p('vo.mp3'),'-af','loudnorm=I=-16:TP=-2,aresample=44100','-ac','1',p('vo.wav')],check=True)
g=[];i=0
for k,q in enumerate(w):
    if q['w'][-1] in '.?!"' or (q['w'][-1]==',' and k-i>=4) or k==len(w)-1: g.append({'i':i,'j':k+1});i=k+1
job={'words':w,'groups':g,'dur':round(w[-1]['e']+2.6,1),'theme':TEMA[c.get('tema','merah')],'photo':c.get('photo'),'disc':c.get('disc',''),'kuning':c.get('kuning',[])}
open(p('job.js'),'w',encoding='utf-8').write('const JOB='+json.dumps(job)+';')
print(f"{job['dur']} saat,",len(g),'baris subtitle');print(' '.join(f"{q['w']}@{q['s']}" for q in w))
