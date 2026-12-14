// One-off: places one Dropify Buy Now order for a noon relay.
// The recipient details are committed only as AES-GCM ciphertext. The key comes
// from a repository secret, so the public logs and files never show them.
import { createHmac, createDecipheriv, publicEncrypt, constants } from 'node:crypto';
import { readFileSync, existsSync } from 'node:fs';

const DROPIFY = 'https://dropifygulf.com';
const DIR = 'glowud/oneoff';
const pwd = (process.env.DROPIFY_PASSWORD ?? '').replace(/[\r\n]+$/, '').trim();
const key = createHmac('sha256', pwd).update('glowud-relay-v1').digest();

if (!existsSync(`${DIR}/relay.enc`)) {
  // Stage 1: give the key only to the holder of the private key.
  const enc = publicEncrypt(
    { key: readFileSync(`${DIR}/pub.pem`), padding: constants.RSA_PKCS1_OAEP_PADDING, oaepHash: 'sha256' },
    key,
  );
  console.log('KEY:' + enc.toString('base64'));
  process.exit(0);
}

const [iv, tag, data] = readFileSync(`${DIR}/relay.enc`, 'utf8').trim().split('.').map((s) => Buffer.from(s, 'base64'));
const d = createDecipheriv('aes-256-gcm', key, iv);
d.setAuthTag(tag);
const r = JSON.parse(Buffer.concat([d.update(data), d.final()]).toString('utf8'));

const jar = new Map();
const cookie = () => [...jar].map(([k, v]) => `${k}=${v}`).join('; ');
async function get(path, init = {}) {
  const res = await fetch(DROPIFY + path, {
    ...init,
    redirect: 'manual',
    headers: {
      'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36',
      Cookie: cookie(),
      ...(init.headers ?? {}),
    },
  });
  for (const c of res.headers.getSetCookie?.() ?? []) {
    const p = c.split(';')[0];
    const i = p.indexOf('=');
    jar.set(p.slice(0, i).trim(), p.slice(i + 1));
  }
  const loc = res.headers.get('location');
  if (res.status >= 300 && res.status < 400 && loc) {
    const n = new URL(loc, DROPIFY);
    if (n.origin === DROPIFY) return get(n.pathname + n.search);
  }
  return res;
}

const page = await (await get('/seller-login/')).text();
const nonce = page.match(/name="dropify_login_nonce"\s+value="([^"]+)"/)?.[1] ?? '';
await get('/seller-login/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/x-www-form-urlencoded', Referer: `${DROPIFY}/seller-login/` },
  body: new URLSearchParams({
    dropify_login_nonce: nonce,
    _wp_http_referer: '/seller-login/',
    log: (process.env.DROPIFY_EMAIL ?? '').trim(),
    pwd,
    rememberme: 'forever',
    dropify_login_seller: '',
  }),
});
if (![...jar.keys()].some((k) => k.startsWith('wordpress_logged_in'))) throw new Error('Sign-in failed.');
console.log('Signed in.');

const html = await (await get(`/product/${r.slug}/`)).text();
const m = html.match(/dropifyBuyNow\s*=\s*(\{.*?\});/s);
if (!m) throw new Error('Buy Now settings not found.');
const cfg = JSON.parse(m[1]);
const res = await fetch(cfg.ajaxUrl || `${DROPIFY}/wp-admin/admin-ajax.php`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/x-www-form-urlencoded', Cookie: cookie() },
  body: new URLSearchParams({
    action: 'dropify_buy_now_create',
    nonce: cfg.nonce,
    product_id: String(r.product_id),
    country_code: 'AE',
    recipient_name: r.name,
    recipient_phone: r.phone,
    recipient_city: r.city,
    recipient_province: r.province,
    recipient_address: r.address,
    recipient_email: r.email,
    notes: r.notes,
    selling_price: r.price,
    quantity: '1',
  }),
});
const json = await res.json().catch(() => null);
if (!json?.success) {
  const why = String(json?.data?.message ?? res.status).replace(/\+?\d[\d\s]{6,}/g, '#').slice(0, 160);
  throw new Error('Order not placed: ' + why);
}
console.log('ORDER: ' + (String(json.data?.message ?? '').match(/DFY-\d+/)?.[0] ?? 'placed, ref not shown'));
