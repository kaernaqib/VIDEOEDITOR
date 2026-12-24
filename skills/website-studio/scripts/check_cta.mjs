// Semak CTA dalam satu fail HTML. Guna: node check_cta.mjs <fail.html>
// Statik sahaja: tak buka link. Klik sebenar tetap perlu diuji (copy-cta.md, bahagian E).
import { readFileSync } from 'node:fs';

const file = process.argv[2];
if (!file) { console.error('Guna: node check_cta.mjs <fail.html>'); process.exit(2); }
const html = readFileSync(file, 'utf8').replace(/<!--[\s\S]*?-->/g, '');
const body = html.replace(/<(script|style)\b[\s\S]*?<\/\1>/gi, '');
const fails = [], warns = [];
const attr = (tag, n) => {
  const m = tag.match(new RegExp(`\\s${n}\\s*=\\s*(?:"([^"]*)"|'([^']*)'|([^\\s>]+))`, 'i'));
  return m ? (m[1] ?? m[2] ?? m[3]).replace(/&amp;/g, '&') : null;
};
const text = s => s.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();

const ids = new Set([...body.matchAll(/<[a-z][^>]*>/gi)].map(m => attr(m[0], 'id')).filter(Boolean));
const links = [...body.matchAll(/(<a\b[^>]*>)([\s\S]*?)<\/a>/gi)].map(m => ({
  href: attr(m[1], 'href'), cta: attr(m[1], 'data-cta'), target: attr(m[1], 'target'),
  rel: attr(m[1], 'rel') || '', label: text(m[2]) || attr(m[1], 'aria-label') || '(tiada teks)',
}));

for (const l of links) {
  const h = l.href, say = m => fails.push(`"${l.label}": ${m}`);
  if (!h || h === '#' || /^javascript:/i.test(h)) { say(`link kosong (${h})`); continue; }
  if (h.startsWith('#') && !ids.has(decodeURIComponent(h.slice(1)))) say(`${h} tak wujud dalam halaman`);
  if (/^https?:\/\/(www\.)?example\./i.test(h)) say(`link contoh (${h})`);
  if (/(wa\.me|api\.whatsapp\.com|whatsapp\.com\/send)/i.test(h)) {
    // wa.me/message/<kod> dan wa.link tiada nombor dalam URL
    if (!/wa\.me\/message\//i.test(h)) {
      const num = (h.match(/wa\.me\/([^?/#]*)/i) || h.match(/[?&]phone=([^&#]*)/i) || [])[1] || '';
      if (!/^[1-9]\d{8,14}$/.test(num)) say(`nombor WhatsApp salah format "${num}" (contoh betul: 60123456789)`);
      else if (/^60(123456789|1?0{6,})/.test(num)) say(`nombor WhatsApp contoh (${num})`);
      if (!/[?&]text=[^&]/.test(h)) warns.push(`"${l.label}": WhatsApp tiada mesej siap tulis`);
    }
  }
  if (l.target === '_blank' && !/noopener|noreferrer/.test(l.rel)) warns.push(`"${l.label}": tambah rel="noopener"`);
  if (/^(klik sini|hantar|submit|ketahui lebih lanjut|learn more|click here)$/i.test(l.label)) warns.push(`"${l.label}": teks butang terlalu umum`);
}

const main = links.filter(l => l.cta === 'utama');
const outside = main.filter(l => l.href && !l.href.startsWith('#'));
const forms = [...body.matchAll(/<form\b[^>]*>/gi)].map(m => m[0]);
if (!main.length && !forms.length) fails.push('tiada butang bertanda data-cta="utama" dan tiada borang');
if (main.length && !outside.length && !forms.length) fails.push('CTA utama tak pernah sampai ke destinasi sebenar (semua link dalam halaman)');
const base = h => h.split(/[?#]/)[0];
if (new Set(outside.map(l => base(l.href))).size > 1) warns.push('CTA utama pergi ke lebih dari satu destinasi: ' + [...new Set(outside.map(l => base(l.href)))].join(', '));
if (new Set(main.map(l => l.label.toLowerCase())).size > 1) warns.push('Teks CTA utama tak sama: ' + [...new Set(main.map(l => l.label))].join(' | '));
for (const f of forms) if (!attr(f, 'action')) warns.push('borang tiada action: sahkan JS betul-betul hantar data');

const ph = body.match(/\[(ISI|SAHKAN)[^\]]*\]/g);
if (ph) fails.push(`placeholder tertinggal: ${[...new Set(ph)].join(', ')}`);

fails.forEach(x => console.log('FAIL ', x));
warns.forEach(x => console.log('AMARAN', x));
console.log(`${links.length} link, ${main.length} CTA utama, ${forms.length} borang: ${fails.length} FAIL, ${warns.length} amaran`);
process.exit(fails.length ? 1 : 0);
