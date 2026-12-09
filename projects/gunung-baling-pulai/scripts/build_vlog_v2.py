"""Vlog v2 (8 Dis): lebih banyak momen bermakna & kelakar.
Tambahan: warm-up jam 5 pagi (2 hari), lagu tidur 01:33, punchline 'kambing bakar' & 'simple as pimple', 'macam mana nak live ni',
'sebelah sini Baling, sana Pulai' -> callback 'semalam kita dekat sana' dengan flashback papan Baling, running gag CARBO LOADING #1-#5,
'nak nampak muka?', 'bahan bukti', jatuh dalam air (4882, 9 Dis), photoshoot 'tunggu! / photobomb', montaj stop-motion Live Photo (bunyi shutter), penutup 'driver siapa?'.
Subtitle diambil dari spesifikasi reel bila sumber sama; klip baru ada subtitle sendiri (ayat sebenar, whisper medium)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..")
probe = json.load(open(os.path.join(D, "probe.json")))
idx = {n.split("IMG_")[1][:4]: n for n in probe}
NIGHT = {"4589", "4617", "4590", "4618", "4619", "4620", "4621", "4622", "4792", "4793", "4843", "4844", "4845", "4846", "4847"}
SUBS = {}
for f in sorted(os.listdir(os.path.join(D, "data"))):
    if f.startswith("reel") and f.endswith(".json"):
        for s in json.load(open(os.path.join(D, "data", f)))["segments"]:
            for sb in s.get("subs", []):
                SUBS.setdefault(s["src"], {})[(sb[0], sb[1])] = sb

def C(img, a, b, **ex):  # klip biasa
    return ("c", img, a, b, ex)
def B(imgs, each=0.35):  # montaj stop-motion Live Photo
    return ("b", imgs.split(), each)

CH = [
 ("", [C("4627", 2.0, 6.0), C("4627", 22.4, 23.8, subs=[[22.4, "MACAM MANA NAK *LIVE* NI?", 23.8]], sfx=[[23.2, "boing"]]),
       C("4799", 5.1, 8.0), C("4883", 4.0, 5.8), C("4850", 0, 3)]),
 ("HARI 1 · BALING", [
   C("4589", 0, 9, kw=[[0.4, "01:33 PAGI"], [5.5, "TIDUR 3 JAM JE"]], sfx=[[5.5, "ding"]]),
   C("4618", 0, 8, kw=[[0.5, "WARM-UP JAM 5 PAGI"]], subs=[[1.5, "1, 2, 3, 4, 5, 6, 7, 8", 4.8], [6.3, "1, 2, 3, 4...", 8.0]], sfx=[[1.5, "boing"]]),
   C("4617", 0, 4), C("4590", 0, 3), C("4619", 0, 4),
   C("4620", 4.8, 24.4, punch=[23.0], sfx=[[23.1, "boing"]]),
   C("4622", 0, 20.3, punch=[18.4], sfx=[[18.5, "ding"]]),
   C("4624", 0, 4), C("4592", 0, 8), C("4626", 4.9, 16.2), C("4627", 0, 11, punch=[0.3]), C("4603", 0, 1.87, kw=[[0.1, "546 M"]])]),
 ("PUNCAK BALING", [
   C("4751", 0, 4), B("4765 4766 4767 4768 4769 4770 4771 4772 4773 4774 4775 4776"),
   C("4628", 3.0, 9.5, kw=[[7.0, "ESOK: PULAI"]]),
   C("4627", 17.5, 24.0, punch=[22.4], subs=[[18.0, "OK *LIVE* LIVE LIVE", 20.0], [22.4, "MACAM MANA NAK *LIVE* NI?", 23.8]], sfx=[[23.2, "boing"]]),
   C("4629", 0, 5), B("4640 4641 4642 4643 4644 4645 4646 4647 4648 4649 4650 4651 4652 4653"),
   C("4594", 0, 4), C("4630", 0, 5), C("4631", 0, 4, kw=[[0.3, "TAHNIAH!"]]),
   C("4632", 3.0, 8.1, subs=[[4.0, "HATI-HATI YA", 6.0], [7.1, "WEEE!", 8.1]]),
   C("4633", 7.0, 22.0, subs=[[15.1, "WOOOO!", 16.1], [16.1, "SO LONG, YEHU!", 18.6], [18.6, "*NICE*", 20.5], [20.5, "MANA YANG *TERGANTUNG*?", 22.0]]),
   B("4673 4674 4676 4680 4681 4684 4689 4691", 0.4), C("4607", 0, 1.5)]),
 ("CARBO LOADING", [
   B("4707 4712 4715 4720 4722", 0.4), C("4598", 0, 9.3),
   C("4599", 0, 6, kw=[[0.4, "CARBO LOADING #1"]]), C("4753", 2.3, 8.6, kw=[[2.5, "CARBO LOADING #2"]], sfx=[[2.5, "ding"]]),
   B("4736 4737 4738 4739 4740 4741 4742 4743 4744 4745 4746", 0.3), C("4635", 0, 6), C("4636", 0, 5),
   B("4747 4748 4749 4750", 0.5), C("4591", 0, 13, kw=[[0.4, "CARBO LOADING #3"]], punch=[11.2], sfx=[[0.5, "ding"]])]),
 ("MALAM", [
   C("4785", 0, 11, kw=[[0.4, "CARBO LOADING #4"]], sfx=[[0.5, "ding"]], subs=[[0, "*CARBO LOADING* DULU GUYS", 4.7], [7.3, "MANTAP", 8.7], [8.7, "*MANTAP*!", 11.0]]),
   C("4786", 0, 11.1), C("4791", 0, 11, kw=[[0.4, "22:06"]])]),
 ("HARI 2 · PULAI", [
   C("4792", 2.0, 10.0, kw=[[2.3, "WARM-UP LAGI!"]], subs=[[4.3, "1, 2, 3, 4, 5, 6, 7, 8", 8.5]], sfx=[[2.3, "boing"]]),
   C("4793", 0, 10), C("4844", 0, 4), C("4846", 0, 13.7),
   C("4847", 8.4, 21.5, subs=[[8.4, "TAK NAMPAK, SEKEJAP", 11.4], [11.9, "*SULUH* SIKIT", 13.0], [17.2, "TAK SULUH SINI", 18.6], [20.3, "NAK NAMPAK *MUKA*?", 21.5]], sfx=[[20.5, "boing"]]),
   C("4848", 0, 6, eq="gamma=1.2"), C("4849", 0, 6, punch=[1.8]), C("4795", 0, 7.7), C("4850", 0, 4),
   B("4887 4888 4889 4890 4891 4892 4893 4894 4895 4896 4897 4898 4899 4900 4901", 0.3),
   C("4870", 0, 10), C("4871", 0, 5)]),
 ("PUNCAK PULAI", [
   C("4872", 0, 6), C("4851", 0, 6), C("4875", 0, 5, kw=[[0.5, "620 M"]]), C("4853", 0, 6), C("4854", 0, 6),
   B("4824 4825 4826 4827 4828 4829 4830 4831 4832 4833 4834", 0.3),
   C("4856", 0, 4.5, kw=[[0.3, "PHOTOSHOOT"]], subs=[[0, "*TUNGGU*, TUNGGU!", 1.0], [1.0, "TUNGGU!", 4.5]]),
   C("4857", 0, 15.4, subs=[[0, "SATU KALI LAGI BOLEH TAK?", 1.9], [3.9, "MUKA ORANG NI *KELUAR* PULA", 6.3]], kw=[[4.0, "PHOTOBOMB!"]], sfx=[[4.0, "scratch"]]),
   C("4878", 3.0, 10.0), B("4930 4931 4932 4933 4934 4935 4936 4937 4938 4939 4940", 0.3),
   C("4799", 0, 6.6),
   C("4603", 0, 1.6, flash=[[0.05, "SEMALAM", "film"]], kw=[[0.1, "SEMALAM: BALING"]]),
   C("4799", 6.6, 10.0, punch=[6.7]),
   B("4972 4973 4974 4975 4976 4977 4978 4979 4980 4981 4982", 0.3), C("5194", 0, 5),
   B("4988 4989 4990 4991 4992 4993 4994 4995", 0.35)]),
 ("BALIK", [
   C("4879", 0, 6.7), C("4860", 0, 5), C("4864", 1.1, 7.6), C("4864", 19.4, 23.0),
   C("4865", 5.0, 15.6), C("4880", 0, 5), C("5175", 2.0, 7.2),
   C("4882", 0, 18.6, punch=[7.2, 15.7], sfx=[[10.4, "ding"], [15.7, "scratch"], [16.0, "boing"]], kw=[[15.9, "TERJATUH!"]]), C("4883", 0, 14.0), C("5176", 0, 6),
   C("4884", 0, 6), C("4794", 0, 7.7, kw=[[0.4, "CARBO LOADING #5"]], sfx=[[0.5, "ding"]]),
   C("5202", 0, 6), C("5226", 2.0, 8.0),
   C("5227", 0, 5, subs=[[0, "YA, DIA JADI *DRIVER* SIAPA?", 2.6]], kw=[[3.0, "JUMPA LAGI!"]], sfx=[[3.0, "pop"]])]),
]

def seg(img, a, b, ex):
    n = idx[img]; p = probe[n]; b = min(b, p["dur"])
    s = {"src": n, "in": round(a, 2), "out": round(b, 2)}
    if p["w"] > p["h"]: s["fit"] = True
    if img in NIGHT: s["eq"] = "gamma=1.4:brightness=0.02"
    ex = dict(ex); own = ex.pop("subs", None)
    if own is None:
        subs = sorted([sb for sb in SUBS.get(n, {}).values() if a - 0.05 <= sb[0] < b - 0.3], key=lambda z: z[0])
        own = [[sb[0], sb[1], min(sb[2] if len(sb) > 2 else (subs[j + 1][0] if j + 1 < len(subs) else b), b)] for j, sb in enumerate(subs)]
    if own: s["subs"] = own
    s.update(ex); return s

segs = []
for title, items in CH:
    first = True
    for it in items:
        if it[0] == "c":
            s = seg(it[1], it[2], it[3], it[4])
            if first and title:
                s["kw"] = [[s["in"] + 0.3, title]] + [k for k in s.get("kw", []) if k[0] > s["in"] + 2.5]
                s["punch"] = sorted(set(s.get("punch", []) + [s["in"] + 0.3]))
            segs.append(s)
        else:
            for k, img in enumerate(it[1]):
                n = idx[img]; d = probe[n]["dur"]; a = round(min(0.6, max(0, d - it[2] - 0.05)), 2)
                s = seg(img, a, a + it[2], {"sfx": [[a + 0.02, "shutter"]]})
                if first and title and k == 0:
                    s["kw"] = [[a + 0.05, title]]
                segs.append(s)
        first = False
spec = {"title": "Gunung Baling Pulai: vlog penuh v2 (lebih banyak momen & lawak)", "hook": ["2 GUNUNG", "2 HARI", "BALING & PULAI"],
        "hook_end": 4.0, "music": {"preset": "emotive", "gain": 0.10}, "segments": segs}
json.dump(spec, open(os.path.join(D, "data", "vlog.json"), "w"), ensure_ascii=False, indent=1)
# semak subtitle bertindih
for s in segs:
    ss = s.get("subs", [])
    for x, y in zip(ss, ss[1:]):
        if x[2] > y[0] + 0.01: print("BERTINDIH", s["src"], x, y)
print("vlog v2", len(segs), "segmen", round(sum(s["out"] - s["in"] for s in segs), 1), "s")
