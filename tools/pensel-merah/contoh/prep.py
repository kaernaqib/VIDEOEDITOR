import json,subprocess
CUT=27.62
def words(p,off=0,lo=0,hi=99):
    a=json.load(open(p));w=[];c=''
    for ch,x,y in zip([*a['characters'],' '],[*a['character_start_times_seconds'],0],[*a['character_end_times_seconds'],0]):
        if ch.isspace():
            if c and lo<=s<hi:w.append({'w':c,'s':round(s+off,3),'e':round(e+off,3)})
            c=''
        else:
            if not c:s=x
            c+=ch;e=y
    return w
w=words('align.json',hi=CUT)+words('l0.json',CUT)
w[-1]['w']='Haikal.'
subprocess.run(['ffmpeg','-v','error','-y','-i','vo.mp3','-i','l0.mp3','-filter_complex',f'[0]atrim=0:{CUT},afade=t=out:st={CUT-0.03}:d=0.03,loudnorm=I=-16:TP=-2,aresample=44100[a];[1]afade=t=in:d=0.02,loudnorm=I=-16:TP=-2,aresample=44100[b];[a][b]concat=n=2:v=0:a=1','-ac','1','vo.wav'],check=True)
starts=['Aku','Buat','Ramai','Jawapan','Kad','Esok','biasanya','Masa','Umur','Pilihan','Jadi,','Tapi','Nak','WhatsApp'];g=[];i=0
for s in starts:
    j=next(k for k in range(i,len(w)) if w[k]['w']==s)
    if g:g[-1]['j']=j
    g.append({'i':j});i=j+1
g[-1]['j']=len(w)
dur=round(w[-1]['e']+2.4,1)
open('job.js','w').write('const JOB='+json.dumps({'words':w,'groups':g,'dur':dur,'disc':'*Tertakluk pada terma dan syarat.','kuning':['personal','company','bukan','habis','terhad','ikut','cukup','whatsapp','haikal','sakit']})+';')
print(dur,[(x['w'],x['s']) for x in w[-9:]])
