"""Jana data/reelNN.json (format render_reel.py) dari plan.json + subtitle/kata kunci yang disemak tangan.
Klip landskap -> fit (latar kabur). Klip malam -> eq gamma."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..")
plan = json.load(open(os.path.join(D, "plan.json"))); probe = json.load(open(os.path.join(D, "probe.json")))
idx = {n.split("IMG_")[1][:4]: n for n in probe}
NIGHT = {"4792", "4793", "4843", "4844", "4845", "4846", "4847"}
# id -> hook 3 baris, teaser [img,in,out,extra], muzik, override per klip {img: {in,out,subs,kw,punch,flash,eq}}, tambah/buang klip
X = {
 "02": dict(hook=["LAUTAN AWAN", "DEPAN MATA", "PUNCAK BALING"], teaser=["4630", 0, 4], music="piano", ov={
   "4751": dict(subs=[[0, "*ALHAMDULILLAH* GUYS", 2.0]]),
   "4628": dict(i=3.0, o=9.5, subs=[[6.8, "SEBELAH SINI *BALING*", 8.1], [8.1, "SANA *PULAI* KAN", 9.5]], kw=[[7.0, "ESOK: PULAI"]]),
   "4632": dict(subs=[[4.0, "HATI-HATI YA", 6.0]]),
   "4633": dict(i=7.0, o=14.0, punch=[9.3], subs=[[7.0, "OK GUYS, KITA DAH *SELAMAT* SAMPAI", 9.3], [9.3, "KE PUNCAK GUNUNG *BALING*", 11.4], [12.0, "SEE *YOU*!", 14.0]]),
   "4631": dict(kw=[[0.3, "TAHNIAH!"]])}),
 "03": dict(hook=["MAKAN", "ATAS PUNCAK", "LAGI SEDAP KE?"], teaser=["4753", 2.3, 6.3], music="piano", ov={
   "4598": dict(o=9.3, subs=[[0, "AWAL LAGI", 1.7], [6.1, "NANTI KITA *BERJEMAAH*", 8.7], [8.7, "JEMAAH!", 9.3]]),
   "4599": dict(kw=[[0.4, "CARBO LOADING"]], subs=[[0, "*CARBO LOADING* DULU GUYS", 3.2], [3.2, "ADA *MANTAP* KAWAN?", 5.3]]),
   "4753": dict(o=8.6, subs=[[2.3, "CARBO LOADING NI GUYS", 5.5], [5.5, "ADA *MANTAP* KE ABANG?", 8.6]]),
   "4749": dict(kw=[[0.1, "11:00 PAGI"]]),
   "4591": dict(o=13.0, subs=[[0, "*CARBO LOADING* DULU GUYS", 3.0], [3.6, "SUDAH MANTAP KE?", 4.7], [11.2, "*MANTAP*", 12.5]], punch=[11.2])}),
 "04": dict(hook=["HUJAN LEBAT", "JADI KE", "NAIK PULAI?!"], teaser=["4850", 0, 4], music="rain", drop=["4843", "4845"], ov={
   "4786": dict(o=8.2, kw=[[0.3, "MALAM"]], subs=[[0, "HUJAN *LEBAT*", 1.8], [1.8, "TAK NAMPAK MACAM NAK BERHENTI", 3.8], [3.8, "MACAM MANA AGENDA KITA *BESOK*?", 6.5], [6.5, "GUYS, JADI *TAK JADI*?", 8.2]]),
   "4791": dict(o=8.0, kw=[[0.3, "22:06"]]),
   "4792": dict(kw=[[0.3, "04:28 PAGI"]]),
   "4793": dict(subs=[[0, "JADI HARI *KEDUA*", 2.5], [2.5, "KITA NAIK KE *PULAI*", 5.0], [5.7, "BAIKLAH GUYS, *SIAP*?", 7.6], [8.9, "SIAP GUYS!", 10.0]]),
   "4846": dict(o=13.7, subs=[[2.4, "EH, SINI *LICIN* TAU", 3.8], [7.0, "TANGAN KENA *GRIP*", 8.2], [12.2, "OH, ADA *TALI* YA", 13.7]]),
   "4847": dict(i=8.4, o=13.0, subs=[[8.4, "TAK NAMPAK, SEKEJAP", 11.4], [11.9, "*SULUH* SIKIT", 13.0]]),
   "4848": dict(eq="gamma=1.2", kw=[[0.5, "06:45"]]),
   "4849": dict(subs=[[1.8, "VIDEO, VIDEO, *BAHAN BUKTI*", 5.0]]),
   "4795": dict(o=7.7, subs=[[0, "AMBIL LAH VIDEO", 2.4], [2.4, "*STEADY*", 3.7], [3.7, "STEADY BOI, STEADY", 4.8], [6.0, "SENYUM SIKIT", 7.7]]),
   "4850": dict(punch=[0.3], kw=[[0.5, "LAUTAN AWAN LAGI!"]])}),
 "05": dict(hook=["SEMALAM DI SANA", "HARI INI", "PUNCAK PULAI"], teaser=["4853", 0, 4], music="emotive", ov={
   "4875": dict(kw=[[0.5, "620 M"]]),
   "4876": dict(i=3.0, o=8.0, subs=[[3.4, "SATU, DUA, TIGA. *LAGI*", 7.9]]),
   "4854": dict(subs=[[4.4, "WAH, *AWAN* DIA NAMPAK", 5.7]]),
   "4878": dict(i=3.0, o=10.0, subs=[[7.1, "NANTI BOLEH AMBIL GAMBAR SINI", 8.6], [8.7, "KITA AMBIL GAMBAR *KELAB* DULU", 10.0]]),
   "4799": dict(o=10.0, punch=[6.7], subs=[[0, "OKAY GUYS, KITA DAH SAMPAI", 2.4], [2.4, "KE PUNCAK GUNUNG *PULAI*", 4.8], [5.1, "SEMALAM KITA DEKAT *SANA*", 6.6], [6.7, "HARI NI KITA DEKAT *SINI* PULA", 8.0], [8.5, "BESOK KITA DEKAT *MANA* PULA?", 10.0]]),
   "4857": dict(i=8.3, o=15.4, subs=[[8.3, "OKAY, SATU, DUA, *TIGA*", 10.4], [11.0, "SATU, DUA, TIGA", 12.3], [12.6, "SATU *LAGI*!", 15.4]])}),
 "06": dict(hook=["JAMBATAN", "DAH ROBOH!", "MACAM MANA BALIK?"], teaser=["4865", 0.0, 4.0], music="emotive",
   headline=["JAMBATAN DAH ROBOH", "MACAM MANA NAK BALIK?!"], ov={
   "4879": dict(o=6.7, subs=[[0, "OKAY, BOM SATU, BOM DUA", 2.4], [4.4, "FEEL THE *BOMB*!", 5.3], [5.5, "JALAN CEPAT SIKIT ADIK", 6.7]]),
   "4864": dict(i=1.1, o=7.6, subs=[[1.1, "SEKEJAP, TUNGGU", 2.3], [2.3, "ORANG BELAKANG *MASUK*", 3.5], [4.2, "MASUK SAHAJA", 5.3], [6.8, "*LARI*!", 7.6]]),
   "4865": dict(i=5.0, o=15.6, subs=[[5.6, "TENGOK... AIR", 8.0], [8.8, "*STARTING POINT*", 12.4], [12.4, "HUJAN *MALAM TADI*", 15.6]]),
   "5175": dict(i=2.0, o=7.2, subs=[[3.8, "*JANGANLAH* DUDUK", 5.5], [5.5, "TAK BOLEH LAH", 7.2]]),
   "4882": dict(o=12.5, subs=[[0, "KE PUNCAK GUNUNG PULAI", 1.8], [1.8, "KORANG AKAN LALU *BENDA NI*", 3.6], [5.3, "KORANG NAMPAK NI APA?", 6.2], [7.2, "NI *SWIMMING POOL*", 8.6], [10.3, "*INTELLIGENT* PEOPLE", 11.1], [12.0, "LET'S GO!", 12.5]]),
   "4883": dict(o=14.0, punch=[4.0], flash=[[4.0, "ROBOH!", "bw"]], subs=[[0, "KITA KENA LALU *JAMBATAN*", 2.0], [2.0, "TAPI SEMALAM HUJAN LEBAT", 3.8], [4.0, "KAU TENGOK, JAMBATAN PUN DAH *ROBOH*", 5.8], [7.5, "DIBAWA AIR ENTAH KE MANA", 10.5], [10.5, "TAPI *JANGAN RISAU*", 11.9], [11.9, "KITA ADA JALAN LAIN", 14.0]]),
   "5176": dict(subs=[[0, "ADUH, *MAIN AIR*!", 1.5]]),
   "4794": dict(o=7.7, subs=[[0, "*CARBO LOADING* DULU GUYS", 4.6]])},
   extra_after={"4864": ["4864", 19.4, 23.0, dict(subs=[[19.6, "*SYABAS*!", 20.4], [22.2, "NAMPAK *CANTIK*", 23.0]])]}),
}

def seg(img, a, b, ex=None):
    n = idx[img]; p = probe[n]; ex = dict(ex or {})
    s = {"src": n, "in": round(float(ex.pop("i", a)), 2), "out": round(min(float(ex.pop("o", b)), p["dur"]), 2)}
    if p["w"] > p["h"]: s["fit"] = True
    if img in NIGHT: s["eq"] = "gamma=1.4:brightness=0.02"
    s.update(ex); return s

for r in plan["reels"]:
    if r["id"] not in X: continue
    x = X[r["id"]]; segs = []
    t = x["teaser"]; segs.append(seg(t[0], t[1], t[2], t[3] if len(t) > 3 else None)); segs[0]["note"] = "teaser"
    for n, a, b, _note in r["clips"]:
        img = n.split("IMG_")[1][:4]
        if img in x.get("drop", []): continue
        segs.append(seg(img, a, b, x["ov"].get(img)))
        if img in x.get("extra_after", {}): e = x["extra_after"][img]; segs.append(seg(e[0], e[1], e[2], e[3]))
    if "headline" in x: r["headline"] = x["headline"]
    spec = {"title": f"Gunung Baling Pulai Reel {r['id']}: {r['title']}", "hook": x["hook"], "hook_end": 4.0,
            "music": {"preset": x["music"], "gain": 0.12}, "segments": segs}
    json.dump(spec, open(os.path.join(D, "data", f"reel{r['id']}.json"), "w"), ensure_ascii=False, indent=1)
    print(r["id"], len(segs), round(sum(s["out"] - s["in"] for s in segs), 1))

# ---- Vlog panjang: subtitle diambil dari spesifikasi reel (sumber sama), kata kunci bab ----
SUBS = {}
for f in sorted(os.listdir(os.path.join(D, "data"))):
    if f.startswith("reel") and f.endswith(".json"):
        for s in json.load(open(os.path.join(D, "data", f)))["segments"]:
            for sb in s.get("subs", []):
                SUBS.setdefault(s["src"], {})[(sb[0], sb[1])] = sb
CH_KW = {1: "HARI 1 · BALING", 2: "PUNCAK BALING", 3: "CARBO LOADING", 4: "MALAM", 5: "HARI 2 · PULAI", 6: "PUNCAK PULAI", 7: "BALIK"}
v = plan["vlog"]; segs = []
for ci, ch in enumerate(v["chapters"]):
    for k, (n, a, b, _note) in enumerate(ch["clips"]):
        img = n.split("IMG_")[1][:4]; s = seg(img, a, b)
        subs = sorted([sb for sb in SUBS.get(n, {}).values() if a - 0.05 <= sb[0] < b - 0.3], key=lambda z: z[0])
        if subs:  # tamat = masa tamat sendiri, atau mula subtitle seterusnya, atau hujung klip
            s["subs"] = [[sb[0], sb[1], min(sb[2] if len(sb) > 2 else (subs[j + 1][0] if j + 1 < len(subs) else b), b)] for j, sb in enumerate(subs)]
        if k == 0 and ci in CH_KW: s["kw"] = [[a + 0.3, CH_KW[ci]]]; s["punch"] = [a + 0.3]
        segs.append(s)
spec = {"title": "Gunung Baling Pulai: vlog penuh 2 gunung 2 hari", "hook": ["2 GUNUNG", "2 HARI", "BALING & PULAI"], "hook_end": 4.0,
        "music": {"preset": "emotive", "gain": 0.10}, "segments": segs}
json.dump(spec, open(os.path.join(D, "data", "vlog_v1.json"), "w"), ensure_ascii=False, indent=1)
print("vlog", len(segs), round(sum(s["out"] - s["in"] for s in segs), 1), sum(len(s.get("subs", [])) for s in segs), "subs")
