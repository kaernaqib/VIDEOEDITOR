import json, sys, subprocess
S="<kerja>"
def T(t0,t1,small,big): return {"t0":t0,"t1":t1,"small":small,"big":big,"y":260}
def sh(c,s,d,fx=None,vol=None):
    x={"c":c,"s":s,"d":d}
    if fx: x["fx"]=fx
    if vol: x["vol"]=vol
    return x
R={}
R["02"]=([sh(13,22.0,1,["zin"]),sh(16,3.5,1),sh(10,0.3,1),sh(10,3.2,1),sh(10,12.2,1.5),sh(11,0.3,1.5),sh(12,0.2,1,["punch"]),
 sh(13,0.5,1.5),sh(13,6.0,1),sh(13,10.5,1),sh(13,15.0,1,["zin"]),sh(13,19.0,1),sh(13,24.0,1),sh(13,28.5,1.5),sh(14,1.0,1.5),
 sh(15,1.0,2,["zin"]),sh(16,0.0,2,None,0.8),sh(16,6.0,2,["zout"]),sh(16,10.0,2.5),sh(37,1.0,2),sh(37,11.0,2,["zout"])],
 [T(0.1,2.9,"sampai air terjun,","ADA YANG\nTERLEBIH SEMANGAT"),T(9.5,12.0,"misi:","PANJAT\nSAMPAI ATAS"),
  T(19.5,22.0,"dah sampai atas..","MACAM MANA\nNAK TURUN?"),T(29.0,31.0,"tag kawan","YANG MACAM NI")])
R["03"]=([sh(24,0.5,1,["punch"],0.6),sh(31,0.3,1.5,["zin"]),sh(19,0.5,1.5),sh(19,6.0,1),sh(19,9.0,1.5),sh(19,12.0,1.5),sh(19,15.0,2,["zin"]),
 sh(31,5.0,2),sh(20,0.5,0.5),sh(22,0.5,0.5,None,0.6),sh(21,0.5,0.5),sh(26,0.5,0.5),sh(28,0.5,0.5),sh(30,0.5,0.5),
 sh(31,8.0,2,["zout"]),sh(32,0.3,2),sh(32,2.6,1,["flash","punch"],0.8),sh(32,3.6,3,["zout"],0.8)],
 [T(0.1,2.4,"misi hari ni:","HAMMOCK\nDALAM SUNGAI"),T(8.0,10.5,"","SANTAI\nKONONNYA"),T(17.0,19.0,"tiba-tiba..",""),
  T(19.0,20.6,"","PLASH!"),T(21.0,23.0,"","GILA GILA.")])
R["04"]=([sh(17,0.3,1.5,["zin"],0.7),sh(18,0.3,1,["punch"]),sh(3,9.0,1.5),sh(3,11.5,2,None,0.8),sh(3,17.0,1),sh(3,21.0,1.5,None,0.7),
 sh(1,9.0,1),sh(1,14.0,1),sh(1,20.0,1),sh(1,26.0,1.5,["zin"]),sh(44,7.0,1.5),sh(44,16.0,1),sh(44,20.5,1),sh(44,30.0,1),sh(43,4.5,1.5),
 sh(45,4.0,1.5),sh(45,6.5,1.5),sh(45,9.0,2,["zout"])],
 [T(0.1,2.4,"trip kali ni,","GENG\nPALING KUAT"),T(14.5,16.5,"balik pun","LAJU"),T(18.5,20.5,"perut lapar..","NASI DULU"),
  T(21.5,23.5,"jumpa lagi,","LATA PERANGIN.")])
for rid,(shots,texts) in R.items():
    tot=sum(x["d"] for x in shots)
    # overlap check within reel
    iv={}
    for x in shots: iv.setdefault(x["c"],[]).append((x["s"],x["s"]+x["d"]))
    bad=[(c,a,b) for c,l in iv.items() for i,a in enumerate(sorted(l)) for b in sorted(l)[i+1:] if b[0]<a[1]]
    out=f"{S}/h{rid}"; subprocess.run(["mkdir","-p",out])
    for t in texts: t["t1"]=min(t["t1"],tot)
    json.dump({"out":f"{out}/lata_{rid}.mp4","music":f"{out}/beat_cut.wav","footage":f"{S}/dl","index":f"{S}/index.json","shots":shots,"texts":texts},
              open(f"{out}/plan.json","w"),ensure_ascii=False,indent=1)
    print(rid,"dur",tot,"overlap",bad)
