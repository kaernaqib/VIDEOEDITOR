---
name: clipper-agent
description: Agent clipper untuk kempen ClippersFarm (macam OpusClip). Ambil campaign brief + video sumber (link YouTube, link Google Drive, atau fail di PC), potong podcast / video panjang jadi beberapa short 9:16 yang engaging dan convert views - cari momen viral ikut brief (skor virality 0-100), potong senyap dan filler, reframe ikut muka (track / skrin+facecam / dua penceramah / fit), caption animasi perkataan demi perkataan, hook title 3 saat pertama, progress bar, audio -14 LUFS, kemudian semak setiap klip ikut syarat brief dan tulis caption post + hashtag. Guna bila dia kata "clippersfarm", "clip podcast ni", "buat short dari video panjang", "opusclip", "campaign brief", "clipping campaign", beri link YouTube / Drive dengan brief kempen, atau komen Agent Studio bermula "[Agent Studio · Clipper".
---

# Clipper agent (ClippersFarm)

Brief + video panjang → N short 9:16 siap post, setiap satu dengan skor virality, tajuk hook, caption post dan laporan semakan brief.
Skrip: `scripts/clipper.py` (satu fail, subcommand). Claude yang buat keputusan kreatif (momen mana, hook apa); skrip buat kerja berat.

```
brief ─┐
       ├─ 1 ingest ─ 2 transcribe ─ 3 candidates ─ 4 Claude pilih (clips.json) ─ 5 render ─ 6 check ─ 7 semak & post
video ─┘
```

## Folder

- Kerja: `D:\CLAUDE\kerja\clippersfarm\<kempen>\` (venv kongsi di `D:\CLAUDE\kerja\clippersfarm\.venv`). Satu kempen = satu folder; satu video sumber = satu subfolder `src_<n>\` (work dir untuk skrip).
- Siap: `D:\Video\clippersfarm\<kempen>\<id>.mp4` (copy, bukan move; semak saiz sama). Tiada fail kerja dalam `D:\Video`.
- D: tiada → berhenti dan beritahu.
- Setup sekali: `powershell -ExecutionPolicy Bypass -File <skill>\scripts\setup.ps1` (faster-whisper, yt-dlp, gdown, OpenCV). Model muka YuNet (230 KB) dimuat turun sendiri ke `<skill>\models\`. Fon Montserrat + Anton ada dalam `<skill>\fonts\`.

Dalam arahan di bawah, `PY` = `D:\CLAUDE\kerja\clippersfarm\.venv\Scripts\python.exe` dan `CL` = `<skill>\scripts\clipper.py`. Set `PYTHONIOENCODING=utf-8`.

## Mod cloud (dari phone / app Claude, PC tak perlu hidup)

Bila sesi ini berjalan di cloud (Linux, tiada D:):
- **Setup** awal setiap sesi: `PY=$(bash skills/clipper-agent/scripts/cloud_setup.sh)` (idempotent, ~1-2 minit sesi baru). Model muka sudah ada dalam `models/`.
- **Folder kerja**: `$HOME/clippersfarm/<kempen>/src_<n>/` (hilang bila sesi tamat; itu OK).
- **Sumber**: link Google Drive ("Anyone with the link") atau fail yang dia upload. **YouTube disekat di cloud** (bot check): minta link Drive, atau jalankan ingest di PC. Kalau dia hanya ada link YouTube, boleh guna connector YTPuller untuk ambil transkrip dan pilih momen dulu (langkah 4), kemudian render di PC.
- **Serah**: `PY CL small --work <src>` buat salinan 720p ≤ 7.2 MB (had connector Google Drive ~7.5 MB satu fail). Muat naik salinan kecil ke folder Drive **"claude"** (id `1Lj6kvDWFWtitCSpyGzCvMjwJzSWMPZ54`, milik Gmail kedua dia, dikongsi dengan hak tambah fail; dia minta 3 Dis 2026 klip disimpan di sini), dalam subfolder `<kempen>` (cipta dengan `create_file` mimeType folder, `parentId` folder claude). Fail yang dimuat naik dimiliki akaun connector, jadi storan dikira pada akaun tu, bukan pemilik folder dengan `create_file` (`base64Content` = `sha256:<hash>:<path>`, `disableConversionToGoogleType: true`), dan hantar satu sampel terus dalam chat dengan SendUserFile. Klip > ~70 s mungkin perlu `--height 960`.
- **Post**: fail PENUH (1080p, `<id>.mp4`) dimuat naik terus ke Zernio melalui presigned URL (tiada had 7.5 MB), bukan salinan kecil. Sahkan akaun, caption dan masa dulu.

## 1. Brief → `brief.json`

Brief boleh datang sebagai Google Doc (baca dengan connector Google Docs), PDF / teks dalam Drive, atau ditampal. Tulis `<kempen>\brief.json` (contoh: `examples/brief.json`). Medan penting:

| Medan | Maksud |
|---|---|
| `min_sec`, `max_sec` | panjang klip yang dibenarkan kempen (default 20-75 s) |
| `clips_wanted` | berapa klip nak dihasilkan |
| `keywords` | topik yang kempen nak tonjolkan (naikkan skor calon) |
| `must_mention` | perkataan / nama yang MESTI disebut atau ditunjuk dalam klip |
| `avoid` | topik / perkataan yang dilarang |
| `hashtags`, `mentions`, `cta` | wajib dalam caption post |
| `caption_style` | `pop` (default, perkataan aktif warna aksen + pop), `box` (kotak warna), `bold` (Anton besar), `clean` (tanpa highlight) |
| `accent` | warna aksen (#hex), default kuning `#FFE600` |
| `watermark` | teks kecil di atas (cth. nama channel) kalau brief minta kredit |

