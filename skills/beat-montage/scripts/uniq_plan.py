"""beat-montage plan where no source second is reused. usage: uniq_plan.py reels.json ID OUTDIR [used.json]"""
import json, sys, os
CFG=json.load(open(sys.argv[1])); RID, OUT = sys.argv[2], sys.argv[3]
R=next(r for r in CFG["reels"] if r["id"]==RID)
dur={i+1:c["dur"] for i,c in enumerate(json.load(open(CFG["clips"])))}
usedf=sys.argv[4] if len(sys.argv)>4 else None
used={int(k):v for k,v in (json.load(open(usedf)).items() if usedf and os.path.exists(usedf) else [])}
for k,v in CFG.get("minstart",{}).items(): used.setdefault(int(k),[]).append([0,v])
GAP=float(R.get("gap",0.1)); M=float(R.get("margin",0.15))
def free(c,need):
    s=M
    for a,b in sorted(used.get(c,[])):
        if a-s>=need+GAP: return s
        s=max(s,b+GAP)
    return s if dur[c]-M-s>=need else None
last=[None]
def pick(pool,d,fast,i):
    need=d*(1.6 if fast else 1)
    for j in range(len(pool)):
        c=pool[(i+j)%len(pool)]
        if c==last[0] and len(pool)>1: continue
        s=free(c,need)
        if s is not None:
            used.setdefault(c,[]).append([s,s+need]); last[0]=c; return c,round(s,2)
    raise SystemExit(f"tiada footage unik lagi untuk {d}s dari {pool}")
DROP=[1,1,1,1,1,1,.5,.5,1,1,1,1,1,1,1,1,1]
shots=[]
def add(pool,ds,fxs,vol=0):
    for i,d in enumerate(ds):
        fx=fxs(i) or []
        c,s=pick(pool,d,"fast" in fx,len(shots))
        sh={"c":c,"s":s,"d":d}
        if fx: sh["fx"]=fx
        if vol or c in R.get("loud",[]): sh["vol"]=vol or 0.7
        shots.append(sh)
add(R["intro"],[1.0]*8,lambda i:["zin"] if i%2==0 else None)
add(R["build"],[0.5]*16,lambda i:None)
add(R["drop1"],DROP,lambda i:["flash","punch"] if i==0 else (["punch"] if i%4==2 else (["zin"] if i%4==1 else (["fast"] if i%4==3 and R.get("fast",True) else None))))
add(R["break"],[2.0]*4,lambda i:["zin"] if i%2==0 else ["zout"])
add(R["drop2"],[0.5]*8+[1.0]*12 if R.get("drop2_rhythm")=="stutter" else DROP,lambda i:["flash"] if i==0 else (["punch"] if i%3==1 else None))
add(R["outro"],[4.0],lambda i:["zout"])
assert abs(sum(x["d"] for x in shots)-60)<1e-6
T=R["texts"]
plan={"out":f"{OUT}/lata_{RID}.mp4","music":f"{OUT}/beat.wav","footage":CFG["footage"],"index":CFG["index"],"shots":shots,
 "texts":[{"t0":0.1,"t1":3.9,"small":T[0][0],"big":T[0][1],"y":260},{"t0":16.0,"t1":18.8,"small":T[1][0],"big":T[1][1],"y":260},
          {"t0":40.0,"t1":42.0,"small":T[2][0],"big":T[2][1],"y":260},{"t0":56.2,"t1":60.0,"small":T[3][0],"big":T[3][1],"y":260}]}
os.makedirs(OUT,exist_ok=True); json.dump(plan,open(f"{OUT}/plan.json","w"),ensure_ascii=False,indent=1)
# overlap check
iv={}
for x in shots: iv.setdefault(x["c"],[]).append((x["s"],x["s"]+x["d"]*(1.6 if "fast" in x.get("fx",[]) else 1)))
bad=[(c,a,b) for c,l in iv.items() for i,a in enumerate(sorted(l)) for b in sorted(l)[i+1:] if b[0]<a[1]]
print(RID,"shots",len(shots),"clips",len(iv),"overlap",bad)
if usedf: json.dump(used,open(usedf,"w"))
