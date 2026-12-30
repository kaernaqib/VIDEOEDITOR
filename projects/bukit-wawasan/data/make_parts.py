"""Jana data/edit_p1..p4.json: 10 reel dipadatkan jadi 4 part dokumentari TikTok (dia minta 24 Dis; part terjun & terapung dibuang, VO santai).

Setiap part: hook padat (momen terbaik + VO), cerita ikut masa dengan narrator ElevenLabs (Daud M Narrator),
cakap asal dikekalkan pada momen kelakar, freeze frame + kad infografik ilmu di hujung, kemudian teaser part seterusnya.
Fakta (disemak 24 Dis): Bukit Wawasan dalam Hutan Simpan Ayer Hitam, Puchong; 1,248 ha; dipajak ke UPM 1996 untuk
penyelidikan & pendidikan; hutan pamah dipterokarpa yang pernah dibalak; dulu ~3,500 ha sebelum 1996 (abstrak UPM);
satu trail sah (pintu A & B ke puncak sama, bertanda), laluan lain boleh kena amaran / kompaun / mahkamah oleh JPNS
(The Star, 21 Mei 2024).

usage: PY make_parts.py --src FOLDER_FOOTAGE --work FOLDER_KERJA   (perlu ElevenLabs untuk kira panjang VO)
"""
import argparse, glob, json, os, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from make_edits import S, I, T, K  # noqa: E402
from tts_eleven import tts  # noqa: E402


def V(at, text):
    return {"at": at, "text": text}


P = {   # 30 Dis: ayat VO ditulis / diluluskan oleh dia sendiri; tiada lokasi, tiada peta
 "p1": (["AIR TERJUN RAHSIA", "DALAM HUTAN"], [
    S("3626", 0, 4.6, 0.3, flash="bw", vo=[V(0.2, "Nak sampai air terjun ni... kena bangun pagi buta, redah hutan, dan kene hiking macam roller coaster.")]),
    S("3610", 0, 6, 0.4, look="film", flash="film", text=[T(0.1, 2.5, "", "06:55 · PAGI")],
      vo=[V(3.2, "Pagi buta, belum pukul tujuh. Misi pertama? Carbo loading dulu.")]),
    S("3611", 0, 11.6, 1.0, subs=True, punch=[10.4], kw=[K(10.4, "3 JAM LAGI?!", 1.2)]),
    S("3622", 0.5, 7, 0.3, vo=[V(0.3, "Masuk je hutan... terus lain dunia. Redup, sejuk, bunyi serangga je.")]),
    S("3624", 3, 6, 0.4),
    S("3625", 0, 5, 0.4, vo=[V(0.3, "Hampir dua jam berjalan... tiba-tiba dengar bunyi air. Fuhh.")]),
    S("3638", 0, 4, 0.4, vo=[V(0.5, "Haa, ni dia. Air terjun pertama.")]),
    S("3641", 2, 6, 0.4, vo=[V(0.3, "Jernih gila, sampai nampak batu kat dasar.")]),
    S("3641", 9.5, 10.5, 0, freeze=True, dim=True, info={"big": "TEMPAT HEALING", "unit": "PALING BERBALOI"},
      vo=[V(0.5, "Bunyi air terjun, angin sepoi-sepoi bahasa... semua stress terus hilang.")]),
    S("3640", 0.3, 4, 0.4, vo=[V(0.3, "Korang tahu tak lokasi ni kat mana? Cuba komen.")], endtext="PART 2: SALAH JALAN"),
 ]),
 "p2": (["SALAH JALAN", "TENGAH HUTAN"], [
    S("3643", 24, 30, 1.0, subs=True, punch=[2.3], kw=[K(2.3, "TERLAJAK!")]),
    S("3642", 0, 6, 0.4, text=[T(0.1, 2.5, "", "10:03")], vo=[V(0.3, "Pukul sepuluh. Ramai gila orang, macam pasar malam.")]),
    S("3643", 0, 15.2, 1.0, subs=True),
    S("3643", 19.4, 24.2, 1.0, subs=True),
    S("3643", 30, 36.5, 1.0, subs=True),
    S("3643", 33, 34, 0, freeze=True, dim=True, info={"big": "DEKAT JE", "unit": "RUPANYA..."},
      vo=[V(0.5, "Rupanya... air terjun kedua tu dekat je. Kitorang je yang laju sangat.")]),
    S("3644", 0, 13.5, 1.0, subs=True, kw=[K(6.6, "AIR TERJUN KEDUA!", 1.6)]),
    S("3648", 2, 7, 0.4, vo=[V(0.3, "Yang ni lagi tinggi... lagi best.")]),
    S("3645", 12, 18, 0.4, vo=[V(0.5, "Duduk bawah air terjun... rasa macam dapat massage free.")]),
    S("3654", 0, 2.8, 1.0, subs=True),
    I("3654", 2.0, flash="shutter"),
    I("3656", 2.0, flash="shutter"),
    S("3647", 6, 10, 0.4, vo=[V(0.3, "Tapi nak balik... kena redah bukit yang pacak gila.")], endtext="PART 3: BUKIT PACAK"),
 ]),
 "p3": (["BUKIT PACAK", "BATU LICIN"], [
    S("3649", 8, 14, 1.0, subs=True, punch=[0.9], kw=[K(0.9, "LAJU GILA!")]),
    S("3649", 0, 7.5, 1.0, subs=True),
    S("3649", 24, 30, 0.35, vo=[V(0.3, "Tanah merah, akar kayu, batu licin. Silap pijak... memang gone.")]),
    S("3649", 44, 52, 1.0, subs=True, punch=[2.4], kw=[K(2.4, "PENAT!", 1.2)]),
    S("3649", 60, 63, 0.35, vo=[V(0.3, "Dah member kuat menekan. Memang penat lah.")]),
    S("3658", 0, 6, 0.4, text=[T(0.1, 2.5, "", "11:26")], vo=[V(0.5, "Dah habis kene tekan... kita carbo loading dulu gaiss.")]),
    S("3659", 0, 6, 0.4, vo=[V(0.5, "Makan dalam sungai, kaki rendam dalam air sejuk. Nikmat dia lain macam.")]),
    S("3659", 8, 9, 0, freeze=True, dim=True, info={"big": "BAWAK MASUK", "unit": "MAKE SURE BAWAK BALIK"},
      vo=[V(0.5, "Satu je pesan: apa yang korang bawak masuk... make sure bawak balik.")]),
    S("3659", 14, 18, 0.4, vo=[V(0.3, "Perut kenyang, hati pun dah senang. Jom balik.")], endtext="PART 4: KELUAR HUTAN"),
 ]),
 "p4": (["KELUAR HUTAN", "TERUS MASUK BANDAR?!"], [
    S("3664", 20, 24.5, 1.0, subs=True, punch=[3.1], kw=[K(3.1, "JALAN RAYA?!", 1.4)]),
    S("3662", 0, 6, 0.35, text=[T(0.1, 2.5, "", "12:38")], vo=[V(0.5, "Perjalanan balik. Dah dekat lima jam dalam hutan.")]),
    S("3663", 0, 5, 0.35, vo=[V(0.3, "Hutan makin terang... macam dah nak sampai je.")]),
    S("3664", 9, 19.8, 1.0, subs=True, text=[T(0.3, 4, "Garisan penamat", "13:11")]),
    S("3664", 24.5, 35, 1.0, subs=True),
    # recap laju (ganti peta): VO satu baris melimpah atas 5 shot pendek
    S("3643", 25.5, 27.3, 0, flash="film", vo=[V(0.3, "Lima jam. Dua air terjun. Satu bukit pacak. Satu kali sesat. Dan satu bungkus nasi lemak paling sedap hari tu.")]),
    S("3648", 3, 4.8, 0),
    S("3649", 8.5, 10.3, 0),
    S("3645", 14, 15.8, 0),
    S("3658", 1, 3.6, 0),
    S("3641", 15, 20, 0.4, vo=[V(0.3, "Penat, sesat, basah... tapi bila tengok air terjun ni, semua berbaloi. Lokasi? Tu rahsia kita. Follow untuk trip seterusnya.")],
      endtext="FOLLOW UNTUK TRIP SETERUSNYA"),
 ]),
}


