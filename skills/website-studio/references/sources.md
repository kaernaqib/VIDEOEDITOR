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
| **Unslop** | Tak dijumpai sebagai skill design (16 Dis). Hallmark sebut "Unslop" untuk penulisan. Peraturan copy anti-slop dah ada dalam `anti-slop.md` | - | Tanya dia link sebenar |
| **MCP Kage** (DISAMBUNG 16 Dis, user scope dalam `~/.claude.json`; tool `mcp__kage__*` muncul dalam chat baru) | PERCUMA, tiada akaun/key. Tool: `design_brief` ("site macam Linear untuk klinik gigi" → prompt + screenshot design terdekat), `search_designs`, `get_design` (prompt, taksonomi, komponen, screenshot), `get_component`, `list_taxonomy`. Prompt menerangkan layout, tipografi, ruang, warna, bukan jenama/copy | Percuma | `claude mcp add --transport http kage https://kage.design/mcp` (minta izin dulu: ubah config) |
| MCP Refero | 145,000+ skrin + 12,000 user flow dengan metadata UX | Perlu langganan Pro | Kalau dia langgan. Ada juga **Refero Skill** percuma (metodologi: kaji rujukan dulu, kemudian reka): `npx skills add https://github.com/referodesign/refero_skill` |
| MCP scrolltide / motionsites | Prompt template sinematik | Berbayar ($299 / "Go Unlimited") | Hanya kalau dia beli |

Pemasangan skill/MCP luar = muat turun kod pihak ketiga. Minta izin dulu, baca SKILL.md sebelum guna.
