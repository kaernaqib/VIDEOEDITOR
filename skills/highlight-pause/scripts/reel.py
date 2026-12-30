"""Reel gaya highlight-pause. Jalankan dari folder projek yang ada reel.json:
  reel.py transkrip      klip -> words.json (betulkan ejaan) + words.txt untuk dibaca
  reel.py potong         footage + suara -> base.mov, tl.json; semak setiap sambungan
  reel.py broll          render babak B-roll (reel.json: broll)
  reel.py bunyi          muzik + SFX -> mix.wav
  reel.py still 1.5,"211:13.2"   helaian frame cepat -> still.jpg
  reel.py semua [out.mp4]        potong, broll, bunyi, render, semak"""
import sys,os,json,subprocess,shutil,wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.stdout.reconfigure(encoding='utf8'); K=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,K)
from masa import *
PY=sys.executable
def transkrip(model='small'):
    from faster_whisper import WhisperModel
    C=cfg(); m=WhisperModel(model,compute_type='int8',cpu_threads=max(2,(os.cpu_count() or 4)-2)); out=[]; txt=[]
    if os.path.exists('words.json'): raise SystemExit('words.json dah ada (mungkin dah dibetulkan). Alih atau padam dulu kalau nak buat semula.')
    for c,k in C['clips'].items():
        a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',k['path'],'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
        for s in m.transcribe(a,language=C.get('bahasa','ms'),word_timestamps=True,beam_size=5)[0]:
            txt.append(f'[{c}] '+' '.join(f'{w.word.strip()}@{w.start:.2f}-{w.end:.2f}' for w in s.words)); out+=[dict(w=w.word.strip(),c=c,s=round(float(w.start),2),e=round(float(w.end),2)) for w in s.words]
    json.dump(out,open('words.json','w',encoding='utf8'),ensure_ascii=False,indent=0); open('words.txt','w',encoding='utf8').write('\n'.join(txt)); print('\n'.join(txt)); print('-> words.json: tinggalkan hanya perkataan yang dipakai, ikut susunan segs, dan betulkan ejaan')
def potong():
    import potong as p; return p.main()
def broll():
    import cv2
    C=cfg(); T=tl(); M=Masa(T); END=T['total']+C.get('penutup',0); J=[]; os.makedirs('broll',exist_ok=True)
    for b in C.get('broll',[]):
        n=round((END if b['e']=='tamat' else M(b['e']))*FPS)-round(M(b['s'])*FPS); assert n>0,b
        if b.get('fail'): subprocess.run(['ffmpeg','-v','error','-y','-ss',str(b.get('dari',0)),'-i',b['fail'],'-an','-vf',f'fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,tpad=stop_mode=clone:stop_duration=10','-frames:v',str(n),'-c:v','libx264','-crf','14',f"broll/{b['n']}.mp4"],check=True)
        else: J.append(dict(n=b['n'],babak=b['babak'],frame=n,o=b.get('o',{})))
    if J:
        json.dump(dict(babak=J,gambar=C.get('gambar',{})),open('broll/babak.json','w',encoding='utf8')); subprocess.run(['node',K+'/broll/render.mjs'],check=True)
    for b in C.get('broll',[]): assert os.path.exists(f"broll/{b['n']}.mp4"),b['n']
def jalan(f,*a): 
    r=subprocess.run([PY,os.path.join(K,f),*map(str,a)],capture_output=True,text=True,encoding='utf8',errors='replace')
    if r.returncode: raise SystemExit(f'{f} gagal:\n'+r.stderr[-1500:])
    return r.stdout
def bunyi(): print(jalan('bunyi.py').strip())
def render(out):
    C=cfg(); T=tl(); N=round((T['total']+C.get('penutup',0))*FPS); k=max(1,min(6,(os.cpu_count() or 4)//2)); q=[round(i*N/k) for i in range(k+1)]
    with ThreadPoolExecutor(k) as ex: list(ex.map(lambda i:jalan('gambar.py',q[i],q[i+1],f'bhg{i}.mp4'),range(k)))
    open('bhg.txt','w').write('\n'.join(f"file 'bhg{i}.mp4'" for i in range(k)))
    I=float(subprocess.run(['ffmpeg','-hide_banner','-i','mix.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr.split('Integrated loudness:')[1].split('I:')[1].split()[0])
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-i','bhg.txt','-i','mix.wav','-map','0:v','-map','1:a','-af',f'volume={-14-I:.2f}dB,alimiter=limit=0.80:level=0,aresample=48000','-c:v','libx264','-crf','18','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
    for i in range(k): os.remove(f'bhg{i}.mp4')
    return semak(out,N)
def semak(out,N):
    e=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',out,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True); L=e.stderr.split('Integrated loudness:')[-1]
    n=int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',out],capture_output=True,text=True).stdout.strip().strip(','))
    ok=e.returncode==0 and n==N; print(out,'decode','OK' if e.returncode==0 else 'GAGAL',f'frame {n}/{N}','| LUFS',L.split('I:')[1].split()[0],'puncak',L.split('Peak:')[1].split()[0]); return 0 if ok else 1
def still(s):
    T=tl(); M=Masa(T); import gambar; gambar.still([M(float(x) if x.replace('.','',1).isdigit() else x) for x in s.split(',')]); print('still.jpg')
if __name__=='__main__':
    a=sys.argv[1:]; 
    if not a: raise SystemExit(__doc__)
    if a[0]=='semua':
        bad=potong(); 
        if bad: raise SystemExit('Betulkan sambungan di atas dulu (atau jalankan broll, bunyi, render satu-satu kalau dah didengar).')
        with ThreadPoolExecutor(2) as ex: r=[ex.submit(broll),ex.submit(bunyi)]; [x.result() for x in r]
        sys.exit(render(a[1] if len(a)>1 else 'reel.mp4'))
    r={'transkrip':transkrip,'potong':potong,'broll':broll,'bunyi':bunyi,'still':still,'render':render}[a[0]](*a[1:]); sys.exit(r or 0)