def clip_len(src, c):
    f = [x for x in sorted(glob.glob(os.path.join(src, f"*IMG_{c}.*"))) if not x.upper().endswith(".JPG")][0]
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)


def fit(sh, src, vocache):
    """Panjangkan shot supaya VO (dan teks teaser) muat; VO tak muat dalam klip boleh melimpah ke shot seterusnya."""
    end = 0.0
    for x in sh.get("vo", []):
        _, d, _ = tts(x["text"], vocache)
        x["dur"] = round(d, 2)
        end = max(end, x["at"] + d + 0.35)
    et = sh.pop("endtext", None)
    if et:
        sh.setdefault("text", []).append(T(round(end, 2), 3.0, et))
        end += 3.2
    if not end:
        return sh
    if sh.get("anim"):
        return sh
    if sh.get("freeze") or sh.get("img"):
        sh["out"] = round(sh["in"] + max(end, sh["out"] - sh["in"]), 2)
    else:
        sh["out"] = round(min(clip_len(src, sh["c"]) - 0.05, max(sh["out"], sh["in"] + end)), 2)
    return sh


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--src", required=True); ap.add_argument("--work", required=True)
    ap.add_argument("only", nargs="*")
    A = ap.parse_args()
    words = json.load(open(Path(__file__).resolve().parent / "words.json", encoding="utf-8"))
    vocache = Path(A.work) / "vo"
    chars = 0
    for k, (head, shots) in P.items():
        if A.only and k not in A.only:
            continue
        n = int(k[1:])
        shots = [fit(dict(s, vo=[dict(v) for v in s.get("vo", [])]), A.src, vocache) for s in shots]
        # semak VO tak bertindih dengan cakap asal (shot subs) atau VO lain
        t, vo, sp = 0.0, [], []
        for s in shots:
            for x in s.get("vo", []):
                vo.append((t + x["at"], t + x["at"] + x["dur"])); chars += len(x["text"])
            if s.get("subs"):
                sp += [(t + w["s"] - s["in"], t + w["e"] - s["in"]) for w in words.get(s["c"], []) if s["in"] <= w["s"] < s["out"]]
            t += s["out"] - s["in"]
        for a, b in vo:
            for c, d in sp + [v for v in vo if v != (a, b)]:
                if a < d and c < b:
                    print(f"  AMARAN {k}: VO {a:.1f}-{b:.1f}s bertindih {c:.1f}-{d:.1f}s")
                    break
        E = {"id": k, "out": f"renders/bukit_wawasan_part{n}.mp4", "headline": head, "tag": f"PART {n}/4",
             "hook_s": 3.0, "music": "piano", "music_duck": 0.09,
             "sub_y": 1320, "grade": "cinematic", "shots": shots}   # 24 Dis: subtitle lower third, grade cinematic
        json.dump(E, open(Path(__file__).resolve().parent / f"edit_{k}.json", "w"), ensure_ascii=False, indent=1)
        print(f"{k}: {len(shots)} shot, {t:.1f} s, VO {sum(b - a for a, b in vo):.0f} s")
    print(f"aksara VO: {chars}")


if __name__ == "__main__":
    main()
