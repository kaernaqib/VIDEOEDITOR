# Berekeh x Lata Penyel: siri dokumentari 5 part (v3)

Brief pengguna (24 Dis 2026): banyak sangat video, padatkan kepada 5 part bersiri (Part 1-5). Suara AI premium
ElevenLabs bercerita macam dokumentari tapi gaya TikTok. Hook padat dan sedap. Bagi sedikit ilmu tentang
Bukit Berekeh, Lata Penyel, hutan, alam. Outro setiap part mesti ada ilmu untuk penonton. Infografik dan
freeze frame dibenarkan (freeze frame, kemudian narator terangkan).

Ganti set v2 (4 reel) dan set lama (10 reel). Guna footage yang sama: 46 klip OK (10.5 min) + 74 Live Photo
(3.4 min), senarai klip disahkan dalam `D:/CLAUDE/kerja/berekeh/v2_klip.json`. Exclude #80 #46 #48 #84 #85 #126.

## Peraturan siri

- 5 part, setiap satu 70-95 s. Tajuk atas skrin: `PART 1/5` dan seterusnya, tag kecil kekal.
- Satu klip satu part, tiada shot berulang antara part (kecuali 1 s sekilas "next part" di hujung).
- Struktur: HOOK (0-3 s, teks besar + suara) → cerita → FREEZE FRAME ILMU (1 kali di tengah, 6-10 s) →
  klimaks → OUTRO ILMU (8-12 s) → "Part seterusnya: ..." (2 s).
- Suara: ElevenLabs `eleven_multilingual_v2` (BM), satu suara lelaki dokumentari yang sama untuk 5 part,
  stability ~0.45, style rendah. Baca BM santai, bukan bahasa berita. Pengguna pilih suara dulu dari 3 sampel.
- Bunyi asal kekal rendah (-20 dB) bawah suara, naik penuh pada saat seronok (sorakan, air terjun).
- Muzik NCS ikut panduan beat-montage, -24 LUFS bawah suara, voice mastered -14 LUFS.
- Subtitle ikut suara, bawah tengah (~76% tinggi), 1-3 perkataan, gaya CLAUDE.md.
- Freeze frame: frame beku, desaturate sikit + zoom perlahan 3%, kad infografik masuk dari bawah.
- Infografik: kad bulat gelap separa lut sinar, ikon ringkas, nombor besar kuning, teks putih. Satu idea satu kad.

## Fakta (sumber: Utusan Malaysia, 10 Okt 2020)

- Bukit Berekeh, Sungai Siput, Perak. Orang tempatan panggil "Bukit Botak".
- Dua titik mula: tepi ladang sawit, atau masjid Kampung Bawong. Purata pendaki amatur ~1 jam 20 minit ke puncak.
- Trail tak susah macam gunung, tapi curam; batu dan pasir, licin kering atau basah. Orang mula ~4 pagi dengan headlamp.
- Terkenal dengan sunrise dan kadang-kadang "awan karpet".
- Lata Penyel: kawasan Pos Yum (perkampungan Orang Asli), tanah tinggi Banjaran Titiwangsa, ~60 km dari pekan Sungai Siput.
- JANGAN sebut ketinggian bukit (sumber bercanggah: 454 m vs 373 m) kecuali disahkan.

Ilmu umum (bukan dari sumber khusus, fakta asas sains/keselamatan):
- Lautan awan = inversi suhu: malam, udara sejuk turun dan berkumpul di lembah, wap air memeluwap jadi kabus;
  udara di atasnya lebih panas, jadi kabus terperangkap di bawah. Pagi tenang, langit cerah malam sebelumnya, lembah lembap = peluang tinggi. Matahari panaskan, kabus naik dan pecah.
- Turun bukit beri beban lebih kepada lutut berbanding naik; langkah pendek, lutut bengkok sikit.
- Kepala air: air tiba-tiba keruh, paras naik, bunyi gemuruh dari hulu, ranting/daun hanyut = naik ke tebing segera. Hujan di hulu boleh sampai walaupun tempat kita cerah.
- Leave No Trace: bawa balik sampah sendiri, jangan ambil apa-apa dari hutan, jangan ukir batu/pokok.

## Part 1/5: "Jam 2 pagi, kitorang dah atas jalan"

