"""Ambil balik VO asal dari history ElevenLabs (tiada kredit baru) + masa perkataan dengan torchaudio MMS_FA.
JANGAN jalankan doc_reel.py tanpa cache dulu: dia akan jana VO baru dan guna kredit.
usage: vo_from_history.py doc_plan.json <folder tts_cache>   (doc_reel.py --work X guna X/../tts_cache)
Perlu: torch torchaudio librosa. Diuji 25 Dis 2026: beza median ~5 ms berbanding masa ElevenLabs."""
import sys,json,re,hashlib,urllib.request,os,numpy as np,torch,torchaudio,librosa,glob
torch.set_num_threads(3)
M=re.compile(r"\{([^|{}]+)\|([^{}]+)\}")
p=json.load(open(sys.argv[1]));H=[];q=''
while True:
    d=json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.elevenlabs.io/v1/history?page_size=200&voice_id={p['voice']}"+q,headers={'xi-api-key':'proxy'}),timeout=60))
    H+=d['history']
    if not d.get('has_more'):break
    q='&start_after_history_item_id='+d['last_history_item_id']
H.sort(key=lambda h:h['date_unix'])     # rakaman paling awal = yang asal
B=torchaudio.pipelines.MMS_FA;mod=B.get_model();tk=B.get_tokenizer();al=B.get_aligner()
def words(f,text):
    y,_=librosa.load(f,sr=16000);ws=[(m.group(),m.start()) for m in re.finditer(r'\S+',text)]
    cl=[re.sub(r"[^a-z']",'',w.lower()) or '*' for w,_ in ws]
    with torch.inference_mode(): e,_=mod(torch.tensor(y)[None])
    sp=al(e[0],tk(cl));k=len(y)/16000/e.shape[1]
    return [(w,i,s[0].start*k,s[-1].end*k) for (w,i),s in zip(ws,sp)]
def K(w): return hashlib.sha1(json.dumps([w,p['voice'],p['model'],p['voice_settings']],sort_keys=True).encode()).hexdigest()[:16]
OUT=sys.argv[2];os.makedirs(OUT,exist_ok=True)
for q in p['parts']:
    for b in q['beats']:
        if 'vo' not in b: continue
        w=M.sub(r'\2',b['vo']);k=K(w);o=f'{OUT}/{k}.mp3'
        h=[h for h in H if (h.get('text') or '').strip()==w.strip()][0]
        if not os.path.exists(o):
            open(o,'wb').write(urllib.request.urlopen(urllib.request.Request(f"https://api.elevenlabs.io/v1/history/{h['history_item_id']}/audio",headers={'xi-api-key':'proxy'}),timeout=60).read())
        g=words(o,w);S=[0]*len(w);E=[0]*len(w)
        for x,i,a,c in g:
            n=len(x)
            for j in range(n):S[i+j]=round(a+(c-a)*j/n,3);E[i+j]=round(a+(c-a)*(j+1)/n,3)
        json.dump(dict(characters=list(w),character_start_times_seconds=S,character_end_times_seconds=E),open(f'{OUT}/{k}.json','w'))
        print(q['id'],k,len(g),'kata, akhir %.2f'%g[-1][3])
