# gunung-pupuk

Kad Agent Studio: `projects/gunung-pupuk` (https://claude.ai/artifact/KaAo8haEaqFCnNngfYV4WR).
Footage: Drive https://drive.google.com/drive/folders/1Iy35qhz1tngs4urkmwcbYGDSwRKuhBx9 (dikongsi "anyone with link", muat turun dengan `gdown --folder`).

- `data/clips.json`: 216 video lepas buang duplicate. Id `Pnnn` = trip A Gunung Pupuk + Bubu (6-8 Jul 2024), `Gnnn` = trip B Gunung Gap + Ulu Semangkok (19 Jun 2022). `path` relatif kepada folder `gunung pupuk/` dalam muat turun. `w`/`h` ikut paparan (dah ambil kira rotation).
- `data/transcript/<id>.json`: perkataan whisper medium (`w`, `s`, `e`, `p`). Klip tanpa cakap boleh ada teks hantu; yang dah diulang tanpa prompt lebih bersih. Subtitle: ayat sebenar sahaja.
- `data/plan.json`: 9 reel, `items` = `[clip, in, out]` (saat), headline 2 baris `h1` / `h2`.

Status 25 Dis 2026: pelan siap, belum render. Tunggu dia tanda reel, kemudian satu sampel dulu.
