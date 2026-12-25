import json,sys,time
plan=json.load(open(sys.argv[1])); lib=json.load(open(sys.argv[2])); rid=sys.argv[3]; out=sys.argv[4]
by={c['name']:c for c in lib['clips']}
R=[r for r in plan['reels'] if r['id']==rid][0]
LBL={"08:24":"MULA JALAN","09:33":"JUMPA SUNGAI","09:35":"POSING DULU","09:37":"LINTAS SUNGAI","10:01":"REHAT JAP","10:34":"SAMPAI!","10:39":"BERBALOI TAK?",
     "11:00":"TERUS TERJUN","11:21":"LEPAK ATAS BATU","11:34":"GENG DAH MASUK","11:44":"MAIN TIUB","11:48":"GAMBAR RAMAI-RAMAI","12:04":"LAGI SEKALI","12:15":"SEMUA BERENDAM","14:50":"BALIK NAIK PICKUP","16:11":"MAKAN DULU"}
items,texts,subs=[],[],[];t=0.0;k=0
BEAT=60/88; PH=0.597
import math
def snap(x,dur_max):
    n=round((x-PH)/BEAT); y=n*BEAT+PH
    if y>dur_max+1e-6: y=math.floor((dur_max-PH)/BEAT)*BEAT+PH
    return y
def add(clip,a,b,fx,vol):
    global t,k
    dur=next(c['dur'] for c in lib['clips'] if c['id']==clip) if not fx else 99
    end=snap(t+(b-a), t+(dur-a))
    if end-t<0.4: end+=BEAT
    b=a+(end-t)
    k+=1; items.append({"id":f"k{k:02d}","clip":clip,"in":round(a,3),"out":round(b,3),"fx":fx,"vol":vol}); t+=b-a
for it in R['items']:
    t0=t
    if 'clip' in it:
        c=by[it['clip']]['id']
        vol=1.0 if it.get('sub') else 0.45
        add(c,it['in'],it['out'],[],vol)
        if it.get('sub'):
            st=3.2 if 'Linda' in it['sub'] else 0.1
            subs.append({"id":f"s{len(subs)+1:02d}","t":round(t0+st-it['in'],3),"d":2.0 if 'Linda' in it['sub'] else 3.0,"text":it['sub']})
    else:
        for n in it['photo']:
            add(by[n]['id'],0,it['each'],["flash"],0)
    if it.get('tag'):
        texts.append({"id":f"t{len(texts)+1:02d}","t":round(t0+0.15,3),"d":2.2,"small":it['tag'],"big":LBL.get(it['tag'],""),"y":0.1354,"size":0.85})
hl=R['headline']
texts.insert(0,{"id":"t00","t":0.1,"d":2.8,"small":"","big":"\n".join(hl),"y":0.1354,"size":1.0})
core={"items":items,"texts":texts,"subs":subs,"subY":0.76,"grade":"default","music":{"id":"on-and-on","start":0.0,"vol":0.85}}
now=int(time.time()*1000)
doc={"project":f"strata-waterfall-r{rid}","edit":1,"style":"utama","opts":{},"note":"",**core,"base":json.loads(json.dumps(core)),
     "total":round(t,3),"status":None,"sentAt":None,"draft":None,"feedback":[],"changes":[],"rev":0,"card":f"97ma5fdlhlyhzb87zjwh-r{rid}",
     "claudeNote":f"Reel {rid} · {R['title']}. {R['arc']} Lagu On & On (NCS). Bunyi asal 45% bawah lagu, gambar masuk dengan kilat putih.","updatedAt":now,"via":"chat"}
json.dump(doc,open(out,'w'),ensure_ascii=False,indent=1)
print(len(items),'klip',round(t,2),'s',len(texts),'teks',len(subs),'sub')
