"""Bina data/doc/part2..5.json + subs.json. Gaya = Part 1 v2 yang diluluskan (25 Dis). Fakta: SIRI_DOKU.md.
python scripts/build_parts.py <folder footage>   (footage diperlukan untuk kira "vol" dialog)"""
import json, os, subprocess, sys
import numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "doc")
FT = sys.argv[1]
P1 = json.load(open(os.path.join(D, "part1.json")))
CL = {c["id"]: c for c in json.load(open(os.path.join(D, "..", "clips.json")))}
SUB = json.load(open(os.path.join(D, "subs.json")))
N = "contrast=1.14:gamma=1.22:brightness=-0.02:saturation=1.1"
DARK = "contrast=1.15:gamma=1.4:brightness=-0.01:saturation=1.05"
NWS = "Sumber: National Weather Service (Amerika Syarikat)"


def V(vo, *clips, cards=None, **k):
    return {"vo": vo, "clips": [list(c) for c in clips], **({"cards": cards} if cards else {}), **k}


def T(*clips): return {"clips": [list(c) for c in clips]}
def C(at, *rows, y=0.38, **k): return {"at": at, "y": y, "rows": [list(r) for r in rows], **k}
def M(**k): return {"vol": 0.12, **k}  # klip tanpa dialog: bunyi asal perlahan