Klip: drive malam, parking, briefing, mula mendaki dalam gelap dengan headlamp (#2-#14 ikut v2_klip.json, tolak yang masuk Part 2).

Hook (teks): **JAM 2 PAGI.** / kecil: orang tidur, kitorang drive ke Sungai Siput
Hook (suara): "Jam dua pagi. Orang lain tengah lena... kitorang dah atas jalan, kejar satu benda je."

Suara:
1. "Destinasi kitorang, Bukit Berekeh. Orang Sungai Siput panggil dia... Bukit Botak."
2. "Kenapa kena gerak awal sangat? Sebab kat puncak tu, ada satu pemandangan yang cuma muncul beberapa minit setiap pagi. Itu pun kalau nasib baik."
3. "Pukul empat, headlamp on. Hutan gelap gelita. Yang kedengaran cuma tapak kaki... dan nafas sendiri."
FREEZE FRAME (shot headlamp barisan pendaki) + kad: **2 LALUAN** · tepi ladang sawit / masjid Kg. Bawong · **~1 JAM 20 MIN** ke puncak
   Suara: "Ada dua jalan nak naik: tepi ladang sawit, atau dari masjid Kampung Bawong. Orang biasa ambil lebih kurang sejam dua puluh minit."
4. "Dan lima belas minit pertama... dah mula rasa. Tapi ini baru permulaan."
OUTRO ILMU (kad: **KENAPA MULA SUBUH?**): "Tip kalau korang nak cuba: mula awal bukan sebab nak kejar sunrise je. Udara masih sejuk, badan kurang hilang air, dan korang turun sebelum panas terik. Headlamp, satu liter air, kasut bergrip. Itu wajib."
Next: "Part 2: trail yang buat lutut menggigil."

## Part 2/5: "Bukit Botak tak sebotak nama dia"

Klip: pendakian curam, batu dan pasir, rehat, nafas bersepah, langit mula biru (blue hour).

Hook (teks): **NAMA JE "BOTAK".** / kecil: trail dia lain cerita
Hook (suara): "Nama je Bukit Botak. Tapi trail dia... tak main-main."

Suara:
1. "Tak sepanjang gunung, tapi curam. Tanah berpasir, batu longgar. Kering pun licin, basah lagi la."
2. "Kat sini semua orang ada momen sama: berhenti, tangan kat lutut, tanya diri sendiri... kenapa aku buat benda ni?"
FREEZE FRAME (shot orang rehat bongkok) + kad: **REST STEP** · langkah pendek · nafas ikut langkah · rehat sekejap tapi kerap
   Suara: "Pendaki lama guna satu teknik: langkah pendek, nafas ikut rentak kaki, dan rehat sekejap tapi kerap. Rehat lama sangat, badan sejuk, lagi susah nak sambung."
3. "Langit dah mula biru. Maknanya satu je... masa makin suntuk."
4. "Lagi sikit. Lagi sikit..."
OUTRO ILMU (kad: **BLUE HOUR**): "Warna biru sebelum matahari terbit tu ada nama: blue hour. Matahari masih bawah garisan ufuk, cahaya dia berselerak kat atmosfera, jadi langit nampak biru dalam. Jurugambar paling suka masa ni."
Next: "Part 3: apa yang tunggu kat puncak."

## Part 3/5: "Kabus tutup semua. Kitorang tunggu."

Klip: sampai puncak, sejuk, kopi, kabus tebal, tunggu, kabus buka jadi lautan awan (shot terbaik #79 #81 #83 dll).

Hook (teks): **SAMPAI PUNCAK... TAPI.** / kecil: kosong. putih semua.
Hook (suara): "Sampai puncak, penat bersepah... dan depan mata, putih. Kosong. Kabus tutup semua."

Suara:
1. "Ada yang dah mula fikir nak turun. Kitorang pilih... tunggu. Buka kopi, duduk, sabar."
2. "Dan lepas tu... perlahan-lahan..."
   [MUZIK MASUK, 3-4 s tanpa suara, lautan awan penuh skrin]
3. "Inilah dia. Awan karpet Berekeh."
FREEZE FRAME (shot lautan awan paling luas) + kad infografik diagram 2 lapisan: **UDARA PANAS** (atas) / **UDARA SEJUK + KABUS** (lembah)
   Suara: "Macam mana benda ni jadi? Malam, udara sejuk turun dan berkumpul kat lembah. Wap air jadi kabus. Udara atas dia pulak lebih panas, jadi kabus tu terperangkap kat bawah macam lautan. Orang panggil inversi suhu."
4. "Bila matahari naik, kabus panas, naik, dan pecah. Sebab tu dia cuma ada untuk beberapa ketika."
OUTRO ILMU (kad: **NAK TENGOK AWAN KARPET?** · malam sebelum cerah · pagi tak berangin · lepas hujan petang semalam): "Nak peluang tengok awan karpet? Cari malam yang cerah dan tak berangin, lagi bagus kalau semalam hujan. Lembah lembap, udara sejuk, itulah resepi dia. Tapi alam tak pernah janji. Sebab tu yang sabar, selalunya dapat."
Next: "Part 4: turun lagi susah dari naik?"

## Part 4/5: "Puncak tu bonus. Geng tu sebab."

Klip: group photo take banyak kali (bunyi asal naik), pose, turun ikut rabung, lutut bergegar.

Hook (teks): **TAKE 1... TAKE 7.** / kecil: group photo paling susah dalam hidup
Hook (suara): "Take satu. Take dua. Take tujuh... Group photo ni lagi susah dari naik bukit."
   [bunyi asal sorakan naik penuh]

Suara:
1. "Tapi jujur, bahagian paling best hiking bukan puncak. Orang yang naik dengan kita."
2. "Yang tunggu kita masa kita slow. Yang hulur air. Yang gelak masa kita hampir tergelincir."
3. "Okay, sekarang... turun. Dan ramai tak tahu, turun lagi mencabar dari naik."
FREEZE FRAME (shot turun curam, kaki) + kad: **TURUN = BEBAN LUTUT** · langkah pendek · lutut bengkok sikit · guna tongkat kalau ada
   Suara: "Masa turun, lutut yang tahan berat badan setiap langkah. Langkah pendek, lutut bengkok sikit, jangan berlari. Kalau ada tongkat, guna."
4. "Rabung demi rabung... sampai bawah, kaki macam jeli."
OUTRO ILMU (kad: **LEAVE NO TRACE** · bawa balik sampah · jangan ambil apa-apa · jangan ukir batu atau pokok): "Satu benda yang semua geng hiking patut amalkan: Leave No Trace. Apa kita bawa naik, kita bawa turun. Tinggalkan cuma tapak kaki. Supaya geng lepas kita pun dapat view yang sama."
Next: "Part 5: penat ni, ada ubatnya."

## Part 5/5: "1 hari, 2 tempat: Lata Penyel"

Klip: drive ke Lata Penyel, jalan hutan, air terjun, mandi, makan tepi sungai, gelak (#121 ke atas ikut v2_klip.json).

Hook (teks): **LUTUT DAH JELI.** / kecil: tapi hari belum habis
Hook (suara): "Lutut dah jadi jeli. Tapi hari ni... belum habis lagi."

Suara:
1. "Lebih kurang enam puluh kilometer dari pekan Sungai Siput, masuk ke kawasan Pos Yum, tanah tinggi Banjaran Titiwangsa."
2. "Kat sini tersorok satu air terjun: Lata Penyel."
   [bunyi air terjun naik penuh, 2-3 s]
3. "Air sejuk dari hutan tanah tinggi. Sekali celup... semua penat pagi tadi hilang."
FREEZE FRAME (shot air terjun penuh) + kad: **TANDA KEPALA AIR** · air tiba-tiba keruh · paras naik · bunyi gemuruh dari hulu · ranting hanyut → NAIK KE TEBING
   Suara: "Tapi seronok macam mana pun, kena ingat ni. Kalau air tiba-tiba keruh, paras naik, atau dengar bunyi gemuruh dari hulu... terus naik ke tebing. Hujan kat hulu boleh sampai walaupun tempat kita panas terik."
4. "Makan tepi sungai, terjun lagi, gelak lagi."
OUTRO ILMU + PENUTUP SIRI (kad: **APA YANG KITORANG DAPAT**): "Satu hari, dua tempat. Kitorang bangun jam dua pagi, berpeluh, sabar tunggu kabus, turun dengan lutut menggigil... dan semua tu berbaloi. Hutan bukan sekadar tempat lari dari bandar. Dia ajar kita sabar, ajar kita jaga sesama sendiri. Jadi... bila korang nak mula?"
Akhir: teks **BEREKEH x LATA PENYEL** · "Tag geng hiking korang."

## Kerja di PC (sesi local)

1. Suara: ElevenLabs API, key dalam env var `ELEVENLABS_API_KEY` di PC (jangan simpan dalam repo).
   Buat 3 sampel suara lelaki BM (baris hook Part 1), pengguna pilih satu. Simpan `voice_id` dalam `D:/CLAUDE/kerja/berekeh/v3/voice.json`.
2. Jana suara per baris (satu fail per baris), ukur panjang, susun timeline: footage ikut suara, bukan sebaliknya.
3. Render Part 1 SAHAJA dulu sebagai sampel. Lepas lulus, Part 2-5.
4. Siap: `D:/Video/berekeh/v3_part_N.mp4`. Satu part satu kad Agent Studio: `projects/berekeh-v3-pN` (parent `berekeh-v3`, stage `semak`, `finalFile`, `finalDir` D:\Video\berekeh). Preview 540p <8 MB (arahan ffmpeg dalam CLAUDE.md) ke asset store studio, url ke `.preview`. Caption: tulis `captions` [A hook, B pendek, C cerita] + `capPick` null, bukan `caption`.
5. Kad v2 lama (`berekeh-v2-r02..r04`, stage semak) dah diganti siri ni: tanya pengguna sebelum ubah atau padam.