Kalau brief tak sebut sesuatu, guna default dan tulis dalam `notes`. Kalau syarat kabur (cth. "mesti ada logo"), tanya dia SEKALI sebelum render penuh.

Hak kandungan: kempen ClippersFarm bagi kebenaran untuk klip kandungan mereka. Jangan klip video yang bukan dari brief kempen tanpa dia sahkan.

## 2. Ingest

```
PY CL ingest "<link YouTube | link Drive | D:\path\video.mp4>" --work <kempen>\src_1
```
- YouTube: yt-dlp, sampai 1080p, simpan tajuk/chapter dalam `meta.json`. Kalau keluar "Sign in to confirm you're not a bot": tambah `--cookies-from-browser chrome` (atau `edge`/`firefox`). Sesi cloud memang kena sekat; jalankan di PC.
- Google Drive: gdown; fail mesti "Anyone with the link". Kalau gagal, guna salinan Drive desktop (`G:\My Drive\...`) sebagai path tempatan.
- Video pendek (< 90 s) tak perlu dipotong: terus langkah 4 dengan satu klip `start: 0, end: <durasi>`.

## 3. Transkrip + calon

```
PY CL transcribe --work <src> --model medium [--lang ms]
PY CL candidates --work <src> --brief <kempen>\brief.json --top 25
```
- Model: `small` (cepat, EN ok), `medium` (default untuk BM / rojak), `large-v3` (paling tepat, perlahan di CPU; ~1x masa sebenar). Beritahu anggaran masa sebelum mula; jalankan di latar belakang dan bagi update. Podcast 1 jam dengan `medium` di CPU boleh ambil 20-40 minit.
- Output: `transcript.md` (setiap ayat dengan masa), `candidates.md` (25 tetingkap terbaik ikut skor heuristik: hook ayat pertama, tenaga suara, pace, ayat habis, kata kunci brief).

## 4. Claude pilih momen (bahagian paling penting)

Baca `transcript.md` penuh (bukan hanya calon; heuristik cuma petunjuk) dan `meta.json` (chapter YouTube membantu). Pilih `clips_wanted` klip, tak bertindih, ikut rubrik **virality score 0-100**:

| Kriteria (0-25 setiap satu) | Soalan |
|---|---|
| **Hook** | 1-3 saat pertama buat orang berhenti scroll? Mula dengan ayat paling kuat: soalan, kenyataan berani, nombor, konflik, "rahsia", kesilapan. Jangan mula dengan "so", "and", "dan", salam, atau konteks lambat. |
| **Faham sendiri** | Orang yang tak tengok podcast faham tanpa konteks? Ada setup → isi → payoff. |
| **Nilai / emosi** | Ada tips berguna, cerita, kelakar, kontroversi sihat, atau pendapat kuat? |
| **Brief & trend** | Kena dengan `keywords`/`must_mention`, topik semasa, dan selamat dari `avoid`? |

