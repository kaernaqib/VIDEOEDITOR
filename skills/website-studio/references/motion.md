# Motion

Prinsip: motion untuk bercerita dan bagi maklum balas, bukan hiasan. Satu signature move setiap halaman, selebihnya tenang.

## Stack
- **Fail tunggal / Artifact:** CSS + IntersectionObserver. Kalau perlu scroll sinematik: GSAP + ScrollTrigger + Lenis dari CDN (jsdelivr).
- **React (Next.js / Vite):** Motion (framer-motion) untuk komponen, GSAP untuk scroll panjang, Lenis untuk smooth scroll, Three.js / OGL untuk shader.
- Komponen animasi siap: 21st.dev (skill `21st:21st-ui`), originkit.dev (400+ komponen animasi percuma, React).

## Resipi
1. **Reveal naik** (default): `opacity 0 → 1`, `translateY(16px) → 0`, 700ms `--ease-out`, stagger 60ms. Sekali sahaja.
2. **Headline per perkataan:** pecah perkataan ke `<span>`, setiap satu naik dari bawah garis (mask `overflow:hidden`). Untuk hero sahaja.
3. **Blur ke tajam:** `filter: blur(12px) → 0` + opacity. Sesuai arah Sinematik / Editorial (sama dengan gaya cinematic-text reel).
4. **Teks besar ikut scroll:** ScrollTrigger `scrub`, perkataan bertukar opacity 0.15 → 1 ikut scroll.
5. **Sticky storytelling:** seksyen `position: sticky`, visual bertukar ikut langkah.
6. **Marquee:** logo/teks bergerak perlahan, berhenti bila hover, mati bila reduced-motion.
7. **Kiraan angka:** angka sebenar naik dari 0 bila masuk skrin, 1.2s.
8. **Hover magnet / tilt:** hanya pada CTA utama atau kad, desktop sahaja (`@media (hover:hover)`).
9. **Shader latar:** gradient mesh / noise bergerak perlahan (WebGL). Pause bila tab tak aktif, fallback gambar statik.

## Gaya teks animasi (aimotions.art)
aimotions.art ada 195 gaya animasi teks dengan prompt percuma ("Prompts are free to use in your own projects"). Kategori: Reactive, Ink & Hand-drawn, Paper & Craft, Retro Computing, Analog Video & Glitch, Print & Design Movements, Kinetic Typography, Materials & 3D, Generative, Light & Shaders, Film Titles, Sci-fi UI.
Cara guna: buka halaman gaya dalam browser pane, baca prompt, sesuaikan dengan token brand (fon, warna), guna pada SATU headline sahaja. Contoh "Kawaii Pastel": huruf bulat tebal, setiap huruf gradient pastel sendiri, outline putih tebal + tepi gelap bawah, pop masuk macam jeli, goyang sikit, keluar jadi kilauan.

## Larangan
- Animasi `width`, `height`, `top`, `left`, `margin`.
- Parallax pada setiap gambar.
- Kursor custom yang ganti kursor biasa.
- Loader skrin penuh lebih 1 saat.
- Scroll-jacking yang ubah kelajuan scroll pengguna secara melampau (Lenis `lerp` 0.08-0.12 OK).

## Wajib
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; scroll-behavior: auto !important; }
}
```
