# Sumber rujukan

Dikaji 16 Dis 2026 (kajian visual mendalam: lihat `patterns.md`, `text-effects.md`, `fonts.md`). Galeri = untuk lihat corak (jangan salin site orang bulat-bulat; ambil prinsip). Komponen/prompt = boleh guna ikut lesen.

| Sumber | Apa | Percuma? | Cara Claude guna |
|---|---|---|---|
| [supahero.io](https://supahero.io/) | ~200 screenshot hero site sebenar (Linear, Stripe, Raycast, Resend). Kini sebahagian screensdesign.com | Lihat percuma | Browser pane: cari hero ikut niche, catat layout + skala headline |
| [navbar.gallery](https://navbar.gallery/) | 500+ navbar sebenar, desktop + telefon (menu terbuka). Tapis jenis (Mega, Dropdown, Full Screen, Side Bar, Announcement) dan gaya (Minimal, Dark, Animated, Brutalist, Bento) | Percuma | Rujukan navbar + menu telefon |
| [refero.design](https://refero.design/) | Pustaka besar screenshot UI/UX web + app, boleh cari ikut elemen | Sebahagian berbayar, perlu log masuk | Browser pane (dia sign in sendiri). Halaman render JS, web-fetch tak dapat isi |
| [kage.design](https://kage.design/) | 664 design, 3,500+ komponen, ditukar jadi prompt untuk Claude Code / Cursor. Ada **MCP** dan skills | Tiada harga dinyatakan | Pilihan: pasang MCP kage (minta izin). Tag gaya: Minimal, Editorial, Dark, Brutalist, Retro, Playful, Glass, Bento |
| [scrolltide.co](https://www.scrolltide.co/) | Prompt + template "sinematik": 192 template, 154 komponen, 277 shader, scroll / 3D / WebGL. Stack React, Next, Tailwind, Framer Motion, GSAP, Three.js, Lenis. Ada **MCP** | Berbayar ($299 seumur hidup), ada /free | Rujukan arah Sinematik. Prompt berbayar: hanya kalau dia beli dan bagi |
| [motionsites.ai](https://motionsites.ai/) | Prompt website AI + template 3D, ikut industri (hartanah, F&B, kewangan, SaaS, travel...). Ada **MCP**, latar, Academy | Berbayar ("Go Unlimited"), perlu daftar | Sama macam scrolltide |
| [originkit.dev](https://www.originkit.dev/) | 400+ komponen animasi percuma untuk website moden | Percuma | Browser pane (render JS): salin komponen React, sesuaikan token |
| [21st.dev](https://21st.dev/) | 12,000+ komponen React + Tailwind, template, tema shadcn, shader, gradient. CLI `npx @21st-dev/cli@latest init --client claude`, MCP, OpenAPI | Lihat percuma, 2 salinan sehari percuma; ahli tanpa had | Skill `21st:21st-ui` dah ada dalam sesi ini |
| [aimotions.art](https://aimotions.art/) | 195 gaya animasi teks dengan prompt (CSS/SVG/WebGL/Canvas), ada `prompts.json` dan `llms.txt` | Percuma, "free to use in your own projects" | Baca prompt gaya, guna untuk satu headline. Lihat `motion.md` |
| [usemodify.com](https://usemodify.com/) | Katalog fon open-source (OFL, MIT, Apache, CC0...) ikut kategori: mono, pixel, didone, rounded, blackletter, script, slab, sans | Percuma | Cari fon display unik. Semak lesen setiap fon, self-host `.woff2` |

## Skill & MCP luar
| Nama | Apa | Lesen | Pasang |
|---|---|---|---|
| **21st-ui** | Cari / pasang / jana komponen 21st.dev | - | Dah ada (`21st:21st-ui`) |
| **Hallmark** (Nutlope/hallmark, commit 04977e1) | Skill anti-AI-slop: 3 tema ditawar, hero dulu, `sloplint` semak kod + render, mod audit / redesign | MIT | **DIPASANG 16 Dis** di `~/.claude/skills/hallmark` (salin folder `skills/hallmark` dari repo, tanpa `install.mjs` / `install-hook.mjs` yang ubah settings.json). Linter: `node ~/.claude/skills/hallmark/scripts/sloplint.mjs <fail>`. `--render` perlu `npm i -g puppeteer-core` + Chrome (belum dipasang). `imagegen.mjs` hantar ke api.together.xyz hanya jika `TOGETHER_API_KEY` ada. Panggil `/hallmark` atau sebut namanya |
| **Astryx** | Design system Meta (open source), CLI + MCP, sesuai untuk app / dashboard | MIT | `npx skills add akillness/jeo-skills --skill astryx --agent claude-code` (wrapper komuniti; semak repo dulu) |
| **Hairline** (lucasmarkes/hairline) | Ilustrasi garis isometrik yang ikut kursor, fail HTML ~35 kB, tiada dependency. `hairline-create` + `hairline-adopt` (tukar ikon/logo SVG jadi wireframe interaktif) | MIT | `npx skills add https://github.com/lucasmarkes/hairline --skill hairline-create` |
| **unslop-anything** (erkamyaman/unslop-anything, sebelum ni dicatat "Unslop tak dijumpai") | Penyemak: skor /24 sebelum dan selepas, 57 peraturan detector kod, mod `review` (skor sahaja), `treat` (baiki + before/after), `style`, `chart` (catat peraturan brand). Uji: tutup logo, halaman masih nampak macam brand tu | Lihat repo | **DIPASANG 16 Dis** (commit 7187fca, MIT) di `~/.claude/skills/unslop-anything`, salin folder skill sahaja; `hook` (ubah settings) TIDAK dijalankan. Panggil `/unslop-anything review <halaman>`. Detector tanpa internet: `node ~/.claude/skills/unslop-anything/scripts/detect.js <folder>` |
| **MCP Kage** (DISAMBUNG 16 Dis, user scope dalam `~/.claude.json`; tool `mcp__kage__*` muncul dalam chat baru) | PERCUMA, tiada akaun/key. Tool: `design_brief` ("site macam Linear untuk klinik gigi" → prompt + screenshot design terdekat), `search_designs`, `get_design` (prompt, taksonomi, komponen, screenshot), `get_component`, `list_taxonomy`. Prompt menerangkan layout, tipografi, ruang, warna, bukan jenama/copy | Percuma | `claude mcp add --transport http kage https://kage.design/mcp` (minta izin dulu: ubah config) |
| MCP Refero | 145,000+ skrin + 12,000 user flow dengan metadata UX | Perlu langganan Pro | Kalau dia langgan. Ada juga **Refero Skill** percuma (metodologi: kaji rujukan dulu, kemudian reka): `npx skills add https://github.com/referodesign/refero_skill` |
| MCP scrolltide / motionsites | Prompt template sinematik | Berbayar ($299 / "Go Unlimited") | Hanya kalau dia beli |

## Kit tiga peranan (artikel "23 tools to build websites that aren't AI slop", AI Builder Space, 14 Dis 2026)
Artikel: https://aibuilderspace.substack.com/p/23-tools-to-build-websites-that-arent (hanya 11 tool pertama boleh dibaca, selebihnya berbayar). Semua repo di bawah disahkan wujud 16 Dis. Dipasang: Hallmark, Taste, unslop-anything. Yang lain belum.

Urutan: **pereka** (sebelum bina: fon, warna, layout) → **animator** (semasa bina: gerak) → **penyemak** (selepas bina: cari rupa AI, baiki). Ikut urutan supaya bila rosak, tahu peringkat mana punca.

| Peranan | Skill | Kegunaan | Pasang |
|---|---|---|---|
| Pereka | Hallmark | 50 rupa siap, tawar 3, hero dulu, semak 8 lebar skrin, foto sebenar berkredit, tak reka angka/review. `/hallmark redesign` | Dah dipasang |
| Pereka | frontend-design (Anthropic) | Rancang fon, warna, layout dulu, elak pilihan template | `npx skills add anthropics/skills --skill frontend-design` |
| Pereka | Taste (Leonxlnx), nama skill `design-taste-frontend` | Foto sebenar (foto berlesen dari Wikimedia Commons / picsum bila klien tiada gambar), satu seksyen satu skrin, gerak masuk hero + 1-2 momen, gate semakan dalam Chrome headless (1440, 1024, 768, 390) | **DIPASANG 16 Dis** (commit 952435f, MIT) di `~/.claude/skills/design-taste-frontend`. Ada hook Stop dalam SKILL.md: bila skill aktif dan ada build terbuka (`.taste-skill/build.json`), `gate.mjs` halang serah selagi ada FAIL. Tutup build: `node <skill>/scripts/gate.mjs --done "<kata dia>"`. Perlu Node 22+ (ada v26) dan Chrome (ada) |
| Pereka | UI UX Pro Max | 80 gaya, 194 palet, 74 pasangan fon | `npx skills add nextlevelbuilder/ui-ux-pro-max-skill` |
| Pereka | Superdesign | Tukar halaman generik jadi berselera | `npx skills add superdesigndev/superdesign-skill` |
| Animator | genjutsu | `cast` (satu benda bergerak), `paint` (satu rupa penuh), `bunshin` (satu site, pasukan agent). Terangkan apa bergerak dan kenapa, tunggu lulus sebelum kod | `npx skills add https://genjutsu.athevon.dev -g` |
| Animator | GSAP skills (rasmi greensock) | Teks muncul ikut scroll, seksyen pegun (pin) | `npx skills add greensock/gsap-skills` |
| Animator | Emil Kowalski skills | Gerak kecil yang licin, dan bila TAK perlu animasi | `npx skills add emilkowalski/skills` |
| Animator | Three.js skills (cloudai-x) | 3D sebenar, objek ikut tetikus | `npx skills add cloudai-x/threejs-skills` |
| Penyemak | unslop-anything | Skor /24, senarai tanda AI, baiki, before/after; halaman sihat dibiar | `npx unslop-anything` |
| Penyemak | Impeccable (pbakaus) | 68 corak rupa AI; terima arahan satu perkataan ("bolder", "quieter") | `npx skills add pbakaus/impeccable` |

Contoh prompt dari artikel: "Use genjutsu cast: make the pricing cards feel physical on hover. Tell me what will move and why before you write code." / "/unslop-anything review my site" (skor sahaja) / "/unslop-anything treat the home page".

Pemasangan skill/MCP luar = muat turun kod pihak ketiga. Minta izin dulu, baca SKILL.md sebelum guna.