Teknik yang buat klip convert:
- **Hook dulu, konteks kemudian**: kalau payoff paling kuat ada di tengah, boleh mula klip di ayat itu (atau pindah dengan `cuts` buang bahagian lambat di awal).
- **Buang lemak** dengan `cuts` (julat masa sumber): tangent, ulang, "macam mana nak cakap". Jump cut senyap dibuat automatik (`max_gap` 0.45 s).
- **Habis kuat**: tamat pada punchline / kesimpulan, bukan tengah ayat. Sweet spot 25-50 s untuk TikTok/Reels, sampai `max_sec` kalau ceritanya perlu.
- **Hook title** ≤ 8 perkataan, huruf besar, curiosity gap ("DIA RUGI RM200K SEBAB SATU SILAP"). Guna `|` untuk pecah baris.
- **keywords** klip: 2-6 perkataan yang diwarnakan aksen bila disebut (nombor, nama, kata emosi).
- Pelbagaikan: jangan semua klip topik sama atau dari 5 minit yang sama.

Tulis `<src>\clips.json` (atau `<kempen>\clips.json` kalau satu sumber):

```json
{
 "brief": { ...isi brief.json... },
 "clips": [
  {"id": "c01", "start": "12:04.5", "end": "12:58.0",
   "title": "Silap paling mahal dalam bisnes",
   "hook": "DIA RUGI RM200K|SEBAB SATU SILAP",
   "keywords": ["RM200K", "silap", "partner"],
   "cuts": [["12:20.1", "12:26.8"]],
   "layout": "auto",
   "score": {"total": 86, "hook": 23, "standalone": 21, "value": 22, "brief": 20},
   "why": "Nombor besar + kesilapan di 2 s pertama; cerita lengkap; payoff jelas",
   "post_caption": "Satu keputusan, RM200K hilang 😳 Kau pernah buat silap ni? Tonton episod penuh di YouTube Podcast XYZ #podcastxyz @podcastxyz"}
 ]
}
```

Medan pilihan setiap klip: `layout` (`auto` | `track` | `screencam` | `split2` | `fit` | `vertical`), `cam` ([x, y, w, h] pecahan frame, untuk paksa kotak facecam), `caption_style`, `accent`, `caption_y` (0-1), `hook_y`, `hook_sec` (default 3.2), `fix` ({"perkataan salah": "betul"} untuk ejaan caption), `max_gap`, `no_jumpcuts`, `keep_fillers`, `still_t`.

**Gaya brand** (`"style"` dalam brief atau klip, modul `scripts/stylefx.py`): baca `style.json` yang dah dikunci dan ganti rupa caption.
- `utama` (`skills/brand-style/brand/utama/`): caption Anton putih huruf besar di y 76% (layout track/fit) dengan kata kunci kuning `#f6d34a` statik (BUKAN karaoke putih→kuning: dia dah tolak), hook jadi frasa bertindan kuning FR-01 di atas (satu baris setiap 0.4 s + bunyi thud), 2-4 kata kunci klip pop di bawah KW-01 (2.2x→1x, gegar, glow, bunyi pop; tak diulang dalam caption), punch-in TR-02 1.25x pada 3 pop pertama, kilat hitam putih TR-01 + perkataan pada "but/tapi/sebenarnya" (maks 2; atau senarai sendiri `"flash": [{"t": "12:20.5", "word": "TAPI", "kind": "bw"|"film"}]` dalam masa sumber), zoom potongan 1.08x. SFX dijana sendiri (pop, thud, whoosh, click; tiada isu hak cipta), audio tetap -14 LUFS. Kiraan potong dan bracket REC tak dipakai untuk klip podcast.
- `authority`: kata kunci kuning `#FFD21F` statik, punch 1.12x. `omgadrian`: caption Instrument Serif italic, hook bertindan kuning.
- Brief larang sesuatu → `"style_off": ["sfx", "flash", "kw_pop", "punch", "stack_hook"]`. Syarat brief sentiasa menang.

**Transition zoom** (default hidup): setiap jump cut bertukar antara zoom 1.0 dan punch-in 1.12 (selang-seli), dan setiap shot zoom perlahan +3.5%, macam OpusClip. Pada layout `screencam` hanya panel facecam yang zoom; `split2` tiada zoom. `"zoom": false` (klip atau brief) untuk matikan, `"punch": 1.08` untuk lebih halus.

Layout `auto` pilih sendiri dari pengesanan muka pada klip itu:
- **track**: satu orang / tukar kamera → tetingkap 9:16 ikut muka macam jurukamera (zon mati supaya tak goyang, lompat terus bila potong shot).
- **screencam**: muka kecil dan pegun di tepi (stream / skrin + webcam) → skrin di atas, facecam di bawah.
- **split2**: dua orang jauh dalam satu shot → orang kiri di atas, kanan di bawah.
- **fit**: tiada muka (slide, B-roll, wide) → frame penuh atas latar blur.
- **vertical**: sumber dah menegak.