SUB.update({
 "P026": [[1.32, "TAK MASUK FRAME PUN", 3.5], [3.62, "MANA LAGU?", 5.18], [6.0, "KEJAP LAH", 8.6]],
 "P031": [[7.26, "SAMPAI *BERLUBANG*", 8.94], [10.96, "ADUH", 12.1], [13.28, "BUAT HAL LAH", 14.82]],
 "P032": [[0.0, "*CARBO LOADING* DULU GUYS", 2.62]],
 "P035": [[0.0, "WEII *DURIAN!* DURIAN! DURIAN!", 3.42]],
 "P036": [[5.8, "KAK, FRIES TU MASAK", 6.6], [6.62, "MASAK SEHINGGA\\N*KUNING-KUNINGAN*", 9.22], [9.32, "JANGAN LEMBIK-LEMBIK EH", 10.5],
          [11.46, "*GOLDEN BROWN*", 12.6], [15.66, "MINYAK TAMBAH AIR", 16.9], [17.12, "JADI *JUICY*", 18.0],
          [20.1, "KAK, YANG GIGIT\\NBUNYI *KERAK-KERAK*", 22.1], [22.16, "LETAK GARAM SIKIT", 23.2]],
 "P042": [[6.48, "UNTUK *GUNUNG BUBU*", 8.26], [11.64, "STARTING POINT 8 KILOMETER", 13.7], [13.72, "DARI STARTING POINT\\NSAMPAI KE PUNCAK", 16.6],
          [16.68, "*2.1 KILOMETER*", 17.95], [18.0, "*EASY CLIMBING*", 19.4]],
 "P045": [[0.0, "KITA DAH SAMPAI\\NKE STARTING POINT", 2.6], [2.64, "UNTUK GUNUNG BUBU", 3.44], [3.46, "SO KITA NAIK *4X4* TADI", 6.7],
          [6.78, "TAPI CUACA SEKARANG", 8.4], [8.4, "NAMPAK MACAM *NAK HUJAN*", 11.7], [11.8, "MACAM *DAH HUJAN* DAH PUN", 14.0], [14.06, "SO KITA TENGOK LAH", 15.7]],
 "P046": [[9.38, "HAI GUYS", 10.5], [10.56, "HARI NI KITA\\NKE *GUNUNG BUBU*", 12.3], [12.34, "GUNUNG YANG KEDUA", 15.2], [15.24, "PERJALANAN TAK SAMPAI 2 JAM", 18.8],
          [18.94, "SO HARI NI KITA *19 ORANG*", 21.3], [27.98, "SEORANG LAGI *TIDUR*", 29.6], [30.78, "TIDUR, ADUH", 33.1], [33.18, "DIA KATA *TIDUR LEBIH PENTING*", 35.5], [35.6, "TIDUR LEBIH PENTING\\NDARIPADA HIKING", 37.8]],
 "P048": [[0.0, "DIA *LARANG PIJAK*", 1.05], [1.05, "KALAU PIJAK,\\NAKU PIJAK KORANG", 2.6]],
 "P049": [[0.7, "4:50", 1.6], [1.66, "SAMPAI *PUNCAK*", 3.34]],
 "P051": [[1.4, "*CARBO LOADING* DULU GUYS", 3.2], [7.96, "TU LAH DIA PUNYA *AWAN KARPET*,\\NTU NAK DATANG", 10.3], [10.34, "TAPI *TAK SAMPAI LAGI*", 11.7], [12.92, "TAK APALAH", 14.1], [14.16, "LAYAN DULU", 15.5]],
 "P061": [[30.0, "TAK TAHU MASUK FRAME KE TAK", 31.6], [31.74, "MASUK, MASUK", 33.0], [33.42, "JANGAN JAUH SIKIT. MASUK!", 35.6]],
 "P086": [[3.98, "SLOW, SLOW, *SLOW*", 8.8], [15.3, "*MANTAP* TU", 16.7]],
 "P087": [[4.12, "KAU DONGAK SIKIT", 5.6], [9.4, "KAU BANGUN", 10.8]],
 "G013": [[3.1, "KE MANA KITA HARI NI?", 5.22], [7.88, "KITA KE MANA HARI NI?", 9.2], [9.6, "*GAP!*", 10.6]],
 "G051": [[2.6, "FIRST PEAK, *GUNUNG GAP*", 4.3], [5.3, "TERMANTAP KAWAN-KAWAN", 6.6], [6.78, "OKEY KE GUYS?", 7.9], [9.0, "KAU YANG TAK OKEY", 9.9], [10.06, "AKU YANG TAK OKEY", 11.4], [12.36, "*KREM* TU", 13.6]],
 "G052": [[7.68, "LEPAS NI KITA NAK PERGI MANA?", 9.4], [9.76, "GUNUNG *GUS* PULA", 11.5], [11.56, "LET'S GO!", 12.4]],
 "G061": [[0.0, "KAKINYA...", 1.2], [2.48, "SUDAH JADI WARNA\\N*COKLAT* KASUT", 4.8]],
 "G079": [[0.0, "SAMPAI GUNUNG\\n*ULU SEMANGKOK*".replace("\\n", "\\N"), 3.2], [3.3, "SECOND PEAK, MEMANG *TERBAIK*", 7.2]],
 "G101": [[17.76, "*45 MINIT*", 18.46], [18.48, "OH MY GOD", 20.4]],
 "G106": [[0.0, "*CARBO LOADING* DULU GUYS", 2.54]],
})
PARTS = {
2: ("Puncak ke meja makan", ["TURUN GUNUNG JE", "TERUS JADI", "MASTERCHEF"], [0, 3, 10], [
 V("Pagi, kitorang atas *awan*. Petang, dah jadi *chef*. Dan pekan ni pula, dapat nama dari bunyi... *tikus buluh*.", ["P022", 1.0, None], ["P038", 0.5, None], ["P029", 1.5, None]),
 V("Part *{2|two}*. Kitorang masih atas puncak Gunung *Pupuk*. Awan dah cantik, jadi geng ni buat, apa yang patut.", ["P020", 5.0, None], ["P023", 0.5, None]),
 T(["P026", 1.2, 8.8, {"sfx": [[3.7, "boing"]]}]),
 T(["P025", 3.0, 11.5, M(kw=[[3.2, "TIKTOK ATAS AWAN"]])]),
 V("Dah puas, baru *turun*. Ikut hutan, balik ke tepi air, dan naik *bot* semula.", ["P027", 1.0, None], ["P028", 0, None], ["P029", 0.5, None]),
 T(["P030", 0.0, 4.2, M()]),
 V("Dekat kawasan ni, ada satu cerita lama. Dulu, *Raja Reman* datang memburu gajah. Baginda dengar bunyi pelik, dari perdu *buluh*. Bila digali, rupanya berpuluh ekor *dekan*, sejenis tikus buluh, tengah gigit akar. Bunyi dia... gerit, gerit, gerit. Jadi tempat ni dipanggil, *Kampung Gerit*. Lama-lama, jadi Grik. Dan sekarang... *Gerik*.",
   ["P030", 10.0, None], ["P027", 5.0, None], ["P028", 0, None], ["P029", 4.0, "freeze"],
   cards=[C("Dulu", ["pill", "ASAL NAMA GERIK"], ["title", "BUNYI PELIK DARI PERDU BULUH"], ["text", "Raja Reman datang memburu gajah dekat Kuala Kenderong."], ["src", "Sumber: Pejabat Daerah dan Tanah Hulu Perak"], end="Bunyi"),
          C("Bunyi", ["pill", "ASAL NAMA GERIK"], ["title", "GERIT → GRIK → GERIK"], ["text", "Dekan (tikus buluh) gigit akar buluh, bunyi dia: gerit, gerit."], ["src", "Sumber: Pejabat Daerah dan Tanah Hulu Perak · Wikipedia Bahasa Melayu"])], pad=1.0),
 T(["P031", 6.6, 15.2, {"sfx": [[8.9, "boing"]]}]),
 V("Kaki dah settle. Sekarang, urusan *perut*.", ["P031", 0.5, None]),
 T(["P032", 0, 2.8]),
 V("Mula-mula nasi. Lepas tu aiskrim. Lepas tu mi. Dan lepas tu...", ["P032", 8.4, None], ["P033", 0.2, None], ["P034", 0, None], pad=0.2),
 T(["P035", 0, 3.8, {"sfx": [[0.1, "ding"]]}]),
 V("Petang, sesi *BBQ*. Dan masa ni, muncul seorang cikgu masakan yang sangat *tegas*.", ["P037", 0, None], ["P039", 1.0, None]),
 T(["P036", 5.7, 12.8, {"punch": [11.5]}], ["P036", 15.5, 18.05], ["P036", 20.0, 23.3, {"sfx": [[22.2, "ding"]]}]),
 V("Lawak ke tak, ada *ilmu* dia. Masa mendaki, otot bakar simpanan tenaga, nama dia *glikogen*. Nasi, mi, kentang, semua tu karbohidrat, dan dia isi balik simpanan tu. *Protein* macam ayam, tolong baiki otot. Dan jangan lupa... *air*.",
   ["P038", 1.0, None], ["P032", 9.0, None], ["P034", 0, None], ["P040", 0.5, "freeze"],
   cards=[C("Masa", ["pill", "SIMPAN VIDEO NI"], ["title", "LEPAS HIKING, MAKAN APA?"], ["check", ["Karbohidrat: isi balik tenaga", "Protein: baiki otot", "Air: ganti peluh"]], ["src", "Rujukan: International Society of Sports Nutrition (2017)"])], pad=0.8),
 V("Kenyang. Tapi jangan tidur lama sangat. Pukul *dua pagi* nanti, gunung kedua dah tunggu. Tengok *{Part 3|part three}*.", ["P039", 6.0, None], ["P049", 5.0, None, {"eq": N}],
   cards=[C("Tengok", ["pill", "BERSAMBUNG"], ["title", "TENGOK PART 3 LEPAS NI →"])], pad=1.8)]),
3: ("Gunung kedua, pukul 2 pagi", ["GUNUNG KEDUA", "PUKUL 2 PAGI", "HUJAN PULA"], [0, 5, 9], [
 V("Semalam, dapat lautan awan. Hari ni, pukul *dua pagi*, kitorang cuba lagi. Gunung lain. Dan... *hujan*.", ["P054", 6.0, None], ["P051", 5.0, None], ["P045", 9.0, None, {"eq": N}]),
 T(["P042", 6.4, 8.3, {"kw": [[6.5, "2:22 PAGI"]]}], ["P042", 11.6, 19.5, {"punch": [18.0]}]),
 V("*Easy climbing*, dia kata. Tapi nak sampai kaki gunung pun, kena naik *{4x4|pacuan empat roda}* dulu.", ["P044", 0, None, {"eq": N}], ["P043", 0, None, {"eq": N}]),
 T(["P045", 0, 15.8, {"eq": N, "sfx": [[11.9, "boing"]]}]),
 T(["P046", 18.9, 21.4, {"eq": DARK}], ["P046", 27.95, 38.0, {"eq": DARK, "sfx": [[33.2, "boing"]]}]),
 T(["P049", 0.5, 3.6, {"eq": DARK, "kw": [[0.6, "PUNCAK 4:50 PAGI"]]}]),
 V("Sampai awal sangat. Gelap lagi. Jadi tunggu, macam semalam. Bezanya, kali ni ada *maggi*.", ["P049", 5.0, None, {"eq": DARK}], ["P050", 8.0, None]),
 T(["P051", 1.2, 3.4], ["P051", 7.8, 15.6]),
 V("Semalam penuh. Hari ni, *separuh* je. Kenapa? Lautan awan perlukan langit malam yang *cerah*, supaya tanah boleh lepaskan haba. Bila mendung, awan kat atas tu jadi macam *selimut*. Haba terperangkap, lembah tak cukup sejuk, kabus pun kurang. Kalau berangin pula, kabus tu *pecah*.",
   ["P052", 1.0, None], ["P054", 8.0, None], ["P052", 8.0, None], ["P054", 20.0, "freeze"],
   cards=[C("Lautan", ["pill", "KENAPA AWAN TAK JADI?"], ["vs", ["MENDUNG / BERANGIN", "Kabus kurang", "awan jadi selimut, angin pecahkan kabus"], ["CERAH + TENANG", "Kabus tebal", "haba lepas, udara sejuk turun ke lembah"]], ["src", NWS])], pad=0.9),
 T(["P054", 0.5, 5.5, M(kw=[[0.7, "TAPI TETAP CANTIK"]])], ["P059", 8.0, 14.0, M()]),
 V("Gunung *Bubu*. *{619 meter|Enam ratus sembilan belas meter}*. Awan tak penuh pun, pagi tu tetap *berbaloi*.", ["P055", 3.9, 5.78], ["P057", 8.0, None]),
 V("Jadi sebelum naik gunung, buat *tiga* benda ni. Semak ramalan hujan. Semak angin. Dan bawa baju hujan dengan lampu kepala. Kalau awan tak jadi, tak apa. Gunung tu, tak lari ke mana.", ["P053", 1.0, None], ["P045", 9.0, None, {"eq": N}], ["P052", 14.0, "freeze"],
   cards=[C("buat", ["pill", "SIMPAN VIDEO NI"], ["title", "SEBELUM NAIK, BUAT 3 BENDA"], ["check", ["Semak ramalan hujan", "Semak angin", "Baju hujan + lampu kepala"]])], pad=0.8),
 V("Masa turun, baru kitorang nampak, apa yang kitorang lalu dalam gelap tadi. Satu hutan... penuh *lumut*. Tengok *{Part 4|part four}*.", ["P060", 0, None], ["P070", 5.0, None],
   cards=[C("Tengok", ["pill", "BERSAMBUNG"], ["title", "TENGOK PART 4 LEPAS NI →"])], pad=1.8)]),
4: ("Hutan yang tak boleh dipijak", ["JANGAN PIJAK", "BENDA HIJAU", "NI!"], [0, 5, 8], [
 V("Dalam hutan ni, ada satu benda yang korang *tak boleh pijak*. Nampak macam karpet. Tapi sebenarnya... dia *hidup*.", ["P070", 10.3, None], ["P065", 0, None, {"tr": ["hblur", 0.3]}], ["P086", 0, None, {"tr": ["zoomin", 0.35]}]),
 V("Ni Gunung *Bubu*, di Gerik. Pukul lapan setengah pagi, kitorang mula turun. Tapi biasalah, nak masuk *frame* dulu.", ["P060", 1.0, None, {"tr": ["fade", 0.4]}], ["P062", 0.6, None, {"tr": ["hblur", 0.3]}]),
 T(["P061", 29.8, 35.8, {"tr": ["hblur", 0.3], "sfx": [[33.4, "boing"]]}]),
 V("Malam tadi, kitorang dah lalu sini. Masa tu *gelap*, dan papan tanda dia, dah bagi *amaran*.", ["P047", 2.5, None, {"eq": "contrast=1.08:gamma=1.75:brightness=0.0:saturation=1.05", "tr": ["fadeblack", 0.7]}], ["P048", 3.2, None, {"eq": N, "tr": ["fade", 0.5]}]),
 T(["P048", 0, 2.8, {"eq": N, "punch": [1.1]}]),
 T(["P070", 0.3, 8.2, M(kw=[[1.1, "HUTAN LUMUT"]], tr=["fade", 0.9])]),
 V("Lumut ni, tumbuhan yang cukup *ringkas*. Dia tak ada akar macam pokok. Jadi dia serap air, terus melalui *daun*. Kajian jumpa, sesetengah lumut boleh pegang air, *tiga sampai tujuh* kali ganda berat kering dia. Bila hujan, dia simpan. Bila kering, dia lepaskan balik, perlahan-lahan. Macam *span*... untuk hutan.",
   ["P084", 3.4, None, {"tr": ["fade", 0.7]}], ["P083", 0, None, {"tr": ["fade", 0.6]}], ["P064", 10.8, None, {"tr": ["fade", 0.7]}], ["P064", 16.2, "freeze"],
   cards=[C("Dia", ["pill", "TAHU TAK?"], ["title", "LUMUT TAK ADA AKAR SEBENAR"], ["text", "Dia serap air terus melalui daun."], end="Kajian"),
          C("Kajian", ["pill", "SPAN HUTAN"], ["big", "3-7X", "#f6d34a"], ["text", "berat air yang sesetengah lumut boleh pegang, banding berat kering dia"], ["src", "Sumber: Water-Holding Capacity, Ion Release, and Saturation Dynamics of Mosses (2025), PMC12430300"])], pad=0.8),
 V("Sebab tu, kawasan ni *dijaga*. Dan sebab tu juga... sesi bergambar pun, kena ada disiplin.", ["P064", 0.5, None, {"tr": ["smoothleft", 0.5]}], ["P067", 0, None, {"tr": ["hblur", 0.3]}]),
 T(["P086", 3.7, 9.2, {"tr": ["smoothup", 0.6]}]),
 V("Kalau korang datang, ingat *tiga* benda. Kekal atas denai. Jangan pijak, jangan cabut. Dan ambil gambar, dari *tepi* je. Sebab lumut yang rosak, bukan sehari dua nak tumbuh balik.", ["P064", 20.2, None, {"tr": ["smoothleft", 0.5]}], ["P088", 0, None, {"tr": ["hblur", 0.3]}], ["P082", 1.9, None, {"tr": ["fade", 0.7]}],
   cards=[C("ingat", ["pill", "SIMPAN VIDEO NI"], ["title", "MASUK HUTAN LUMUT?"], ["check", ["Kekal atas denai", "Jangan pijak, jangan cabut", "Bergambar dari tepi"]])], pad=0.9),
 V("Sampai bawah. Dua hari, dua gunung... *selesai*.", ["P089", 9.0, None, {"tr": ["fadewhite", 0.5]}], ["P094", 0, None, {"tr": ["hblur", 0.3]}]),
 V("Tapi geng ni, bukan baru semalam mendaki. Dua tahun *sebelum* ni, ada satu trip, yang buat semua kasut tukar *warna*. Tengok *{Part 5|part five}*.", ["G105", 0, None, {"tr": ["fadeblack", 0.7]}], ["G102", 0.5, None, {"tr": ["zoomin", 0.4]}],
   cards=[C("Tengok", ["pill", "PART AKHIR"], ["title", "TENGOK PART 5 LEPAS NI →"])], pad=1.8)]),
5: ("Dua puncak, satu hari", ["2 PUNCAK", "1 HARI", "KASUT LUMPUR"], [0, 8, 12], [
 V("Dua puncak. Satu hari. Dan kasut yang... dah tak ingat, warna *asal* dia.", ["G063", 5.5, None], ["G079", 5.0, None], ["G102", 0.5, None]),
 V("Part akhir ni, kita undur ke tahun *{2022|dua ribu dua puluh dua}*. Pagi-pagi, lalu tepi tasik, terus ke The *Gap*, kaki Bukit Fraser.", ["G001", 1.0, None], ["G006", 3.0, None], ["G007", 1.0, None]),
 T(["G013", 3.0, 5.4], ["G013", 7.7, 10.7, {"punch": [9.6]}]),
 V("Trek dia, *akar*. Lepas tu, tanah. Lepas tu... *akar* lagi.", ["G030", 5.0, None], ["G031", 1.0, None], ["G032", 5.0, None]),
 T(["G051", 2.5, 13.9, {"sfx": [[10.1, "boing"]]}]),
 T(["G052", 7.6, 12.5]),
 V("*GUS* tu nama pendek dia je. Nama penuh, Gunung *Ulu Semangkok*. Dan nak sampai sana... *lumpur* dulu.", ["G053", 1.0, None], ["G056", 0.5, None], ["G057", 14.0, None]),
 T(["G061", 0, 5.0, {"sfx": [[4.0, "boing"]]}]),
 T(["G079", 0, 7.3, {"kw": [[0.2, "1,394 METER"]]}], ["G094", 1.0, 5.5, M()]),
 V("Korang perasan tak, makin tinggi kita naik, hutan dia *berubah*? Di Semenanjung, bawah *{300 meter|tiga ratus meter}*, ni hutan *pamah*. Naik lagi, sampai *{750|tujuh ratus lima puluh}*, dah jadi hutan *bukit*. Pupuk dan Bubu, duduk kat sini. Lepas *{1,200 meter|seribu dua ratus meter}*, masuk hutan *gunung*. Udara lebih sejuk, pokok lebih rendah, lumut makin banyak. Ulu Semangkok? Dah masuk *zon* tu.",
   ["G030", 0, None], ["G034", 0.5, None], ["G090", 2.0, None], ["G094", 3.0, "freeze"],
   cards=[C("Di", ["pill", "HUTAN IKUT KETINGGIAN"], ["zones", 0], ["src", "Sumber: FAO (sempadan zon anggaran, berbeza ikut banjaran)"], end="Naik"),
          C("Naik", ["pill", "HUTAN IKUT KETINGGIAN"], ["zones", 1], ["src", "Sumber: FAO (sempadan zon anggaran, berbeza ikut banjaran)"], end="Lepas"),
          C("Lepas", ["pill", "HUTAN IKUT KETINGGIAN"], ["zones", 2], ["src", "Sumber: FAO (sempadan zon anggaran, berbeza ikut banjaran)"])], pad=1.0),
 V("Naik dah settle. Sekarang, *turun*. Dan soalan paling bahaya dalam dunia hiking... lama *lagi* ke?", ["G100", 0.5, None], ["G101", 11.0, None]),
 T(["G101", 17.6, 20.6, {"punch": [18.5], "sfx": [[18.5, "boing"]]}]),
 T(["G102", 0, 3.5, M(kw=[[0.2, "WARNA ASAL: ???"]])], ["G105", 0.5, 4.0, M()]),
 V("Jadi, itulah siri ni. *Empat* gunung. Tak ada satu pun, yang paling tinggi di Malaysia. Tapi setiap satu, ajar benda lain. Pupuk ajar *sabar*. Bubu ajar, alam tak ikut jadual kita. Dan Semangkok ajar... bawa kasut *spare*.", ["P017", 9.0, None], ["P084", 3.0, None], ["G091", 2.0, "freeze"],
   cards=[C("Empat", ["pill", "4 GUNUNG DALAM SIRI NI"], ["bars", [["Pupuk", 400], ["Bubu", 619], ["Gap", 1183], ["Ulu Semangkok", 1394]], "m"], ["src", "Papan tanda puncak dalam video; Gap ikut Gunung Bagging"], y=0.36)], pad=0.8),
 V("Satu je pesanan. Apa yang kita bawa naik... bawa *turun* balik. Biar orang lepas ni, dapat tengok benda yang sama.", ["P019", 0, None], ["P021", 6.0, None]),
 T(["G106", 0, 2.8]),
 V("Gunung mana lepas ni? *Komen* kat bawah.", ["G106", 7.0, None],
   cards=[C("Komen", ["pill", "SIRI TAMAT"], ["title", "GUNUNG MANA LEPAS NI?"], ["text", "Komen kat bawah"])], pad=2.2)]),
}


