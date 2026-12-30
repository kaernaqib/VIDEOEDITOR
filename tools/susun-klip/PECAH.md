# Pecah jadi reel (Agent Studio → Susun Klip)

> **Aliran baru (24 Dis 2026), menang atas langkah di bawah bila bercanggah:**
> 1. `[Agent Studio · Cadang video]`: sediakan footage kalau belum, tengok semua klip, tulis `projects/<id>.suggest = [{id, title, format, style, length, why, on}]`. Format ikut yang dia pilih (`sgFormats` / baris "Format yang aku nak"), resipi dalam [FORMAT.md](FORMAT.md). Berhenti di situ.
> 2. `[Agent Studio · Buat video]`: dia dah tanda. Edit penuh + render SATU sampel dalam format editor ([EDITOR.md](EDITOR.md)), tulis `library/<key>-rNN` alias, `timelines/<key>-rNN` (`edit: 1`, `draft`, `grade` ikut baris Warna: `docs/claude/agent-studio.md`) dan kad `projects/<id>-rNN` (stage "semak", `format` sama dengan cadangan). Yang lain selepas sampel lulus.
> 3. Dia pinda dalam editor → `[Susun Klip · Pindaan]` → EDITOR.md.

Satu kolam footage, banyak reel. Setiap reel ada projek Susun Klip sendiri (timeline dah disusun Claude) dan kad Agent Studio sendiri.

Bila: komen `[Agent Studio · Pecah jadi reel]`, atau brief "analyze dan bagi suggestion berapa banyak video" untuk projek yang footage-nya dah ada dalam Susun Klip (`projects/<id>.susun = <key>`). Kalau footage belum disediakan, buat langkah "Sediakan Susun Klip" dulu.

## Langkah

1. Baca `library/<key>` (db Susun Klip). Tengok semua klip: sprite (`sprite.url`, petak 160x90, `cols` lajur, susunan ikut `i`), dan frame lebih besar dari proxy kalau perlu. Untuk klip bercakap, transkrip dulu.
2. Cadang reel: setiap satu satu cerita / satu momen penuh, gaya yang sesuai (beat-montage untuk vlog tanpa cakap, cinematic-quote untuk pemandangan tenang, utama untuk vlog bercerita). Elak klip berulang antara reel. Ikut peraturan CLAUDE.md (reel vlog bercerita 60-120 s; montaj dan quote lebih pendek).
3. Untuk setiap reel `NN` (01, 02 ...), tulis dalam db Susun Klip:
   - `library/<key>-rNN` = `{alias: "<key>", title: "<Tajuk kolam> · RNN · <tajuk reel>", reel: "NN", parent: "<key>"}`
   - `timelines/<key>-rNN` = `{project, items: [{id, clip, in, out}], style, opts, note: "", status: null, sentAt: null, draft: null, feedback: [], claudeNote: "<kenapa reel ni + arc ringkas>", updatedAt}`. Gambar: `out - in` 1-8 s.
4. Dalam db Agent Studio, kad `projects/<id>-rNN`: `parent, reel, susun: "<key>-rNN", title, hook, length, note, style, series, stage: "render", susunStatus: "Disusun Claude, tunggu semakan"`. Kad induk: `susunStatus` tambah "dipecah jadi N reel".
5. Jangan render. Dia buka setiap reel dalam Susun Klip (dropdown projek), betulkan susunan, pilih gaya, tekan **Claude edit**. Komen edit tu datang macam biasa; render ikut `render_timeline.py` atau skill gaya.

## Dalam halaman

- Susun Klip: tile footage tunjuk `×N` (dipakai dalam reel ni) dan label ungu `R02` (dah dipakai reel lain dari kolam sama). "Belum guna" sorok kedua-duanya. Nama fail Drive yang panjang (`folder/uuid.JPG`) dipendekkan jadi "Foto 3" / "Video 2".
- Agent Studio: kad induk ada butang **Pecah jadi reel** (atau "Cadang reel lagi") dan senarai reel dengan butang Susun ↗.
