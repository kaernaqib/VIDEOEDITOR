"""Bina data/doc/part2..5.json (siri dokumentari, 18 Dis). Gaya sama Part 1 v5 yang diluluskan:
narator ElevenLabs Daud M (multilingual_v2, speed 1.15), lagu ElevenLabs Music travel seimbang ikut bahagian,
lagu 0.20 dan turun bila narator / orang dalam video bercakap, freeze + kad ilmu, penutup "Tengok Part N lepas ni".
Fakta & sumber: SIRI_DOKU.md."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..")
probe = json.load(open(os.path.join(D, "probe.json")))
idx = {n.split("IMG_")[1][:4]: n for n in probe}

VOICE = {"voice": "VbhRlZCHaUh9hxeUyRBD", "model": "eleven_multilingual_v2",
         "voice_settings": {"stability": 0.35, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True, "speed": 1.15}}
GLOBAL = ["modern cinematic travel vlog music", "instrumental", "balanced drama, not epic", "acoustic and electronic blend"]
AVOID = ["vocals", "singing", "lyrics", "epic trailer", "heavy orchestral", "braams", "extreme drama"]
STY = {
    "fun": (["playful", "light", "ukulele and claps", "quirky pizzicato", "fun travel vlog"], 0.9),
    "intro": (["light ambient pulse", "curious", "anticipation", "soft"], 0.9),
    "climb": (["adventurous", "hype", "upbeat percussion", "indie folk electronic", "claps and stomps", "driving but light", "fun"], 0.9),
    "build": (["building", "anticipation", "rising swell", "drum build"], 1.0),
    "summit": (["relief", "euphoric but calm", "peaceful travel music", "airy acoustic guitar", "warm pads", "gentle piano", "breathtaking", "serene"], 1.15),
    "story": (["calm", "soft piano", "ambient", "reflective"], 0.9),
    "rain": (["mellow", "lo-fi", "night rain mood", "soft keys", "slightly uncertain"], 0.9),
    "tense": (["light tension", "curious", "pulsing", "playful suspense"], 0.9),
    "outro": (["hopeful", "light travel groove", "warm acoustic guitar", "curious"], 1.0),
    "finale": (["hopeful", "warm", "uplifting", "gentle travel anthem", "acoustic guitar and piano", "grateful"], 1.1),
}


def V(text, clips, cards=None, **kw):
    b = {"vo": text, "clips": clips}
    if cards: b["cards"] = cards
    b.update(kw); return b


def N(*clips, **kw):
    b = {"clips": list(clips)}; b.update(kw); return b


def burst(imgs, each=0.3):
    out = []
    for img in imgs.split():
        d = probe[idx[img]]["dur"]; a = round(min(0.6, max(0, d - each - 0.05)), 2)
        out.append([img, a, round(a + each, 2), {"sfx": [[a + 0.02, "shutter"]]}])
    return N(*out)


def cont(n, sub):
    return {"at": sub[0], "y": 0.40, "rows": [["pill", "BERSAMBUNG"], ["title", f"TENGOK PART {n} LEPAS NI →"], ["text", sub[1]]]}


def part(n, title, hook, plan):
    """plan: senarai (gaya_muzik, [beat...]); bahagian lagu tamat pada beat pertama bahagian seterusnya."""
    beats, secs = [], []
    for k, (style, bs) in enumerate(plan):
        secs.append({"name": f"{k + 1} {style}", "styles": STY[style][0], "gain": STY[style][1], "start": len(beats)})
        beats += bs
    for k, s in enumerate(secs):
        s["to_beat"] = secs[k + 1]["start"] if k + 1 < len(secs) else None
        del s["start"]
    spec = {"part": n, "of": 5, "series": "2 GUNUNG 2 HARI", "title": title, "hook": hook, "hook_end": 6.5, **VOICE,
            "music": {"gain": 0.20, "vo_duck": 0.42, "speech_duck": 0.4, "eleven": {"global": GLOBAL, "avoid": AVOID, "sections": secs}},
            "beats": beats}
    p = os.path.join(D, "data", "doc", f"part{n}.json")
    json.dump(spec, open(p, "w"), ensure_ascii=False, indent=1)
    vo = sum(len(b.get("vo", "")) for b in beats)
    print(f"part{n}: {len(beats)} beat, {vo} aksara VO")


SRC_GB = "Sumber: Gunung Bagging (2024)"

# ---------------- PART 2: Atas Puncak Baling ----------------
part(2, "Part 2: Atas puncak Baling (live, lautan awan, ESOK: PULAI, turun) + bukit batu kapur gudang biodiversiti",
     ["ATAS", "PUNCAK", "BALING"], [
    ("fun", [
        V("Sampai je puncak, semua orang sibuk nak *live*. Masalahnya...", [["4627", 17.5, None]]),
        N(["4627", 22.4, 23.87, {"sfx": [[23.2, "boing"]], "punch": [22.5]}]),
    ]),
    ("summit", [
        V("Ni Part dua. Atas puncak Gunung Baling, bawah kaki diorang... *lautan awan*.", [["4594", 0, None], ["4629", 0, None]]),
        burst("4765 4766 4767 4768 4769 4770 4771 4772 4773 4774 4775 4776"),
        N(["4628", 3.0, 9.5, {"kw": [[7.0, "ESOK: PULAI"]]}]),
        V("Yang sana tu, Gunung *Pulai*. Target esok. Lebih tinggi, *{620 meter|enam ratus dua puluh meter}*. Jarak dua puncak ni, lebih kurang *{3 km|tiga kilometer}* je.",
          [["4628", 9.5, None], ["4630", 4.0, None]], pad=1.5,
          cards=[{"at": "Gunung", "y": 0.38, "rows": [["pill", "BALING VS PULAI"], ["bars", [["Gunung Baling", 546], ["Gunung Pulai", 620]], "m"],
                                                      ["text", "Jarak antara dua puncak: ~3 km"], ["src", SRC_GB]]}]),
        burst("4640 4641 4642 4643 4644 4645 4646 4647 4648 4649 4650 4651 4652 4653"),
        N(["4631", 0, 4, {"kw": [[0.3, "TAHNIAH!"]], "sfx": [[0.4, "ding"]]}]),
    ]),
    ("story", [
        V("Tapi tahu tak, bukit batu kapur macam ni sebenarnya *gudang* biodiversiti? Lebih seribu dua ratus spesies tumbuhan berbunga hidup atas bukit batu kapur Semenanjung. Tu kira-kira *14 peratus* flora Semenanjung. Dan satu daripada lima spesies tu *endemik*. Tak jumpa tempat lain dalam dunia.",
          [["4594", 3.0, "freeze"]],
          cards=[{"at": "Lebih", "end": "Dan", "y": 0.38, "rows": [["pill", "BUKIT BATU KAPUR"], ["big", "1,216"], ["text", "spesies tumbuhan berbunga hidup di bukit batu kapur Semenanjung, kira-kira 14% flora Semenanjung"]]},
                 {"at": "Dan", "y": 0.38, "rows": [["pill", "BUKIT BATU KAPUR"], ["big", "21%"], ["text", "daripadanya endemik: hanya ada di Semenanjung, tiada di tempat lain"],
                                                   ["src", "Sumber: Clements et al., \"Limestone Karsts of Southeast Asia\", BioScience (2006)"]]}]),
    ]),
    ("climb", [
        V("Lepas puas tengok awan, misi seterusnya: *turun*. Dan turun batu kapur ni, lagi seram dari naik.", [["4630", 0, None], ["4607", 0, 1.5]]),
        N(["4632", 3.0, 8.1]),
        N(["4633", 14.5, 22.0, {"sfx": [[15.2, "boing"]]}]),
    ]),
    ("outro", [
        V("Gunung pertama, *settle*. Tapi perut dah mula berbunyi. Part tiga: *carbo loading*. Tengok lepas ni.",
          [["4633", 0, None]], pad=2.6, cards=[cont(3, ["Part", "Carbo loading & malam hujan"])]),
    ]),
])

# ---------------- PART 3: Carbo Loading & Malam Hujan ----------------
part(3, "Part 3: Carbo loading (#1-#4) & malam hujan di pekan Baling + Peristiwa Baling 1955",
     ["CARBO", "LOADING", "DULU GUYS"], [
    ("fun", [
        N(["4599", 0, 1.7], ["4753", 2.3, 4.2], ["4591", 0, 1.8], ["4785", 0, 2.0, {"sfx": [[1.6, "boing"]]}]),
        V("Ni Part tiga. Dalam dua hari, ayat ni keluar *berkali-kali*. Carbo loading. Dan sebenarnya, benda ni memang wujud dalam sains sukan.",
          [["4598", 0, None], ["4635", 0, None]]),
        V("Atlet ketahanan makan lebih karbohidrat sebelum acara, supaya otot simpan lebih banyak *glikogen*, bahan api tenaga. Geng ni? Ambil serius. Sangat serius.",
          [["4636", 0, None], ["4707", 0, None]], pad=1.2,
          cards=[{"at": "Atlet", "y": 0.38, "rows": [["pill", "CARBO LOADING"], ["title", "ISI TANGKI GLIKOGEN"],
                                                     ["text", "Strategi atlet ketahanan: tambah karbohidrat sebelum aktiviti panjang supaya otot simpan lebih glikogen, sumber tenaga utama."]]}]),
        N(["4599", 0, 6, {"kw": [[0.4, "CARBO LOADING #1"]], "sfx": [[0.5, "ding"]]}]),
        N(["4753", 2.3, 8.6, {"kw": [[2.5, "CARBO LOADING #2"]], "sfx": [[2.5, "ding"]]}]),
        burst("4736 4737 4738 4739 4740 4741 4742 4743 4744 4745 4746"),
        N(["4591", 0, 13, {"kw": [[0.4, "CARBO LOADING #3"]], "punch": [11.2], "sfx": [[0.5, "ding"]]}]),
    ]),
    ("rain", [
        V("Malam tu, hujan turun lebat atas pekan Baling. Tapi tetap...", [["4791", 0, None]]),
        N(["4785", 0, 11, {"kw": [[0.4, "CARBO LOADING #4"]], "sfx": [[0.5, "ding"]]}]),
        N(["4786", 0, 11.1]),
    ]),
    ("story", [
        V("Pekan kecil ni sebenarnya pernah masuk buku sejarah. Disember 1955, Tunku Abdul Rahman duduk semeja dengan ketua komunis, *Chin Peng*, di sebuah sekolah di Baling. Rundingan tu gagal. Tapi ia jadi antara detik penting sebelum *merdeka*.",
          [["4786", 2.5, "freeze"]],
          cards=[{"at": "Disember", "end": "Rundingan", "y": 0.38, "rows": [["pill", "PERISTIWA BALING"], ["big", "28-29 DIS 1955", "#f6d34a", 110],
                                                                            ["text", "Tunku Abdul Rahman bertemu Chin Peng (PKM) di Government English School, Baling"]]},
                 {"at": "Rundingan", "y": 0.38, "rows": [["pill", "PERISTIWA BALING"], ["title", "RUNDINGAN GAGAL"],
                                                         ["text", "PKM tolak tawaran pengampunan. Tunku teruskan langkah ke kemerdekaan 1957."],
                                                         ["src", "Sumber: Nor Azlah Sham Rambely, AHJMM UUM (2026); rekod Baling Talks"]]}]),
    ]),
    ("outro", [
        V("Hujan tak berhenti. Esok subuh, gunung kedua. Jadi ke tak? Tengok *Part 4* lepas ni.",
          [["4786", 6.0, None]], pad=2.6, cards=[cont(4, ["Tengok", "Gunung Pulai, 620 m"])]),
    ]),
])

# ---------------- PART 4: Gunung Pulai ----------------
part(4, "Part 4: Gunung Pulai (warm-up lagi, daki gelap, puncak 620 m, photobomb, kilas balik Baling) + artifak 17,000 tahun",
     ["GUNUNG PULAI", "620 M", "17,000 TAHUN"], [
    ("intro", [
        V("Gunung kedua. Lebih tinggi, lebih curam. Dan dalam gua-gua gunung ni, ada jejak manusia berusia *{17,000|tujuh belas ribu}* tahun.",
          [["4872", 0, None], ["4853", 6.0, None]]),
        N(["4792", 2.0, 10.0, {"kw": [[2.3, "WARM-UP LAGI!"]], "sfx": [[2.3, "boing"]]}]),
    ]),
    ("climb", [
        V("Ni Part empat. Jam empat pagi, hujan dah berhenti. Misi diteruskan.", [["4844", 0, None]]),
        N(["4793", 0, 10]),
        V("Gunung Pulai tak boleh naik suka-suka. Kena ada *guide* tempatan, dan permit Jabatan Perhutanan. Trek dia? Hampir *menegak*.",
          [["4848", 0, None, {"eq": "gamma=1.2"}], ["4850", 0, None]], pad=1.2,
          cards=[{"at": "Kena", "y": 0.38, "rows": [["pill", "GUNUNG PULAI"], ["text", "Wajib guide tempatan + permit perhutanan"],
                                                   ["text", "Naik ~2 jam, panjat batu hampir menegak"], ["src", SRC_GB]]}]),
        N(["4846", 2.0, 8.5], ["4846", 11.8, 13.7]),
        N(["4847", 16.8, 21.5, {"sfx": [[20.5, "boing"]]}]),
        N(["4849", 0, 6, {"punch": [1.8]}], ["4795", 0, 7.7]),
    ]),
    ("build", [
        V("Dan bila langit mula cerah...", [["4870", 0, None], ["4871", 0, None]]),
    ]),
    ("summit", [
        N(["4872", 0, 6, {"kw": [[0.3, "PUNCAK PULAI"]]}], ["4875", 0, 3]),
        N(["4856", 0, 4.5, {"kw": [[0.3, "PHOTOSHOOT"]]}], ["4857", 0, 7.5, {"kw": [[4.0, "PHOTOBOMB!"]], "sfx": [[4.0, "scratch"]]}]),
        N(["4799", 0, 6.6], ["4603", 0, 1.6, {"flash": [[0.05, "SEMALAM", "film"]], "kw": [[0.1, "SEMALAM: BALING"]]}], ["4799", 6.6, 10.0, {"punch": [6.7]}]),
    ]),
    ("story", [
        V("Tapi rahsia sebenar Gunung Pulai ada dalam perut dia. Tahun 2020, Jabatan Warisan Negara jumpa lebih *100 artifak* zaman batu dalam gua-gua di sini. Alat batu, serpihan tembikar, cengkerang siput. Umur dia? Dianggar *{17,000|tujuh belas ribu}* tahun. Dan orang tempatan ada cerita sendiri: di Gua Kelambu, kononnya Sang Kelembai sumpah tetamu kenduri yang bising, jadi *batu*.",
          [["4853", 5.0, "freeze"]],
          cards=[{"at": "Tahun", "end": "Umur", "y": 0.38, "rows": [["pill", "GUA GUNUNG PULAI"], ["big", "100+"],
                                                               ["text", "artifak Paleolitik: alat batu, tembikar, cengkerang siput (Gua Kelambu, Gua Tembus, Gua Akar)"]]},
                 {"at": "Umur", "end": "Dan", "y": 0.38, "rows": [["pill", "GUA GUNUNG PULAI"], ["big", "17,000"], ["text", "tahun: anggaran umur penempatan awal di sini"],
                                                                 ["src", "Sumber: Jabatan Warisan Negara (Jan 2020)"]]},
                 {"at": "Dan", "y": 0.38, "rows": [["pill", "LEGENDA"], ["title", "SANG KELEMBAI"],
                                                   ["text", "Cerita orang tempatan: tetamu kenduri yang bising disumpah jadi batu di Gua Kelambu"], ["src", "Sumber: Kosmo"]]}]),
    ]),
    ("outro", [
        V("Dua gunung, *settle*. Tapi cabaran sebenar belum habis. Jambatan untuk balik, dah tak ada. Tengok *Part 5* lepas ni.",
          [["4878", 3.0, None], ["5194", 0, None]], pad=2.6, cards=[cont(5, ["Tengok", "Jambatan dah roboh"])]),
    ]),
])

# ---------------- PART 5: Jambatan Dah Roboh ----------------
part(5, "Part 5: Jambatan roboh, redah air, terjatuh, carbo loading #5, driver siapa + jambatan dihanyut & ancaman kuari, pesan jaga gunung",
     ["JAMBATAN", "DAH", "ROBOH"], [
    ("tense", [
        V("Turun dari Gunung Pulai, diorang jumpa masalah besar. Jambatan nak balik... *dah hilang*.", [["4865", 9.0, None]]),
        N(["4883", 0, 14.0]),
    ]),
    ("climb", [
        V("Ni Part lima, part terakhir. Hujan lebat malam tadi buat sungai melimpah. Jalan asal, tenggelam.", [["4860", 0, None], ["4880", 0, None]]),
        N(["4864", 1.1, 7.6, {"sfx": [[7.0, "boing"]]}], ["4864", 19.4, 23.0]),
        N(["5175", 2.0, 7.2]),
        # momen terjatuh versi meme (22 Dis): freeze + vine boom + sticker 'INTELLIGENT PEOPLE' (callback ayat dia),
        # jatuh + splash, REWIND, REPLAY slow-mo + trombone 'wah wah', 💀, 'selamat datang ke swimming pool' (callback)
        N(["4882", 0, 15.55, {"punch": [7.2], "sfx": [[10.4, "ding"]]}],
          ["4882", 15.55, "freeze", {"dur": 1.4, "no_shutter": True, "rel": True, "zoom": 1.12, "shake": [[0.0, 0.45]],
                                      "sfx": [[0.0, "vine_boom"], [0.02, "scratch"]], "music_cut": True}],
          ["4882", 15.55, 16.45, {"rel": True, "shake": [[0.1, 0.7]], "kw": [[0.15, "TERJATUH!"]], "sfx": [[0.15, "splash"], [0.3, "boing"]]}],
          ["4882", 15.1, 16.45, {"rel": True, "reverse": True, "speed": 2.2, "mute": True, "sfx": [[0.0, "rewind"]], "music_cut": True}],
          ["4882", 15.1, 16.6, {"rel": True, "speed": 0.35, "mute": True, "zoom": 1.25, "sfx": [[0.3, "trombone"], [1.71, "splash"]]}],
          ["4882", 16.45, 18.6],
          cards=[{"style": "sticker", "emoji": "\U0001F913", "text": "INTELLIGENT\nPEOPLE", "color": "#f6d34a", "at": 15.6, "end": 16.95, "y": 0.30},
                 {"style": "sticker", "emoji": "\u23EA", "text": "REWIND", "size": 96, "emoji_size": 130, "rot": 0, "at": 17.85, "end": 18.46, "y": 0.17},
                 {"style": "sticker", "emoji": "\U0001F3AC", "text": "SLOW-MO REPLAY", "size": 86, "emoji_size": 120, "rot": -3, "at": 18.46, "end": 20.4, "y": 0.17},
                 {"style": "sticker", "emoji": "\U0001F480\U0001F480\U0001F480", "rot": 4, "at": 20.6, "end": 22.75, "y": 0.28},
                 {"style": "sticker", "emoji": "\U0001F602", "text": "SELAMAT DATANG KE\nSWIMMING POOL", "size": 96, "at": 22.8, "end": 24.8, "y": 0.27}]),
        N(["5176", 0, 6]),
    ]),
    ("story", [
        V("Rupanya, laluan ke kaki Gunung Pulai memang terdedah pada banjir. Laporan pendaki pun catat jambatan asal dah dihanyut arus. Pendaki sekarang guna laluan lain.",
          [["4865", 13.0, "freeze"]],
          cards=[{"at": "Laporan", "y": 0.38, "rows": [["pill", "LALUAN GUNUNG PULAI"], ["title", "JAMBATAN ASAL DIHANYUT ARUS"],
                                                      ["text", "Pendaki kini guna jalan kampung di sebelah utara"], ["src", SRC_GB]]}]),
        V("Tapi ancaman paling besar untuk gunung ni bukan banjir. Tapi *kuari*. Sejak 2018, penduduk Baling bantah projek kuari dekat Gunung Pulai. Bagi diorang, gunung ni *nyawa* Baling. Guide, homestay, pelancongan, semua bergantung pada dia.",
          [["4878", 2.0, "freeze"]],
          cards=[{"at": "Sejak", "end": "Bagi", "y": 0.38, "rows": [["pill", "ANCAMAN KUARI"], ["big", "2018"],
                                                                    ["text", "Penduduk mula bantah projek kuari dekat Gunung Pulai; setakat 2024, 12 bantahan berjaya"]]},
                 {"at": "Bagi", "y": 0.38, "rows": [["pill", "ANCAMAN KUARI"], ["title", "\u201cGUNUNG BAGAI NYAWA ORANG BALING\u201d"],
                                                    ["src", "Sumber: Kosmo, 6 Mei 2024"]]}]),
    ]),
    ("fun", [
        N(["4794", 0, 7.7, {"kw": [[0.4, "CARBO LOADING #5"]], "sfx": [[0.5, "ding"]]}]),
    ]),
    ("finale", [
        V("Dua gunung. Dua hari. Satu jambatan hilang. Dan entah berapa kali carbo loading. Kalau korang naik gunung, bawa turun sampah sendiri, dan jaga gunung ni untuk *generasi* lepas. Jumpa di misi seterusnya.",
          [["5202", 0, None], ["5226", 2.0, None]],
          cards=[{"at": "Kalau", "y": 0.38, "rows": [["pill", "PESAN"], ["title", "JAGA GUNUNG"], ["text", "Bawa turun sampah sendiri · ikut guide & permit · jangan conteng batu"]]}]),
        N(["5227", 0, 5, {"kw": [[3.0, "JUMPA LAGI!"]], "sfx": [[3.0, "pop"]]}]),
    ]),
])
