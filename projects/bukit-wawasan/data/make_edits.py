"""Jana data/edit_r02.json .. edit_r10.json (pola reel 01 v3 yang diluluskan 7 Dis:
hook 3 s dari momen terbaik, tiada shot berulang dalam satu reel, jam dari nama fail sebenar).
Fail salinan dalam Drive tidak dipakai bersama asalnya: 3661=3624, 3612=3663, 3613=3662, 3614/3660/3666=3665."""
import json


def S(c, a, b, vol=0.6, **k):
    return {"c": c, "in": a, "out": b, "vol": vol, **k}


def I(c, d, **k):  # gambar pegun (Live Photo JPG)
    return {"c": c, "in": 0, "out": d, "vol": 0, "img": True, "kb": True, **k}


def T(at, dur, big, small=""):
    return {"at": at, "dur": dur, "small": small, "big": big}


def K(at, text, dur=1.6):
    return {"at": at, "dur": dur, "text": text}


R = {
 "02": (["3 JAM JALAN KAKI", "INI HADIAHNYA"], "piano", [
    S("3639", 0.5, 3.5),
    S("3638", 0, 5.5, 0.5, text=[T(0.3, 5, "Air terjun pertama", "08:51")]),
    S("3619", 15, 18.8, 0.4),
    S("3626", 0, 5, text=[T(0.3, 4.5, "Siapa nak masuk dulu?")]),
    S("3641", 2, 12, punch=[1.5], kw=[K(1.5, "MANDI DULU!")], text=[T(4.5, 5.3, "Air jernih sampai nampak dasar")]),
    S("3640", 0.3, 6),
    S("3629", 4, 11, 0.5, text=[T(2, 4.8, "Geng mula berkumpul")]),
    S("3632", 0, 6.5),
    S("3652", 0, 1.9, 0.8),
    S("3653", 0, 2.3, 0.8, text=[T(0.1, 2.1, "Gambar wajib")]),
    S("3641", 15, 25, 0.5, text=[T(0.8, 9, "Sambung: siapa terjun paling power?")]),
 ]),
 "03": (["SIAPA TERJUN", "PALING POWER?"], "emotive", [
    S("3660", 3.5, 6.5, 0.7, punch=[1.0]),
    S("3627", 4, 18.3, 1.0, subs=True, punch=[8.6], kw=[K(8.6, "BOOM!")], text=[T(0.3, 4, "Abang baju kelabu", "TERJUN #1")]),
    S("3629", 13, 26, 0.8, punch=[8.3], kw=[K(8.3, "SPLASH!")], text=[T(0.3, 3, "Baju biru", "TERJUN #2"), T(3.6, 4.3, "Lama sangat fikir...")]),
    S("3619", 0, 14, 0.8, punch=[11], kw=[K(11, "GAYA BEBAS!")], text=[T(0.3, 4.5, "Jalan atas kayu dulu", "TERJUN #3")]),
    S("3631", 3, 16.9, 0.8, punch=[7.5], kw=[K(7.5, "TERBAIK!")], text=[T(0.3, 4.5, "Gaya terjun kepala", "TERJUN #4")]),
    S("3641", 18, 23, 0.5, text=[T(0.3, 4.6, "Siapa paling power?\nKomen 1, 2, 3 atau 4")]),
 ]),
 "04": (["BERAPA LAMA", "DIA BOLEH TERAPUNG?"], "piano", [
    S("3617", 1, 4),
    S("3618", 0, 10.9, 1.0, subs=True, punch=[9.6], kw=[K(9.6, "10!", 1.3)], text=[T(0.3, 2.4, "Cabaran terapung")]),
    S("3617", 4.5, 10.7, text=[T(0.3, 5.5, "Gaya bintang laut")]),
    S("3632", 0, 16.4, 1.0, subs=True, punch=[9.8], kw=[K(9.8, "LULUS!")], text=[T(0.5, 5, "Giliran kawan pulak")]),
    S("3639", 0, 5.3, 0.5),
    S("3626", 2, 5, 0.5),
    S("3641", 5, 12, 0.5),
    S("3629", 26, 30.9, 0.5),
    S("3640", 0.3, 6, 0.5, text=[T(0.4, 5.2, "Kau boleh tahan berapa saat?")]),
 ]),
 "05": (["BEHIND THE SCENE", "GAMBAR GENG HIKING"], "piano", [
    I("3653", 2.8),
    S("3650", 0, 2.8, 1.0, subs=True, text=[T(0.1, 2.6, "Sesi gambar bermula", "09:20")]),
    I("3650", 2.2, flash="shutter"),
    S("3651", 0, 2.0, 1.0),
    I("3651", 2.2, flash="shutter"),
    I("3616", 2.5, flash="shutter", text=[T(0.2, 2.2, "Pose wajib dalam air")]),
    I("3620", 2.5, flash="shutter"),
    I("3635", 2.5, flash="shutter", text=[T(0.2, 2.2, "Bawah air terjun")]),
    I("3636", 2.5, flash="shutter"),
    S("3652", 0, 1.9, 1.0),
    I("3652", 2.3, flash="shutter"),
    S("3645", 9, 15, 0.6, text=[T(0.3, 5.5, "Air terjun kedua", "10:26")]),
    S("3647", 6, 14, 0.6),
    S("3654", 0, 2.8, 1.0, subs=True),
    I("3654", 2.2, flash="shutter"),
    S("3655", 0, 2.8, 1.0, subs=True),
    I("3655", 2.2, flash="shutter"),
    S("3656", 0, 2.9, 1.0, subs=True),
    I("3656", 2.2, flash="shutter"),
    S("3657", 0, 1.8, 1.0),
    I("3657", 3.0, flash="shutter", text=[T(0.3, 2.6, "Gambar mana paling cantik?")]),
 ]),
 "06": (["SALAH JALAN", "TAPI JUMPA NI"], "emotive", [
    S("3644", 8.5, 11.5, 0.4),
    S("3642", 0, 8.1, 0.5, text=[T(0.3, 7.5, "Rehat dulu, ramai orang", "10:03")]),
    S("3662", 0, 5, 0.35, text=[T(0.3, 4.5, "Sambung jalan...")]),
    S("3643", 0, 36.5, 1.0, subs=True, punch=[26.3], kw=[K(26.3, "TERLAJAK!")]),
    S("3644", 0, 8.2, 1.0, subs=True, kw=[K(6.6, "AIR TERJUN KEDUA!", 1.6)]),
    S("3648", 0, 6, 0.5, text=[T(0.4, 5.4, "Sambung reel seterusnya")]),
 ]),
 "07": (["AIR TERJUN KEDUA", "LAGI CANTIK?"], "piano", [
    S("3645", 9, 12),
    S("3644", 9.5, 13.6, 1.0, subs=True, text=[T(0.1, 1.8, "", "10:24")]),
    S("3648", 0, 9, text=[T(0.5, 8, "Tinggi dia lain macam")]),
    S("3646", 0, 12.8, text=[T(6, 6.5, "Masuk bawah air terjun")]),
    S("3645", 0, 8.8),
    S("3645", 12.5, 22, text=[T(1, 7.5, "Urut percuma")]),
    S("3657", 0, 1.8, 1.0),
    S("3656", 0, 2.9, 1.0, subs=True),
    S("3647", 6, 17.8, text=[T(6, 5.5, "Sambung: panjat bukit pacak")]),
 ]),
 "08": (["PANJAT BUKIT PACAK", "DEMI NASI LEMAK NI"], "emotive", [
    S("3658", 5.5, 8.5, 0.5),
    S("3649", 0, 16, 1.0, subs=True, punch=[8.2], kw=[K(8.2, "LAJU GILA!")], text=[T(0.1, 2, "", "10:36")]),
    S("3649", 26, 34, 1.0, subs=True, text=[T(0.3, 3.6, "Tangan, kaki, semua guna")]),
    S("3649", 44, 52, 1.0, subs=True),
    S("3649", 60, 66, 0.8),
    S("3658", 0, 5.4, 0.8, text=[T(0.3, 5, "Hadiah: nasi lemak tepi air terjun", "11:26")]),
    S("3659", 0, 12, 0.7, text=[T(4, 7.5, "Makan atas kayu, kaki dalam air")]),
    S("3659", 14, 21, 0.5, text=[T(1, 5.8, "Sambung: keluar hutan")]),
 ]),
 "09": (["KELUAR HUTAN", "TIBA-TIBA MASUK BANDAR?!"], "emotive", [
    S("3664", 26.5, 29.5, 0.8),
    S("3665", 0, 11.9, 0.8, punch=[4.6], kw=[K(4.6, "TAKE OFF!")], text=[T(0.3, 4, "Terjun terakhir sebelum balik")]),
    S("3662", 0, 12, 0.4, text=[T(0.3, 5, "Perjalanan pulang", "12:38")]),
    S("3663", 0, 10, 0.4, text=[T(0.3, 5, "Hampir sampai", "12:58")]),
    S("3664", 0, 26.5, 1.0, subs=True, punch=[22.1], kw=[K(22.1, "JALAN RAYA?!")], text=[T(0.5, 4, "", "13:11"), T(9.5, 5, "Garisan penamat")]),
    S("3664", 29.5, 35, 1.0, subs=True, text=[T(1.5, 3.8, "Tamat. Berbaloi tak?")]),
 ]),
 "10": (["BERBALOI KE", "HIKING BUKIT WAWASAN?"], "emotive", [
    S("3631", 9.5, 12.5, 0.7, punch=[1.0]),
    S("3610", 0, 2.5, 0.6, look="film", flash="film", text=[T(0.1, 2.3, "", "06:55")]),
    S("3611", 8.4, 11.6, 1.0, subs=True),
    S("3624", 5, 8, 0.4),
    S("3662", 2, 4, 0.4),
    S("3626", 1, 4, 0.6, flash="bw", kw=[K(0.1, "AIR TERJUN!", 2.2)]),
    S("3627", 11.5, 15, 1.0, subs=True),
    S("3629", 20.5, 24, 0.8),
    S("3618", 6, 9.5, 1.0, subs=True),
    S("3653", 0, 2.3, 0.8),
    S("3643", 24.3, 31.5, 1.0, subs=True),
    S("3644", 0, 2.8, 1.0, subs=True),
    S("3645", 9, 12.5),
    S("3646", 7, 10),
    S("3649", 7.9, 10, 1.0, subs=True),
    S("3658", 0, 3, 0.6),
    S("3664", 26.8, 30.6, 1.0, subs=True),
    S("3641", 15, 22, 0.5, text=[T(0.5, 6.3, "Follow untuk trip seterusnya", "BUKIT WAWASAN")]),
 ]),
}

for rid, (hl, music, shots) in R.items():
    e = {"id": rid, "out": f"renders/reel_{rid}.mp4", "headline": hl, "hook_s": 3.0, "music": music, "shots": shots}
    json.dump(e, open(f"edit_r{rid}.json", "w"), ensure_ascii=False, indent=1)
    seen, dup = [], []
    for s in shots:
        k = (s["c"], s.get("img", False))
        for (kk, a, b) in seen:
            if kk == k and s["in"] < b and s["out"] > a:
                dup.append(s["c"])
        seen.append((k, s["in"], s["out"]))
    print(rid, round(sum(s["out"] - s["in"] for s in shots), 1), "s", len(shots), "shot", "BERTINDIH:" + ",".join(dup) if dup else "")
