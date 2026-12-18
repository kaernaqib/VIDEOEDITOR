---
name: growth-hooks
description: Langkah 6 Growth System (Kallaway "hook engine"). Bina bank hook berasaskan data dari video outlier pesaing dan channel sendiri: awan power words (lift ikut outlier), jenis hook yang menang / kalah, bingkai spoken hook dan text hook dengan slot, dan anti-corak. Kemudian guna bank tu untuk tulis 3 text hook + 3 spoken hook untuk satu topik dalam suara character, dan belajar dari hook yang dia edit. Guna bila dia kata "hook engine", "list of hook", "bank hook", "power words", "hook apa jalan", "tulis hook untuk topik ni", atau langkah 6 growth-system.
---

# Growth Hooks (langkah 6)

Input: `data/analysis.jsonl` (pesaing, dari langkah 5), dan kalau ada `data/own_analysis.jsonl` (channel sendiri). Fail character dalam `social-video-scripts/references/characters/` kalau berkaitan.
Output: `hooks.md`, `hooks.json`.

Prinsip Kallaway: hook menang kerana **psikologi + perkataan kuasa**, bukan ayat. Bank ni untuk faham arah (perkataan, emosi, struktur), bukan untuk salin ayat. Dan: **AI belum boleh one-shot hook / script lebih baik dari manusia.** Sasaran 80-90%, dia tweak, versi yang dia tweak masuk balik ke bank, ulang 20-30 kali.

## A. Bina bank (sekali setiap imbasan niche)

```
S=.claude/skills/growth-system/scripts/growth.py
python $S powerwords growth/<slug>/data/analysis.jsonl --field hook_spoken --json growth/<slug>/data/pw_spoken.json
python $S powerwords growth/<slug>/data/analysis.jsonl --field hook_text --json growth/<slug>/data/pw_text.json
python $S report growth/<slug>/data/analysis.jsonl      # bahagian "Jenis hook"
```

Dari output tu dan hook verbatim dalam `analysis.jsonl`, tulis:

1. **Power words / frasa** (spoken dan teks berasingan): 20-40 teratas ikut lift, dengan n. Buang yang khusus pada satu akaun / satu event.
2. **Jenis hook**: ranking median outlier + hit rate. Nyatakan yang **kalah** juga (Kallaway: "if you…" bersyarat, framing takut / silap, hook berbilang ayat, nombor kredensial cenderung kalah; sahkan dengan data niche ni, jangan anggap).
3. **Bingkai spoken hook** (8-15): corak dengan slot, diambil dari hook outlier ≥ 2x. Format:
   - Bingkai: `Ini cara [hasil] tanpa [kesakitan biasa]`
   - Jenis: tutorial · Contoh asal: "…" (akaun, outlier) · Kenapa jalan: …
4. **Bingkai text hook** (5-10): teks skrin frame pertama, maksimum ~7 perkataan sebaris, 2 baris. Catat posisi dan gaya kalau nampak (atas kepala, tengah, kotak).
5. **Anti-corak**: hook dalam niche yang outlier < 0.7x dan sebab yang mungkin.
6. Kalau data channel sendiri ada: bandingkan hook dia vs niche (frasa yang dia guna terlalu kerap, jenis hook yang dia belum cuba).

Bila data nipis (< 20 hook relevan): guna `viral-content/references/hook-archetypes.md` (40 archetype) sebagai sandaran, dan tanda bahagian tu "bukan dari data".

### `hooks.json`
```json
{"updated": "YYYY-MM-DD", "source": "N video, julat tarikh",
 "power_spoken": [{"phrase": "...", "n": 6, "lift": 1.8}],
 "power_text": [{"phrase": "...", "n": 4, "lift": 1.5}],
 "types": [{"hook_type": "...", "n": 9, "median_outlier": 2.1, "hit_rate": 0.6, "verdict": "menang|kalah|tak pasti"}],
 "spoken_frames": [{"frame": "...", "type": "...", "example": "...", "source": "akaun · 3.4x"}],
 "text_frames": [{"frame": "...", "example": "...", "source": "..."}],
 "anti": [{"hook": "...", "why": "..."}],
 "approved": []}
```

## B. Guna bank untuk satu topik

Input: topik yang dia Ambil dari `top50.md` + **brain dump** dia (apa yang dia percaya / tahu yang orang lain tak; minta rakam suara atau taip bebas).

1. Kenal pasti take non-obvious dari brain dump (Zon Goldilocks: tak obvious, tapi sebaik didengar terasa obvious).
2. Tulis **3 spoken hook + 3 text hook** dalam **bahasa bercakap, bukan bahasa script** (lihat contoh dia dalam `growth-system/SKILL.md` bahagian Peraturan; baca kuat-kuat: kalau bunyi macam baca teks, tulis semula), setiap satu guna jenis / bingkai berbeza dari bank, dengan power words yang padan. Bahasa: suara character (BM santai, istilah English yang orang Malaysia guna).
3. Untuk setiap hook: jenis, bingkai yang dipakai, power words, kenapa sesuai untuk gelang topik ni.
4. Semak: faham dalam 2 saat tanpa bunyi? Satu ayat? Ada kontras / rasa ingin tahu? Tiada janji / angka rekaan (forex: compliance)?
5. Serah ke `viral-content` (forex / Amway: `social-video-scripts`) untuk script penuh.

## C. Gelung belajar

- Hook yang dia edit / lulus: simpan dalam `hooks.json.approved` (asal → versi dia, topik, tarikh). Lain kali tulis hook, baca `approved` dulu dan tiru gaya pembetulan dia (panjang, perkataan yang dia buang / tambah).
- Selepas post (coach mingguan): tambah outlier sebenar pada rekod `approved`. Hook sendiri yang menang ≥ 2x = bingkai keutamaan.
- Bina semula bank (bahagian A) setiap kali imbasan niche bulanan.
