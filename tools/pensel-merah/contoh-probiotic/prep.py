import json,subprocess
a=json.load(open('align.json'));w=[];c=''
for ch,x,y in zip([*a['characters'],' '],[*a['character_start_times_seconds'],0],[*a['character_end_times_seconds'],0]):
    if ch.isspace():
        if c:w.append({'w':c,'s':s,'e':e})
        c=''
    else:
        if not c:s=x
        c+=ch;e=y
i=next(k for k,x in enumerate(w) if x['w']=='Enam');w[i:i+3]=[{'w':'6.3','s':w[i]['s'],'e':w[i+2]['e']}]
subprocess.run('ffmpeg -v error -y -i vo.mp3 -af loudnorm=I=-16:TP=-2,aresample=44100 -ac 1 vo.wav',shell=True,check=True)
g=[];i=0
for k,x in enumerate(w):
    if x['w'][-1] in '.?!"' or (x['w'][-1]==',' and k-i>=4) or k==len(w)-1:
        g.append({'i':i,'j':k+1});i=k+1
dur=round(w[-1]['e']+2.6,1)
theme={'css':{'bg':'#128a48','kotak':'#07401f','glow':'rgba(120,230,140,.25)','gelap':'rgba(0,50,22,.6)','kad1':'#0c5a2d','kad2':'#063318','aksen':'#0f7a3f'},'tone':{'red':'#1f9a4d'},'base':{'red':'#58c47c'},'pen':'#0f7a3f','penGaris':'#07401f'}
open('job.js','w').write('const JOB='+json.dumps({'words':w,'groups':g,'dur':dur,'theme':theme,'disc':'*Supplement bukan ubat dan bukan pengganti makanan seimbang.','kuning':['sayur','takda','prebiotic','probiotic','fiber','dua-dua','pelengkap','whatsapp','kaer','kira','bilion']})+';')
print(dur,len(g))