# ---------- potongan v3 (26 Dis): setiap shot sekali sahaja + transition ----------
TRS = {"f": ["fade", 0.7], "h": ["hblur", 0.3], "s": ["smoothleft", 0.5], "u": ["smoothup", 0.5], "b": ["fadeblack", 0.7], "z": ["zoomin", 0.35]}
DIM = "contrast=1.08:gamma=1.75:brightness=0.0:saturation=1.05"


def K(txt):
    """"P022@8 f | P036@1 h | P029@4! f" -> klip. ! = freeze, @a-b = keluar tetap, huruf = transition masuk, N / D = cerah malam."""
    out = []
    for t in txt.split("|"):
        w = t.split(); cid, a = w[0].split("@"); ex = {}
        o = "freeze" if a.endswith("!") else None; a = a.rstrip("!")
        if "-" in a: a, o = a.split("-"); o = float(o)
        for m in w[1:]:
            if m in TRS: ex["tr"] = TRS[m]
            elif m == "N": ex["eq"] = N
            elif m == "D": ex["eq"] = DIM
            elif m == "penuh": ex["fit"] = False
        out.append([cid, float(a), o] + ([ex] if ex else []))
    return out


VO_CLIPS = {
 1: {0: "P017@19.5 | P011@0.3 h | P022@3 z", 1: "P001@2.6 N b | P003@3 h", 3: "P004@12.4-15 N h | P005@8.5 N f", 5: "P002@0 N f | P008@1 f", 7: "P006@21 D f | P009@3 f penuh",
     9: "P018@2 f penuh | P021@3 f | P021@15!", 10: "P015@0 f | P009@27 f penuh", 12: "P020@0 s | P010@9!", 13: "P017@1 f | P025@3 h"},
 2: {0: "P022@8 | P036@1 h | P030@6 h", 1: "P020@5 f | P016@0.2 f", 4: "P028@0 s | P029@0.5 f", 6: "P030@10 f | P027@1-12 f | P029@4!",
     8: "P031@0.5 f", 10: "P032@8.4 h | P033@0.2 h | P034@0 h", 12: "P037@0 s | P039@10.2 h", 14: "P038@1 f | P037@10 f | P040@0.5!", 15: "P039@6 f | P043@0 N b"},
 3: {0: "P054@6 | P047@4 D b | P044@7.5 N h", 2: "P044@0 N h | P043@0 N h", 6: "P049@5 DK f | P050@8 f", 8: "P052@1 f | P053@1 f | P050@17!",
     10: "P055@3.9-5.78 h | P051@17.3 f", 11: "P050@0 f | P054@19 f | P042@0 f", 12: "P060@0 f | P070@5 f"},
 5: {0: "G063@5.5 | G080@0 h | G054@0 z", 1: "G001@1 b | G002@3.5 f | G010@0 h penuh", 3: "G031@1 s | G033@5 h | G056@0 h", 6: "G053@1 s | G056@3 h | G057@17 f",
     9: "G032@4 f | G061@8.2 f | G035@2 f | G090@1.5 f | G091@5!", 10: "G100@0.5 s | G101@11 f", 13: "P017@9 b | P052@3 f | G092@0.5!", 14: "P021@6 f | G063@10.5 f", 16: "G106@7 h"},
}
NAT_TR = {1: {(2, 0): "h", (2, 1): "h", (4, 0): "f", (6, 0): "b", (8, 0): "f", (8, 1): "f", (8, 2): "f", (11, 0): "f"},
          2: {(2, 0): "h", (3, 0): "h", (5, 0): "h", (7, 0): "s", (9, 0): "h", (11, 0): "z", (13, 0): "h", (13, 1): "h", (13, 2): "h"},
          3: {(1, 0): "b", (1, 1): "h", (3, 0): "f", (4, 0): "b", (4, 1): "f", (5, 0): "z", (7, 0): "h", (7, 1): "f", (9, 0): "f", (9, 1): "h"},
          5: {(2, 0): "h", (2, 1): "h", (4, 0): "h", (5, 0): "h", (7, 0): "h", (8, 0): "z", (8, 1): "f", (11, 0): "h", (12, 0): "u", (12, 1): "h", (15, 0): "h"}}