## 5. Render: satu sampel dulu

```
PY CL render --work <src> --clips <clips.json> --only c01 --still     # PNG layout, murah
PY CL render --work <src> --clips <clips.json> --only c01             # satu klip penuh
```
Tunjuk `clips\c01\still.jpg` dan klip c01 pada dia. **Jangan render semua sebelum dia OK gaya** (peraturan CLAUDE.md: satu sampel dulu). Lepas OK:
```
PY CL render --work <src> --clips <clips.json>                         # semua
```
`--preview` untuk encode cepat (kualiti rendah). Output setiap klip: `clips\<id>\<id>.mp4` (1080x1920, 30 fps, H.264, -14 LUFS), `thumb.jpg`, `subs.ass`, `faces.json`; ringkasan dalam `report.json`.

Bila dia minta ubah satu benda (hook, warna, layout, potongan), ubah dalam `clips.json` dan render semula klip itu sahaja dengan `--only`.

## 6. Semak brief

```
PY CL check --work <src> --clips <clips.json>
```
Semak panjang, `must_mention` disebut, `avoid` tiada, hashtag/mention dalam caption post, saiz 1080x1920. Betulkan semua sebelum serah. Kemudian tengok sendiri: buat contact sheet (`ffmpeg -i c01.mp4 -vf "fps=1/4,scale=270:-1,tile=6x2" sheet.jpg`) dan semak muka tak terpotong, caption tak tutup muka, hook boleh baca.

## 7. Serah, semak dan post

