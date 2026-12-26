import json,subprocess
a=json.load(open('align.json'));w=[];c=''
for ch,x,y in zip([*a['characters'],' '],[*a['character_start_times_seconds'],0],[*a['character_end_times_seconds'],0]):
    if ch.isspace():
        if c:w.append({'w':c,'s':round(s,3),'e':round(e,3)})
        c=''
    else:
        if not c:s=x
        c+=ch;e=y
next(x for x in w if x['w']=='Khair')['w']='Kaer'   # sebut Khair, eja Kaer
subprocess.run('ffmpeg -v error -y -i vo.mp3 -af loudnorm=I=-16:TP=-2,aresample=44100 -ac 1 vo.wav',shell=True,check=True)
g=[];i=0
for k,x in enumerate(w):
    if x['w'][-1] in '.?!"' or (x['w'][-1]==',' and k-i>=4) or k==len(w)-1: g.append({'i':i,'j':k+1});i=k+1
dur=round(w[-1]['e']+2.6,1)
theme={'css':{'bg':'#cf5c0a','kotak':'#5e2503','glow':'rgba(255,190,90,.30)','gelap':'rgba(90,30,0,.6)','kad1':'#8a3a06','kad2':'#4a1c02','aksen':'#c2540a'},'tone':{'red':'#e07b12'},'base':{'red':'#ffb347'},'pen':'#c2540a','penGaris':'#5e2503'}
open('job.js','w').write('const JOB='+json.dumps({'photo':'kaer.png','words':w,'groups':g,'dur':dur,'theme':theme,'disc':'*Supplement bukan ubat dan bukan pengganti makanan seimbang.','kuning':['bio','slow-slow','sikit-sikit','sebiji','acerola','jujur','tandas','miligram','whatsapp','kaer','naqib']})+';')
print(dur,len(g),[(x['w'],x['s']) for x in w])
