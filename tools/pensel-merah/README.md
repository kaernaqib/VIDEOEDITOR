# pensel-merah

Reel 9:16 motion graphics: latar merah berjalur, lukisan pensel dilukis pen, teks besar ikut sebutan, kad nama 3D. Status: sampel pertama (takaful, medical card company), menunggu semakan.

1. Folder kerja: `npm i roughjs @fontsource/noto-sans`, salin `contoh/scenes.js` (babak) dan `contoh/prep.py`. Letak `photo.png` dan `logo.png`.
2. Suara ElevenLabs `/with-timestamps`: `vo.mp3` + `align.json`. `prep.py` jadikan `vo.wav` + `job.js` (dalam contoh, ayat hujung `l0.*` disambung pada 27.62 s). Ejaan "Haykal" untuk sebutan "Haikal".
3. `node render.js <kerja> stills 0,5,10` untuk semak, juga tulis `sfx.json`.
4. `python audio.py <kerja> <saat>` jana SFX + muzik, hasil `mix.wav`.
5. `node render.js <kerja> frames 0 999` (boleh pecah julat, jalan serentak), kemudian gabung `fr/%05d.jpg` + `mix.wav` guna ffmpeg, -14 LUFS.

Lukisan kongsi (kad, orang, bangunan) dalam `lukisan.js`. Warna tukar dalam `JOB.theme` (lihat `contoh-probiotic/prep.py`, tema hijau). `JOB.photo` = gambar pada kad nama; tanpa gambar, huruf K dipapar.