**Clipper Studio** (https://claude.ai/artifact/215hip51JguhQDjj6mesrE, salinan `tools/clipper-studio/index.html`): galeri macam OpusClip. Setiap klip satu dokumen db `clips/<kempen>-<id>`:
`campaign, cid, title, hook, score{total,hook,standalone,value,brief}, why, duration, layout, source, transcript, video (/_blob/<id>), thumb, videoId, thumbId, post_caption, status (review|approved|scheduled|posted|rejected), account, postAt "YYYY-MM-DDTHH:mm", note, waiting (approve|edit|null), zernioPostId, posts, post_url, submission{status requested|submitted|failed, disclosure hashtag|label|both|none, requested, at, error}`. Kempen boleh ada `cf_url` (link halaman kempen dalam ClippersFarm).
Akaun pilihan dalam `settings/main.accounts` [{id, label, platform, workspace}] (id akaun Zernio). Akaun clipping sekarang: TikTok @realtalk.official1 (Zernio 3, api.zernio.com, melalui API key proxy; bukan connector). Semak `accounts_list` / API dulu, jangan guna ID tetap tanpa semak.

Lepas render: muat naik `<id>.mp4` (≤ 15 MB; kalau lebih guna `small --max-mb 14 --height 1920`) dan thumb ke asset store studio (`Artifact` publish `asset: true`, `url` studio), kemudian `ArtifactData` batch set dokumen klip dengan `status: review`. Jangan republish halaman untuk tukar data.

**Kempen baru dari studio.** Butang "+ Kempen baru" simpan dokumen `campaigns/<slug>` (`name, videos[], brief, clips_wanted, min_sec, max_sec, caption_style, accent, tags, notes, status baru|proses|siap|ralat, progress, created`) dan hantar komen `[Clipper Studio · Kempen baru · campaigns/<slug>] ...`. Sesi yang memantau JANGAN buat kerja klip sendiri (satu kempen = satu chat): panggil `start_session` (tajuk `Clip: <nama kempen>`, initiation "user_asked") dengan prompt penuh (isi dokumen kempen, url studio, arahan ikut CLAUDE.md + skill ini, buat SATU klip sampel dulu, kemas kini `campaigns/<slug>.status/progress` dan tambah dokumen `clips/<slug>-<id>`), set `status: proses`, `progress: "Chat baru dibuka"`, kemudian balas thread "Chat baru dibuka: Clip: <nama>" dan resolve. Brief dalam bentuk link Google Doc: baca dengan connector Google Docs. Kalau semua link YouTube dan sesi di cloud: set `status: ralat`, `progress: "Perlu PC (link YouTube)"` dan beritahu dia.

Butang dalam studio hantar komen ke sesi Claude yang memantau (`[Clipper Studio · Lulus · clips/<id>] ...` atau `[Clipper Studio · Edit · clips/<id>] ...`). Untuk terima arahan, pantau studio dengan `ArtifactComments`. **Lulus & jadualkan** dengan akaun + masa + caption dikira pengesahan dia: upload fail penuh ke Zernio, `posts_create` dengan `scheduledFor` + `Asia/Kuala_Lumpur`, kemudian update dokumen `status: scheduled`, `zernioPostId`, `waiting: null`, dan balas dalam thread. Kalau akaun "belum dipilih", tanya dulu. **Minta edit**: ubah `clips.json`, render semula klip itu, muat naik video baru, update `video`/`thumb`/`status: review`, balas dalam thread.


1. Copy klip siap ke `D:\Video\clippersfarm\<kempen>\` (semak saiz sama).
2. Semakan: guna skill `video-review` (Artifact dengan komen ikut saat) atau kad Agent Studio (preview 540p < 8 MB ke asset store, tulis `projects/<id>.preview`).
3. Jadual post: skill `autopost-zernio` dengan `post_caption` setiap klip. SAHKAN akaun, caption dan masa dengan dia dulu. Kandungan kempen ClippersFarm bukan kandungan FIRA: jangan post ke @therollersmy (IG + TikTok, dulu @firaworldwide / @firaindicator) tanpa dia sahkan akaun mana untuk clipping.
4. Lepas post, dia hantar link post ke dashboard ClippersFarm untuk dikira views (Claude tak boleh log masuk ClippersFarm bagi pihak dia).

Laporan akhir pada dia: jadual ringkas setiap klip (id, masa sumber, durasi, skor, hook, layout) + lokasi fail + apa yang gagal semakan (kalau ada).


## Submit ke ClippersFarm (langkah 6)

**Disclosure default = Both** (dia tetapkan 4 Dis 2026, tak perlu tanya). Supaya pengakuan tu benar, SETIAP post klip ClippersFarm mesti ada kedua-duanya: hashtag `#ad` dalam `post_caption` (letak di hujung, bersama hashtag wajib kempen), dan label paid-partnership platform. Di Zernio, TikTok: `platformSpecificData.commercialContentType: "brand_content"` (privacy bukan SELF_ONLY); Instagram: `isPaidPartnership: true`. Admin ClippersFarm sahkan kepada dia (4 Dis 2026) bahawa disclosure memang dipilih Both, jadi submit sebagai Both walaupun klip lama dipost sebelum peraturan #ad + label ni.

Selepas klip dipost: ambil link post sebenar (Zernio `posts_get` → URL platform; tunggu sampai status published) dan tulis `post_url`, `status: posted` dalam dokumen klip. Kempen OPAI terima TikTok dan Threads sahaja: semak platform yang dibenarkan dalam brief sebelum pilih akaun.

Dalam studio, dia pilih **Ad disclosure** dan tekan **Submit ke ClippersFarm**: dokumen dapat `submission.status: requested` dan komen `[Clipper Studio · Submit ClippersFarm · clips/<id>] Kempen: ... Link post: ... Ad disclosure: ...` dihantar. Tekanan butang itu ialah pengesahan dia untuk submission tu.

Hanya sesi yang jalan **di PC dia** (app Claude desktop, local) dengan **Claude in Chrome** boleh buat langkah ni; sesi cloud tak boleh capai ClippersFarm yang dah log masuk. Sesi cloud yang terima komen ni: balas dalam thread bahawa ia perlu chat pemantau di PC, jangan cuba log masuk sendiri.

Langkah di PC (Claude in Chrome, tab baru):
1. Buka `cf_url` kempen, atau ClippersFarm → Browse Campaigns → cari nama kempen → View brief.
2. Turun ke **Your Submissions**. Tampal `post_url` dalam kotak link.
3. Pilih Ad disclosure ikut `submission.disclosure` (default **Both**, pilihan tetap dia sejak 4 Dis 2026: jangan tanya lagi) (hashtag = hashtag dalam caption, label = label paid-partnership platform, both, none = "No disclosure yet"). Jangan teka pilihan lain.
4. Tekan **Submit video**. Sahkan link muncul dalam senarai submission.
5. Update dokumen: `submission.status: submitted`, `submission.at` (ISO). Kalau gagal (akaun tak verified, platform tak dibenarkan, kempen penuh): `submission.status: failed`, `submission.error` ringkas. Balas dalam thread dan resolve.
Jangan join kempen baru, tukar akaun di Social Accounts, atau isi apa-apa selain borang submission tanpa tanya dia. Password tak pernah disimpan; guna sesi Chrome yang dah log masuk.
