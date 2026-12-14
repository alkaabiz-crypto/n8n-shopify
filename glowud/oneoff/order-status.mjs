// Reads the status of one Dropify order from the seller dashboard.
// Logs show only status words and dates, because the repository is public.
const DROPIFY = 'https://dropifygulf.com';
const REF = process.env.ORDER_REF || 'DFY-5604';
const jar = new Map();
function keep(res) {
  for (const c of res.headers.getSetCookie?.() ?? []) {
    const p = c.split(';')[0];
    const i = p.indexOf('=');
    jar.set(p.slice(0, i).trim(), p.slice(i + 1));
  }
}
async function get(path, init = {}) {
  const res = await fetch(DROPIFY + path, {
    ...init,
    redirect: 'manual',
    headers: {
      'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36',
      Cookie: [...jar].map(([k, v]) => `${k}=${v}`).join('; '),
      ...(init.headers ?? {}),
    },
  });
  keep(res);
  const loc = res.headers.get('location');
  if (res.status >= 300 && res.status < 400 && loc) {
    const n = new URL(loc, DROPIFY);
    if (n.origin === DROPIFY) return get(n.pathname + n.search);
  }
  return res;
}
const strip = (h) =>
  h.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
const WORDS =
  /\b(confirmation pending|pending|confirmed|processing|packed|shipped|dispatched|in transit|out for delivery|delivered|cancelled|canceled|returned|on hold|failed|completed|\d{4}-\d{2}-\d{2}|[A-Z][a-z]{2,8} \d{1,2}, \d{4}|\d{1,2} [A-Z][a-z]{2} \d{4})\b/gi;

const page = await (await get('/seller-login/')).text();
const nonce = page.match(/name="dropify_login_nonce"\s+value="([^"]+)"/)?.[1] ?? '';
const lr = await get('/seller-login/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/x-www-form-urlencoded', Referer: `${DROPIFY}/seller-login/` },
  body: new URLSearchParams({
    dropify_login_nonce: nonce,
    _wp_http_referer: '/seller-login/',
    log: (process.env.DROPIFY_EMAIL ?? '').trim(),
    pwd: (process.env.DROPIFY_PASSWORD ?? '').replace(/[\r\n]+$/, '').trim(),
    rememberme: 'forever',
    dropify_login_seller: '',
  }),
});
{ const lh = strip(await lr.text()); console.log('login debug: nonce', Boolean(nonce), 'status', lr.status, 'cookies', [...jar.keys()].map((k) => k.replace(/_[0-9a-f]{20,}$/, '')).join(','), 'hint', (lh.match(/(incorrect|invalid|not registered|wrong|error|captcha|too many|locked|verify|blocked)[^.]{0,80}/i) ?? ['none'])[0]); }
console.log('signed in:', [...jar.keys()].some((k) => k.startsWith('wordpress_logged_in')));
const html = await (await get('/seller-dashboard/?tab=orders')).text();
const text = strip(html);
const i = text.indexOf(REF);
console.log('order found:', i >= 0);
if (i >= 0) {
  const end = text.indexOf('DFY-', i + REF.length);
  const seg = text.slice(i, end > i ? end : i + 700);
  console.log('row status words:', [...new Set(seg.match(WORDS) ?? [])].join(' | '));
  const before = text.slice(Math.max(0, i - 300), i);
  console.log('words just before ref:', [...new Set(before.slice(before.lastIndexOf('DFY-') + 1).match(WORDS) ?? [])].join(' | '));
  console.log('all order refs:', (text.match(/DFY-\d+/g) ?? []).join(','));
}
const link = html.match(new RegExp(`href="([^"]*${REF}[^"]*)"`))?.[1];
console.log('detail link found:', Boolean(link));
if (link) {
  const u = new URL(link, DROPIFY);
  const d = strip(await (await get(u.pathname + u.search)).text());
  console.log('detail status words:', [...new Set(d.match(WORDS) ?? [])].slice(0, 25).join(' | '));
}

// Probe: what the DFY-5604 row holds (labels and lengths only, no values).
const hi = html.indexOf(REF);
const rowStart = html.lastIndexOf('<tr', hi);
const rowEnd = html.indexOf('</tr>', hi);
const row = rowStart >= 0 && rowEnd > hi ? html.slice(rowStart, rowEnd) : html.slice(Math.max(0, hi - 1500), hi + 1500);
console.log('row tag:', rowStart >= 0, 'len', row.length);
console.log('buttons:', [...row.matchAll(/<(?:button|a)[^>]*>([^<]{0,40})</g)].map((m) => m[1].trim()).filter(Boolean).join(' | '));
console.log('data attrs:', [...new Set([...row.matchAll(/\s(data-[\w-]+)=/g)].map((m) => m[1]))].join(','));
console.log('cell sizes:', [...row.matchAll(/<td[^>]*>([\s\S]*?)<\/td>/g)].map((m) => strip(m[1]).trim().length).join(','));
const ajax = [...new Set([...html.matchAll(/action['"]?\s*[:=]\s*['"](dropify_[\w]+)['"]/g)].map((m) => m[1]))];
console.log('ajax actions on page:', ajax.join(','));
// retry 1544
// retry 1553