def recut(n, beats):
    for i, t in VO_CLIPS.get(n, {}).items():
        assert beats[i].get("vo"), (n, i)
        beats[i]["clips"] = K(t)
        if "DK" in t: beats[i]["clips"][0][3]["eq"] = DARK
    for (i, j), t in NAT_TR.get(n, {}).items():
        c = beats[i]["clips"][j]
        if len(c) < 4: c.append({})
        c[3]["tr"] = TRS[t]


b8 = P1["beats"][8]["clips"]; b8[2] = ["P016", 0.2, 3.7, {"vol": 0.12}]
for b in P1["beats"]:
    for c in b["clips"]:
        if len(c) > 3 and c[3].get("eq"): c[3]["eq"] = N
recut(1, P1["beats"]); P1["grade"] = 1.0
json.dump(P1, open(os.path.join(D, "part1.json"), "w"), ensure_ascii=False, indent=1)
b = PARTS[2][3][3]["clips"][0]; b[2] = 9.5  # tarian puncak dipendekkan, sebab klip sebelum pun atas puncak yang sama
PARTS[3][3][9]["clips"][0][1:3] = [10.0, 15.0]; PARTS[3][3][9]["clips"][0][3]["kw"] = [[10.2, "TAPI TETAP CANTIK"]]
for n in (2, 3, 5): recut(n, PARTS[n][3])
# lumut teduh dipadankan dengan lumut kena matahari (grade_lut.lumut); kekuatan ikut klip, klip ada orang rendah (~.25)
LUMUT = {("P070", 10.3): .85, ("P070", 0.3): .2, "P065": .9, "P086": .2, "P084": .4, "P083": .5, "P064": .25, "P067": .25, "P082": .5, "P070": .5}
for n in (3, 4):
    for b in PARTS[n][3]:
        for c in b["clips"]:
            k = LUMUT.get((c[0], c[1]), LUMUT.get(c[0]))
            if k and (c[0], c[1]) != ("P086", 0):  # P086@0 = papan tanda, warna asal
                if len(c) < 4: c.append({})
                c[3]["lumut"] = k


