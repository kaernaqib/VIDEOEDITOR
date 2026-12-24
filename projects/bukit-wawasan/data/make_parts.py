"""Jana data/edit_p1..p5.json: 10 reel dipadatkan jadi 5 part dokumentari TikTok (dia minta 24 Dis).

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


P = {
 "p1": (["HUTAN RAHSIA", "TENGAH PUCHONG"], [
    S("3626", 0, 4.6, 0.3, flash="bw", vo=[V(0.2, "Tengah-tengah Puchong... ada hutan yang ramai orang tak tahu pun wujud.")]),
    S("3610", 0, 6, 0.4, look="film", flash="film", text=[T(0.1, 2.5, "", "06:55 · PAGI")],
      vo=[V(0.6, "Pagi tu, belum pukul tujuh lagi. Geng ni isi perut dulu.")]),
    S("3611", 0, 11.6, 1.0, subs=True, punch=[10.4], kw=[K(10.4, "3 JAM LAGI?!", 1.2)]),
    S("3622", 0.5, 7, 0.3, vo=[V(0.2, "Destinasi hari ni: Bukit Wawasan. Sebahagian dari Hutan Simpan Ayer Hitam.")]),
    S("3624", 2, 9, 0.3, vo=[V(0.2, "Tapi ni bukan hutan rekreasi biasa. Ni hutan penyelidikan, diurus Universiti Putra Malaysia sejak tahun sembilan puluh enam.")]),
    S("3625", 0, 5, 0.4, vo=[V(0.3, "Lima belas minit masuk hutan... bunyi air mula kedengaran.")]),
    S("3638", 0, 4, 0.4, vo=[V(0.6, "Dan ni dia. Air terjun pertama.")]),
    S("3641", 2, 6, 0.4, vo=[V(0.3, "Air dia jernih, sampai nampak dasar.")]),
    S("3641", 9.5, 10.5, 0, freeze=True, dim=True,
      info={"title": "HUTAN SIMPAN AYER HITAM", "big": "1,248", "unit": "HEKTAR",
            "lines": ["Diurus UPM sejak 1996", "Hutan penyelidikan & pembelajaran", "Antara hutan terakhir di Lembah Klang"]},
      vo=[V(0.5, "Hutan simpan ni luasnya seribu dua ratus empat puluh lapan hektar. Antara hutan terakhir yang masih tinggal kat Lembah Klang. Jadi setiap langkah dalam ni... memang rare.")]),
    S("3640", 0.3, 4, 0.4, vo=[V(0.3, "Tapi geng ni datang bukan nak belajar. Diorang datang nak terjun.")], endtext="PART 2: SIAPA BERANI TERJUN?"),
 ]),
 "p2": (["SIAPA BERANI", "TERJUN DULU?"], [
    S("3631", 8.3, 12.5, 0.9, punch=[2.2], vo=[V(0.1, "Air sejuk, dalam... siapa berani terjun dulu?")]),
    S("3627", 3, 18.3, 0.8, subs=True, punch=[9.6], kw=[K(9.6, "BOOM!")], vo=[V(0.3, "Orang pertama naik atas batu.")]),
    S("3629", 13, 26, 0.8, punch=[8.3], kw=[K(8.3, "SPLASH!")], vo=[V(0.3, "Yang ni pulak... lama sangat fikir.")]),
    S("3619", 4, 15, 0.8, punch=[7], kw=[K(7, "GAYA BEBAS!")], vo=[V(0.3, "Ada yang jalan atas kayu dulu, baru lompat.")]),
    S("3617", 0.5, 4, 0.4, vo=[V(0.3, "Lepas terjun, cabaran kedua. Siapa paling lama boleh terapung?")]),
    S("3618", 0, 10.9, 1.0, subs=True, punch=[9.6], kw=[K(9.6, "10!", 1.3)]),
    S("3617", 6, 7, 0, freeze=True, dim=True,
      info={"title": "TAHU TAK?", "big": "DIPTEROKARPA", "unit": "HUTAN PAMAH",
            "lines": ["Keluarga pokok meranti & keruing", "Pernah dibalak dulu", "Kini makmal hidup pelajar perhutanan UPM"]},
      vo=[V(0.5, "Sambil diorang terapung, cuba tengok pokok sekeliling. Ni hutan pamah dipterokarpa. Keluarga pokok macam meranti dan keruing. Hutan ni pernah dibalak dulu. Sekarang, dia jadi makmal hidup untuk pelajar perhutanan UPM.")]),
    S("3639", 0, 3, 0.4, vo=[V(0.2, "Lepas ni... geng ni salah jalan.")], endtext="PART 3: SALAH JALAN"),
 ]),
 "p3": (["SALAH JALAN", "TENGAH HUTAN"], [
    S("3643", 24, 30, 1.0, subs=True, punch=[2.3], kw=[K(2.3, "TERLAJAK!")]),
    S("3642", 0, 6, 0.4, text=[T(0.1, 2.5, "", "10:03")], vo=[V(0.3, "Pukul sepuluh pagi. Trail makin sesak, ramai yang berhenti rehat.")]),
    S("3643", 0, 15.2, 1.0, subs=True),
    S("3643", 19.4, 24.2, 1.0, subs=True),
    S("3643", 30, 36.5, 1.0, subs=True),
    S("3643", 33, 34, 0, freeze=True, dim=True,
      info={"title": "PENGAJARAN", "big": "1 TRAIL", "unit": "YANG SAH",
            "lines": ["Pintu A & B, puncak yang sama", "Ditanda nombor & penanda warna", "Laluan lain: amaran, kompaun, mahkamah"]},
      vo=[V(0.5, "Ni pengajaran penting. Kat Bukit Wawasan, cuma ada satu trail yang sah. Masuk ikut pintu A atau pintu B, dua-dua sampai puncak yang sama. Trail ni ditanda dengan nombor dan penanda warna. Laluan lain? Jabatan Perhutanan boleh bagi amaran, kompaun, sampai ke mahkamah.")]),
    S("3644", 0, 13.5, 1.0, subs=True, kw=[K(6.6, "AIR TERJUN KEDUA!", 1.6)]),
    S("3648", 2, 7, 0.4, vo=[V(0.3, "Air terjun kedua. Lagi tinggi, lagi deras.")]),
    S("3645", 12, 18, 0.4, vo=[V(0.5, "Masuk bawah dia... rasa macam kena urut.")]),
    S("3654", 0, 2.8, 1.0, subs=True),
    I("3654", 2.0, flash="shutter"),
    I("3656", 2.0, flash="shutter"),
    S("3647", 6, 10, 0.4, vo=[V(0.3, "Tapi nak keluar dari sini... kena lalu bukit yang pacak gila.")], endtext="PART 4: BUKIT PACAK"),
 ]),
 "p4": (["BUKIT PACAK", "BATU LICIN"], [
    S("3649", 8, 14, 1.0, subs=True, punch=[0.9], kw=[K(0.9, "LAJU GILA!")]),
    S("3649", 0, 7.5, 1.0, subs=True),
    S("3649", 24, 30, 0.35, vo=[V(0.3, "Tanah merah, akar kayu, batu licin. Satu langkah salah... memang jatuh.")]),
    S("3649", 44, 52, 1.0, subs=True, punch=[2.4], kw=[K(2.4, "PENAT!", 1.2)]),
    S("3649", 60, 63, 0.35, vo=[V(0.3, "Tapi penat tu... berbaloi.")]),
    S("3658", 0, 6, 0.4, text=[T(0.1, 2.5, "", "11:26")], vo=[V(0.6, "Hadiah paling sedap: nasi lemak bungkus, tepi air terjun.")]),
    S("3659", 0, 6, 0.4, vo=[V(0.5, "Makan atas kayu, kaki rendam dalam air. Ni la nikmat hiking.")]),
    S("3659", 8, 9, 0, freeze=True, dim=True,
      info={"title": "ADAB DALAM HUTAN", "big": "BAWAK BALIK", "unit": "SAMPAH KORANG",
            "lines": ["Bungkus & plastik bawak keluar", "Jangan buang sisa dalam sungai", "Jangan bagi makan monyet"]},
      vo=[V(0.5, "Tapi ingat. Dalam hutan takde tong sampah. Bungkus nasi lemak, botol, plastik... semua bawak balik. Dan jangan bagi monyet makan. Biar diorang cari makan sendiri.")]),
    S("3665", 0, 9, 0.8, punch=[4.6], kw=[K(4.6, "TAKE OFF!")], vo=[V(0.2, "Satu terjun terakhir... sebelum balik.")], endtext="PART 5: KELUAR HUTAN"),
 ]),
 "p5": (["KELUAR HUTAN", "TERUS MASUK BANDAR?!"], [
    S("3664", 20, 24.5, 1.0, subs=True, punch=[3.1], kw=[K(3.1, "JALAN RAYA?!", 1.4)]),
    S("3662", 0, 6, 0.35, text=[T(0.1, 2.5, "", "12:38")], vo=[V(0.5, "Perjalanan pulang. Dah hampir lima jam dalam hutan.")]),
    S("3663", 0, 5, 0.35, vo=[V(0.3, "Hutan makin terang. Hujung trail dah dekat.")]),
    S("3664", 9, 19.8, 1.0, subs=True, text=[T(0.3, 4, "Garisan penamat", "13:11")]),
    S("3664", 24.5, 35, 1.0, subs=True),
    S("3664", 32, 33, 0, freeze=True, dim=True,
      info={"title": "HUTAN SIMPAN AYER HITAM",
            "bars": [{"label": "SEBELUM 1996", "val": 3500, "text": "±3,500 ha", "color": "#7FD36B"},
                     {"label": "SEKARANG", "val": 1248, "text": "1,248 ha"}],
            "lines": ["Hampir 2/3 dah hilang"]},
      vo=[V(0.5, "Dan sebab tu la hutan ni penting. Sebelum tahun sembilan puluh enam, Hutan Simpan Ayer Hitam luasnya lebih kurang tiga ribu lima ratus hektar. Sekarang? Tinggal seribu dua ratus empat puluh lapan je. Hampir dua pertiga dah hilang. Dan bandar... terus membesar kat sekeliling dia.")]),
    S("3641", 15, 20, 0.4, vo=[V(0.3, "Jadi kalau korang datang sini, ikut trail, bawak balik sampah. Jaga hutan ni. Sebab bila dah hilang... dia takkan datang balik.")],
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
        E = {"id": k, "out": f"renders/bukit_wawasan_part{n}.mp4", "headline": head, "tag": f"PART {n}/5",
             "hook_s": 3.0, "music": "piano", "music_duck": 0.09, "shots": shots}
        json.dump(E, open(Path(__file__).resolve().parent / f"edit_{k}.json", "w"), ensure_ascii=False, indent=1)
        print(f"{k}: {len(shots)} shot, {t:.1f} s, VO {sum(b - a for a, b in vo):.0f} s")
    print(f"aksara VO: {chars}")


if __name__ == "__main__":
    main()
