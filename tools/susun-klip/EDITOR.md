# Editor pindaan (Susun Klip, `edit: 1`)

Aliran: Agent Studio "Cadang video" → dia tanda → "Buat video yang ditanda" → Claude buat SATU sampel dalam format ni → dia pinda dalam editor (klip, teks, subtitle, lagu) → komen `[Susun Klip · Pindaan]` → Claude render versi baru.

## Dokumen `timelines/<key>`
- `items[{id,clip,in,out,fx[],vol}]` (fx "fast" = laju 1.6x: `out-in` kekal panjang atas timeline), `texts[{id,t,d,small,big,y,size}]` (y 0-1 dari atas), `subs[{id,t,d,text}]`, `subY`, `music{id,start,vol}|null`, `grade`.
- `base` = salinan medan di atas bagi versi yang terakhir dirender. `rev` = naikkan setiap kali Claude tulis items/base baru (halaman terbuka muat semula).
- `status` "pindaan" / "lulus" / null, `draft{url,label,at,v}`, `changes[]`, `claudeNote`, `feedback`.
- Lagu: `music/<id>`. Fail asal lagu: `D:\CLAUDE\kerja\_songs_mp4\songs.json`.

## Bila komen Pindaan sampai
1. `db_get timelines/<key>` dan `library/<key>` (ikut `alias`), simpan sebagai JSON dalam folder kerja `editor/`.
2. `python tools/susun-klip/render_edit.py check doc.json lib.json songs.json`. Amaran luar beat = maklumat sahaja, ikut susunan dia.
3. `render_edit.py render doc.json lib.json songs.json out.mp4 --draft`, tengok contact sheet, kemudian render penuh (tanpa `--draft`).
   - **Render ikut bahagian (25 Dis):** skrip simpan setiap klip dan setiap potongan siap teks dalam `_cache` sebelah fail output, dan cuma render yang berubah. Jadi guna **folder output yang sama** untuk semua versi satu projek (`v1.mp4`, `v2.mp4`, ...) dan jangan padam `_cache` sebelum lulus. Draf dan penuh disimpan berasingan. `--fresh` paksa semua semula, `--cache DIR` kongsi cache. Sahkan baris "klip: N dirender, M guna semula". Bukan fail final: `_cache` dan `_work` jangan masuk `D:\Video`.
4. Salinan 540p bawah 8 MB → `upload_asset` Susun Klip.
5. Baca doc sekali lagi (dia mungkin ubah masa render), merge dengan `ifVersion`: `draft` (v+1), `base` = versi yang dirender, `rev`+1, `status` null, `changes` []. JANGAN tulis semula items/texts kalau dia dah ubah lagi.
6. Kemas kini kad Agent Studio (preview, susunStatus). Balas ringkas.

## Bila komen Lulus sampai (`[Susun Klip · Lulus]`)
Halaman dah bawa dia ke tab Video siap dan tunggu final. Render penuh ikut doc semasa (termasuk perubahan yang belum dihantar) dalam folder kerja, kemudian salin fail siap sahaja → `D:\Video\<projek>\` → salinan 540p ke `upload_asset` → merge `draft {url, label: "Final", at, v, final: true, file: "<path penuh>"}` + `base`; kekalkan `status: "lulus"`. Kad Agent Studio: `finalFile`, `finalDir`, `preview`, `stage: "final"`.
Medan `card` = id kad Agent Studio (`projects/<card>`), isi masa buat doc: ia jadi butang "Kad dalam Agent Studio" (`#video:<card>`).

Sesi cloud (footage dari Drive, tiada D:): arahan ambil data, lagu dan render ada dalam [CLOUD.md](CLOUD.md) bahagian 2.

Reel montaj lama → format ni: `render_edit.py from-montage plan.json lib.json songs.json SONG_ID START out.json --key <key>`.
Teks `utama` lain (split screen, dll.) belum disokong. Contoh pertama: `lata-perangin-r02`, kerja di `D:\CLAUDE\kerja\lata-perangin\editor\`.
