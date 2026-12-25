"""Reel 01 v2: susunan ikut beat On & On (88 BPM, fasa 0.597). Drop lagu 55.14 s (beat 80) - 77.64 s (beat 113)."""
import json,sys,time
lib=json.load(open(sys.argv[1])); out=sys.argv[2]
by={c['name']:c for c in lib['clips']}
B=60/88; P=0.597
# (fail, in, beats, fx, vol, tag, label, sub)
S=[("IMG_9585.MOV",12.0,None,[],0.45,None,None,None),   # teaser sampai beat 4
   ("IMG_9581.MOV",0.0,7,[],0.45,"08:24","MULA JALAN",None),
   ("IMG_9582.MOV",0.5,8,[],0.45,"09:33","JUMPA SUNGAI",None),
   ("IMG_6492.HEIC",0,2,["flash"],0,"09:35","POSING DULU",None),
   ("IMG_6493.HEIC",0,2,["flash"],0,None,None,None),
   ("IMG_6495.HEIC",0,2,["flash"],0,None,None,None),
   ("309b82c1-6a95-4c66-97e8-0124a0461110.JPG",0,2,["flash"],0,None,None,None),
   ("5d9f806c-5ad0-447b-a00c-fccf230fbcd9.JPG",0,2,["flash"],0,None,None,None),
   ("IMG_9583.MOV",0.0,None,[],1.0,"09:37","LINTAS SUNGAI",(3.2,2.0,"Winda! Winda!")),  # sampai beat 48 (33.32 s)
   ("IMG_9427.JPG",0,2,["flash"],0,"10:01","REHAT JAP",None),
   ("IMG_1717.HEIC",0,2,["flash"],0,None,None,None),
   ("IMG_1719.HEIC",0,2,["flash"],0,None,None,None),
   ("IMG_1720.HEIC",0,3,["flash"],0,None,None,None),
   ("IMG_9443.MP4",0.6,18,["fast"],0.3,None,"MASUK HUTAN",None),   # build-up
   ("IMG_9584.MOV",0.0,5,[],0.45,None,"HAMPIR SAMPAI",None),   # tamat 55.14
   # DROP
   ("IMG_9585.MOV",6.0,4,["punch"],0.45,"10:34","SAMPAI!",None),
   ("IMG_9584.MOV",3.5,3,[],0.45,None,None,None),
   ("IMG_9587.JPG",0,2,["punch","flash"],0,None,None,None),
   ("IMG_9585.MOV",0.0,4,["zin"],0.45,None,None,None),
   ("76f95c04-2d0b-4e86-8602-7726812189ec.JPG",0,2,["punch","flash"],0,None,None,None),
   ("IMG_9586.MOV",0.0,4,["zin"],0.45,None,None,None),
   ("9be9ac71-bd66-434e-a37e-4cb2b9d95813.JPG",0,2,["punch","flash"],0,None,None,None),
   ("IMG_9584.MOV",6.6,3,[],0.45,None,None,None),
   ("ed67ba4a-7c93-4bca-866a-728fb52f2f37.JPG",0,2,["punch","flash"],0,None,None,None),
   ("IMG_9945.MP4",0.0,4,["zout"],0.45,None,None,None),
   ("de6fc677-a284-4fec-9655-6d0c1922b113.JPG",0,1,["punch","flash"],0,None,None,None),
   ("IMG_9600.JPG",0,2,["punch","flash"],0,None,None,None),
   # lepas drop, tenang
   ("IMG_9585.MOV",8.8,4,[],0.5,None,None,None),
   ("IMG_9584.MOV",10.0,5,[],0.5,None,None,None),
   ("IMG_9586.MOV",3.0,4,[],0.5,None,None,None),
   ("a988874f-fd7a-4111-b5a6-917aa10fc3bf.JPG",0,5,["flash"],0,"10:39","BERBALOI TAK?",None)]
items,texts,subs=[],[],[]
beat=0  # cut positions in beats; first cut at beat 4 => t = 4B+P
t=0.0
for k,(n,a,nb,fx,vol,tag,lab,sub) in enumerate(S,1):
    if nb is None:  # sampai beat tetap
        tgt={0:4,8:48}[k-1]; end=tgt*B+P
    else:
        beat_end=round((t-P)/B)+nb if t>0 else nb; end=beat_end*B+P
    d=end-t
    c=by[n]
    if c.get('kind')!='photo':
        sp=1.6 if 'fast' in fx else 1.0
        assert a+d*sp<=c['dur']+0.05,(n,a,d,c['dur'])
    items.append({"id":f"k{k:02d}","clip":c['id'],"in":round(a,3),"out":round(a+d,4),"fx":fx,"vol":vol})
    if lab:
        texts.append({"id":f"t{len(texts)+1:02d}","t":round(t+0.1,3),"d":2.2,"small":tag or "","big":lab,"y":0.1354,"size":0.85})
    if sub:
        subs.append({"id":f"s{len(subs)+1:02d}","t":round(t+sub[0]-a,3),"d":sub[1],"text":sub[2]})
    t=end
texts.insert(0,{"id":"t00","t":0.1,"d":2.9,"small":"","big":"MASUK HUTAN 2 JAM\nDEMI AIR TERJUN NI","y":0.1354,"size":1.0})
core={"items":items,"texts":texts,"subs":subs,"subY":0.76,"grade":"default","music":{"id":"on-and-on","start":0.0,"vol":0.85}}
now=int(time.time()*1000)
doc={"project":"strata-waterfall-r01","edit":1,"style":"utama","opts":{},"note":"",**core,"base":json.loads(json.dumps(core)),
     "total":round(t,3),"status":None,"sentAt":None,"draft":None,"feedback":[],"changes":[],"rev":1,"card":"97ma5fdlhlyhzb87zjwh-r01",
     "claudeNote":"Reel 01 v2. Jalan hutan dilajukan masa build-up lagu, drop On & On (55.1 s) jatuh tepat atas air terjun SAMPAI!, kemudian potong laju ikut beat sampai 77.6 s, lepas tu tenang dan tutup BERBALOI TAK?. Nama: Winda.","updatedAt":now,"via":"chat"}
json.dump(doc,open(out,'w'),ensure_ascii=False,indent=1)
print(len(items),'klip',round(t,2),'s'); [print(round(x['t'],2),x['big'].replace('\n',' / ')) for x in texts]; print(subs)
