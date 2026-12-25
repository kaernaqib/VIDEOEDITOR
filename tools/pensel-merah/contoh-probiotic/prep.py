import json,subprocess
A,B,Z=31.30,38.72,45.22   # buang ayat produk lama, masuk p.mp3
def words(p):
    a=json.load(open(p));w=[];c=''
    for ch,x,y in zip([*a['characters'],' '],[*a['character_start_times_seconds'],0],[*a['character_end_times_seconds'],0]):
        if ch.isspace():
            if c:w.append({'w':c,'s':s,'e':e})
            c=''
        else:
            if not c:s=x
            c+=ch;e=y
    return w
P=float(subprocess.run('ffprobe -v error -show_entries format=duration -of csv=p=0 p.mp3',shell=True,capture_output=True,text=True).stdout)
Q=A+P-B+Z
v=words('align.json');sh=lambda l,o:[{'w':x['w'],'s':round(x['s']+o,3),'e':round(x['e']+o,3)} for x in l]
w=[x for x in v if x['s']<A]+sh(words('p.json'),A)+sh([x for x in v if B<x['s']<Z],A+P-B)+sh(words('k0.json'),Q)
next(x for x in w if x['w']=='Khair')['w']='Kaer'   # sebut Khair, eja Kaer
L='loudnorm=I=-16:TP=-2,aresample=44100,aformat=channel_layouts=mono'
subprocess.run(['ffmpeg','-v','error','-y','-i','vo.mp3','-i','p.mp3','-i','k0.mp3','-filter_complex',f'[0]{L},asplit[x][y];[x]atrim=0:{A}[a];[y]atrim={B}:{Z},asetpts=PTS-STARTPTS[c];[1]{L}[b];[2]{L}[d];[a][b][c][d]concat=n=4:v=0:a=1','vo.wav'],check=True)
g=[];i=0
for k,x in enumerate(w):
    if x['w'][-1] in '.?!"' or (x['w'][-1]==',' and k-i>=4) or k==len(w)-1:
        g.append({'i':i,'j':k+1});i=k+1
dur=round(w[-1]['e']+2.6,1)
theme={'css':{'bg':'#128a48','kotak':'#07401f','glow':'rgba(120,230,140,.25)','gelap':'rgba(0,50,22,.6)','kad1':'#0c5a2d','kad2':'#063318','aksen':'#0f7a3f'},'tone':{'red':'#1f9a4d'},'base':{'red':'#58c47c'},'pen':'#0f7a3f','penGaris':'#07401f'}
open('job.js','w').write('const JOB='+json.dumps({'photo':'kaer.png','words':w,'groups':g,'dur':dur,'theme':theme,'disc':'*Supplement bukan ubat dan bukan pengganti makanan seimbang.','kuning':['sayur','takda','prebiotic','probiotic','fiber','pelengkap','whatsapp','kaer','naqib','kira','bilion']})+';')
print(dur,len(g))
