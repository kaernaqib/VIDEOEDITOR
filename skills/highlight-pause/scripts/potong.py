"""Potong footage + suara. Suara HANYA dipotong di titik paling senyap dalam julat carian."""
import json,subprocess,wave,numpy as np
from masa import *
def suara(p,af): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-vn','-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
def bersih(x,lantai=-62,maks=20):
    """Turunkan desis bilik klip ke aras yang sama (profil = saat paling senyap klip tu), suara tak disentuh."""
    m=x.mean(1).astype(float); F=2048; h=512; w=np.hanning(F+1)[:-1]; p=np.concatenate([np.zeros(F),m,np.zeros(2*F)]); n=(len(p)-F)//h
    S=np.stack([np.fft.rfft(p[i*h:i*h+F]*w) for i in range(n)]).astype(np.complex64); A=np.abs(S)
    r=np.array([m[i:i+5760].std() for i in range(int(.2*SR),len(m)-int(.3*SR),2400)]); lv=20*np.log10(np.percentile(r,2)+1e-7)
    e=np.sqrt((A**2).mean(1)); e[:F//h+20]=9; e[-3*F//h-30:]=9; q=np.argsort(e)[:max(12,n//50)]; N=A[q].mean(0)*1.25
    g0=10**(-min(max(lv-lantai,0),maks)/20); k=np.ones(5)/5
    snr=(A/np.maximum(N,1e-9))**2; snr=np.apply_along_axis(lambda v:np.convolve(v,k,'same'),1,snr); g=np.clip((snr-1.5)/(snr+1.5),0,1)
    for i in range(1,n): g[i]=np.maximum(g[i],g[i-1]*.80)        # lepas perlahan: ekor perkataan tak terpotong
    g[:-2]=np.maximum(g[:-2],np.maximum(g[1:-1],g[2:])*.9); g=g0+(1-g0)*g
    y=np.zeros(len(p)); 
    for i,f in enumerate(np.fft.irfft(S*g,F,axis=1)): y[i*h:i*h+F]+=f*w
    y=y[F:F+len(m)]/1.5; return np.stack([y,y],1).astype(np.float32)
def main():
    C=cfg(); used={s['clip'] for s in C['segs'] if 'clip' in s}; A={c:suara(C['clips'][c]['path'],'highpass=f=80') for c in used}; HP={c:A[c].mean(1) for c in used}
    def db(c,t,w=.02): x=HP[c][max(0,int((t-w/2)*SR)):int((t+w/2)*SR)]; return 20*np.log10(np.sqrt((x**2).mean())+1e-7) if len(x) else -140.
    quiet=lambda c,t:db(c,t)+max(db(c,t-.01),db(c,t+.01))
    win=lambda x,l,r:x if isinstance(x,list) else [x-l,x+r]
    B={c:bersih(A[c]) for c in used}
    segs=[];t=0
    for q in C['segs']:
        if 'pause' in q:
            v=q.get('v',.5); a,b=q['a'],q['b']; c=q.get('klip') or segs[-1]['c']; n=round((b-a)/v*FPS); m=1; nm=q['pause']
        else:
            c=q['clip']; v=1; m=0; nm=''; ia=win(q['in'],.12,.03); ob=win(q['out'],.03,.15)
            g=np.arange(ia[0],ia[1]+.001,.005); a=float(g[int(np.argmin([quiet(c,x) for x in g]))])
            n=min(range(int((ob[0]-a)*FPS),int((ob[1]-a)*FPS)+2),key=lambda k:quiet(c,a+k/FPS)+(0 if ob[0]-.01<=a+k/FPS<=ob[1]+.01 else 99)); b=a+n/FPS
        segs.append(dict(c=c,a=a,b=b,v=v,mute=m,name=nm,music=q.get('music',1),s=t/FPS,e=(t+n)/FPS,n=n)); t+=n
    total=t/FPS; rng=np.random.default_rng(3)
    lv={}                                                   # samakan kuat suara antara klip
    for c in used:
        v=np.concatenate([B[c][int(s['a']*SR):int(s['b']*SR)].mean(1) for s in segs if s['c']==c and not s['mute']]); v=v[:len(v)//4800*4800].reshape(-1,4800); r=np.sqrt((v**2).mean(1)); lv[c]=np.sqrt((r[r>r.max()*.15]**2).mean())
    ref=np.median(list(lv.values())); G={c:float(np.clip(ref/lv[c],.6,1.7)) for c in used}
    X=int(.030*SR); N=int(total*SR); Y=np.zeros((N+2*X+64,2))
    for s in segs:
        L=int(round((s['e']-s['s'])*SR)); i0=int(round(s['s']*SR))
        if s['mute']: continue                              # pause: bunyi bilik berterusan di bawah yang mengisi
        else:
            k=int(round(s['a']*SR))-X; x=np.zeros((L+2*X,2)); d=B[s['c']][max(k,0):k+L+2*X]*G[s['c']]; x[max(-k,0):max(-k,0)+len(d)]=d
        f=np.sin(np.linspace(0,np.pi/2,2*X))[:,None]; x[:2*X]*=f; x[-2*X:]*=f[::-1]; Y[i0:i0+len(x)]+=x
    bed=np.fft.rfft(rng.normal(size=N+2*X+64)); fq=np.fft.rfftfreq(N+2*X+64,1/SR); bed=np.fft.irfft(bed/(1+(fq/500)**2)/(1+(90/np.maximum(fq,1))**4),N+2*X+64); Y+=(bed/bed.std()*10**(C.get('bilik',-58)/20))[:,None]
    Y=Y[X:X+N]; Y[:X]*=np.linspace(0,1,X)[:,None]; Y.astype(np.float32).tofile('suara.f32')
    base=['-f','f32le','-ar',str(SR),'-ac','2','-i','suara.f32']; cp='acompressor=threshold=-26dB:ratio=2.6:attack=6:release=200:knee=6,equalizer=f=3000:t=q:w=0.9:g=2'   # suku kata perlahan naik, sebutan jelas
    e=subprocess.run(['ffmpeg','-hide_banner',*base,'-af',cp+',ebur128','-f','null','-'],capture_output=True,text=True).stderr; I=float(e.split('Integrated loudness:')[1].split('I:')[1].split()[0])
    subprocess.run(['ffmpeg','-v','error','-y',*base,'-af',cp+f',volume={-15-I}dB,alimiter=limit=0.79:level=0,aresample=48000','suara.wav'],check=True)
    inp=[];fc=''
    for i,s in enumerate(segs):
        k=C['clips'][s['c']]; x,y=k.get('muka',[.5,.35]); z=k.get('besar',1.06); g=k.get('grade') or 'null'; w,h=round(540*z)*2,round(960*z)*2; ox=int(min(max(x*w-540,0),w-1080)); oy=int(min(max(y*h-.31*1920,0),h-1920))
        inp+=['-ss',f"{s['a']:.4f}",'-t',f"{s['n']/FPS*s['v']+.3:.4f}",'-i',k['path']]
        fc+=f"[{i}:v]setpts=(PTS-STARTPTS)/{s['v']},fps={FPS},tpad=stop_mode=clone:stop_duration=0.3,trim=end_frame={s['n']},setpts=PTS-STARTPTS,scale={w}:{h}:flags=lanczos,crop=1080:1920:{ox}:{oy},{g},setsar=1[v{i}];"
    fc+=''.join(f'[v{i}]' for i in range(len(segs)))+f'concat=n={len(segs)}:v=1:a=0[v]'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*inp,'-i','suara.wav','-filter_complex',fc,'-map','[v]','-map',f'{len(segs)}:a','-c:v','libx264','-crf','14','-preset','veryfast','-g','15','-pix_fmt','yuv420p','-c:a','pcm_s16le','base.mov'],check=True)
    T=dict(total=total,segs=segs); M=Masa(T); wd=json.load(open('words.json',encoding='utf8')); out=[]
    for w in wd: s=M.src(w['c'],w['s']); out.append(dict(w=w['w'],s=round(s,3),e=round(max(M.src(w['c'],w['e']),s+.05),3)))
    T['words']=out; json.dump(T,open('tl.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
    for s in segs: print(f"{s['s']:6.2f}-{s['e']:6.2f} "+(f"pause {s['name']}" if s['mute'] else f"{s['c']} masuk {s['a']:.3f} ({db(s['c'],s['a']):.0f} dB) keluar {s['b']:.3f} ({db(s['c'],s['b']):.0f} dB)"))
    print('jumlah',round(total,2),'s'); return semak()
def semak():
    """Setiap sambungan mesti < -24 dB (suara dah dinormalkan ke -15 LUFS) dan tiada klik."""
    T=tl(); x=np.frombuffer(wave.open('suara.wav').readframes(10**9),np.int16).reshape(-1,2).mean(1)/32768; hf=np.abs(np.diff(x,2)); ref=np.percentile(hf,99)
    f=lambda t,w=.015:20*np.log10(np.sqrt((x[int((t-w)*SR):int((t+w)*SR)]**2).mean())+1e-7); had=-24; bad=0
    for s in T['segs'][1:]:
        t=s['s']; l=f(t); k=hf[int((t-.015)*SR):int((t+.015)*SR)].max()/ref
        if l>had or k>1: bad+=1; print(f'SEMAK sambungan {t:.2f}s: {l:.0f} dB (had {had:.0f}), klik {k:.2f} -> ubah julat in/out segmen ni')
    print('sambungan suara:',len(T['segs'])-1,'bermasalah:',bad); return bad
if __name__=='__main__': main()