def loud(cid, segs):
    a = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", os.path.join(FT, CL[cid]["path"]), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    return 20 * np.log10(np.sqrt(np.mean(np.concatenate([a[int(s * 16000):int(e * 16000)] for s, e in segs]) ** 2)) + 1e-9)


for n, (title, hook, drops, beats) in PARTS.items():
    for bi, b in enumerate(beats):
        for c in b["clips"]:
            d = CL[c[0]]
            assert c[1] < d["dur"], (n, bi, c)
            if isinstance(c[2], (int, float)): assert c[2] <= d["dur"] + 0.01, (n, bi, c, d["dur"])
            if d["w"] > d["h"]: print("landskap", n, bi, c[0])
            if b.get("vo") or (len(c) > 3 and "vol" in c[3]): continue
            q = [(s[0], s[2]) for s in SUB.get(c[0], []) if c[1] - .05 <= s[0] < c[2] - .3]
            assert q, (n, bi, c)
            if len(c) < 4: c.append({})
            c[3]["vol"] = round(float(10 ** (np.clip(-21 - loud(c[0], q), -8, 11) / 20)), 2)
    S = {k: P1[k] for k in ("of", "series", "voice", "model", "voice_settings")}
    S.update(part=n, title=f"Part {n}: {title}", hook=hook, hook_end=4.4 if n == 4 else 5.5, grade=1.0,
             music={"gain": 0.22, "vo_duck": 0.18, "speech_duck": 0.14, "file": "$PUPUK_MUSIC", "cues": "auto", "drop_at": 61.78, "drops": drops, **({"full": 12.0} if n == 3 else {})}, beats=beats)
    json.dump(S, open(os.path.join(D, f"part{n}.json"), "w"), ensure_ascii=False, indent=1)
    print(n, "aksara VO", sum(len(b.get("vo", "")) for b in beats))
json.dump(SUB, open(os.path.join(D, "subs.json"), "w"), ensure_ascii=False, indent=1)
