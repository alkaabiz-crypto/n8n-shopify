// Sends new Glowud cash-on-delivery orders from Shopify to Dropify Gulf.
// Dropify has no public API. The script signs in to the Dropify seller
// account and calls the same request that its "Buy Now" form sends.
// Each sent order gets the tags "dropify-sent" and the Dropify order number.
// Logs show only order numbers, because the repository is public.
//
// Modes:
//   node forward.mjs          send the ready orders
//   node forward.mjs --dry    show what would be sent, send nothing
//   node forward.mjs --probe  check that Dropify answers (no secrets needed)

const DROPIFY = 'https://dropifygulf.com';
const STORE = process.env.SHOPIFY_STORE || 'glowud.myshopify.com';
const API = `https://${STORE}/admin/api/2026-10/graphql.json`;
const START_DATE = '2026-12-04'; // orders before this date were handled by hand

// Shopify product handle -> Dropify items. Cost = Dropify product cost in AED.
const DELIVERY = 20;
const ITEMS = {
  jelly: { id: 3971, slug: 'jellyfish-aroma-diffuser', cost: 73 },
  cloud: { id: 2421, slug: 'led-cloud-mist-aromatherapy-diffuser', cost: 49 },
  galaxy: { id: 2692, slug: 'planetarium-projector-night-light', cost: 72 },
  quran: { id: 2564, slug: 'smart-quran-speaker-sq-669', cost: 57 },
  zikr: { id: 2608, slug: 'smart-zikar-digital-counter', cost: 39 },
  bakhoor: { id: 4164, cost: 23 },
  vase: { id: 4585, cost: 37 },
  starcar: { id: 4220, cost: 54 },
  tasbeeh: { id: 2672, cost: 16 },
  massager: { id: 4755, cost: 52 },
  styler: { id: 4651, cost: 36 }, curler: { id: 4522, cost: 50 }, charger: { id: 2987, cost: 87 },
  fm: { id: 4518, cost: 14 }, hepu: { id: 4193, cost: 33 },
  matrix: { id: 4137, cost: 87 }, doorlamp: { id: 4092, cost: 14 },
  fireplace: { id: 3966, cost: 40 }, band: { id: 3879, cost: 72 }, magholder: { id: 2947, cost: 31 },
  cable240: { id: 2897, cost: 25 }, autoeject: { id: 2889, cost: 40 }, droneh31: { id: 2614, cost: 127 }, earbuds: { id: 2595, cost: 45 },
  starlight: { id: 2554, cost: 14 }, powerbank: { id: 2518, cost: 49 }, carfridge: { id: 2462, cost: 67 }, sunshade: { id: 2456, cost: 24 },
  retractcharger: { id: 2432, cost: 33 }, kettle: { id: 4207, cost: 104 }, carbed: { id: 4172, cost: 60 }, rayhong: { id: 4213, cost: 16 },
  seatorg: { id: 4099, cost: 15 }, heliperfume: { id: 2450, cost: 21 },
  sleepcat: { id: 4338, cost: 22 }, glowbear: { id: 4310, cost: 47 },
  camplight: { id: 4563, cost: 45 }, shoedryer: { id: 2710, cost: 30 }, threading: { id: 2776, cost: 37 },
};
// Zambeel ships these itself: its Shopify app reads the order by SKU.
const ZAMBEEL = new Set([
  'electric-foot-callus-remover', 'rolling-knife-sharpener', 'spray-air-cushion-comb',
  'self-heating-waist-belt', 'head-up-display-speedometer', 'speedometer-display-headphones',
  'mini-thumb-camera', 'tulip-flower-lamp', 'wall-climbing-rc-car',
]);
// Temu UAE local stock: Claude orders these by hand (Temu ships to Glowud,
// then a courier collects the cash), so the sender only tags them.
const TEMU = new Set(['mini-pocket-vlog-camera', 'screen-remote-drone']);
const PRODUCTS = {
  'jellyfish-aroma-diffuser': ['jelly'],
  'cloud-mist-car-diffuser': ['cloud'],
  'galaxy-planetarium-projector': ['galaxy'],
  'smart-quran-speaker': ['quran'],
  'smart-zikr-ring': ['zikr'],
  'ramadan-home-set': ['quran', 'zikr'],
  'car-bakhoor-burner': ['bakhoor'],
  'flower-vase-humidifier': ['vase'],
  'starry-sky-car-diffuser': ['starcar'],
  'digital-tasbeeh-beads': ['tasbeeh'],
  'heated-neck-back-massager': ['massager'],
  'car-scent-set': ['starcar', 'bakhoor'],
  'parents-gift-set': ['massager', 'tasbeeh'],
  '5-in-1-hot-air-styler': ['styler'], 'automatic-curling-wand': ['curler'], 'magnetic-charging-station': ['charger'],
  'bluetooth-car-fm-transmitter': ['fm'], 'hepu-vacuum-suction-phone-holder': ['hepu'],
  'led-matrix-panel': ['matrix'], 'car-door-welcome-light': ['doorlamp'],
  'portable-fireplace-heater': ['fireplace'], 'smart-bracelet-fitness-tracker': ['band'], 'foldable-magnetic-car-phone-holder': ['magholder'],
  '240w-4-in-1-charging-cable': ['cable240'], 'usb-c-auto-eject-charging-adapter': ['autoeject'], 'h31-drone-lcd-screen': ['droneh31'],
  'wireless-earbuds-touch-screen': ['earbuds'], 'car-roof-star-light': ['starlight'], 'airmez-30000mah-power-bank': ['powerbank'],
  'car-fridge-7-5l': ['carfridge'], 'foldable-windshield-sunshade': ['sunshade'], 'retractable-car-charger': ['retractcharger'],
  'car-electric-kettle': ['kettle'], 'car-bed-air-mattress': ['carbed'], 'rayhong-car-scratch-remover': ['rayhong'],
  'car-seat-back-organizer': ['seatorg'], 'solar-helicopter-car-perfume': ['heliperfume'],
  'sleeping-cat-plush': ['sleepcat'], 'heartbeat-glow-bear': ['glowbear'],
  'camping-telescopic-light': ['camplight'], 'electric-shoe-dryer': ['shoedryer'],
  'electric-threading-hair-remover': ['threading'],
};

const args = new Set(process.argv.slice(2));

// ---------------------------------------------------------------- cookies
const jar = new Map();
function keepCookies(res) {
  for (const c of res.headers.getSetCookie?.() ?? []) {
    const [pair] = c.split(';');
    const i = pair.indexOf('=');
    jar.set(pair.slice(0, i).trim(), pair.slice(i + 1));
  }
}
const cookieHeader = () => [...jar].map(([k, v]) => `${k}=${v}`).join('; ');

async function dropifyFetch(path, init = {}) {
  const res = await fetch(DROPIFY + path, {
    ...init,
    redirect: 'manual',
    headers: {
      'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36',
      Cookie: cookieHeader(),
      ...(init.headers ?? {}),
    },
  });
  keepCookies(res);
  if (res.status >= 300 && res.status < 400 && res.headers.get('location')) {
    const next = new URL(res.headers.get('location'), DROPIFY);
    if (next.origin === DROPIFY) return dropifyFetch(next.pathname + next.search);
  }
  return res;
}

// Sign in through the seller login form, the same way the website does.
async function dropifyLogin() {
  const page = await (await dropifyFetch('/seller-login/')).text();
  const nonce = page.match(/name="dropify_login_nonce"\s+value="([^"]+)"/)?.[1] ?? '';
  const body = new URLSearchParams({
    dropify_login_nonce: nonce,
    _wp_http_referer: '/seller-login/',
    log: (process.env.DROPIFY_EMAIL ?? '').trim(),
    pwd: (process.env.DROPIFY_PASSWORD ?? '').replace(/[\r\n]+$/, '').trim(),
    rememberme: 'forever',
    dropify_login_seller: '',
  });
  const res = await dropifyFetch('/seller-login/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded', Referer: `${DROPIFY}/seller-login/` },
    body,
  });
  if (![...jar.keys()].some((k) => k.startsWith('wordpress_logged_in'))) {
    const html = await res.text();
    const hint = html.match(/(incorrect|invalid|not registered|wrong|error)[^<]{0,80}/i)?.[0] ?? 'no message';
    const raw = process.env.DROPIFY_PASSWORD ?? '';
    // Hints only, never the values: the logs are public.
    const notes = `email looks valid: ${/^\S+@\S+\.\S+$/.test(body.get('log'))}, spaces removed from password: ${raw !== body.get('pwd')}`;
    throw new Error(`Dropify sign-in failed (form nonce found: ${Boolean(nonce)}, ${notes}, page says: ${hint.trim()}).`);
  }
}

// The Buy Now form reads its settings from window.dropifyBuyNow on a product page.
async function buyNowConfig() {
  const html = await (await dropifyFetch(`/product/${ITEMS.jelly.slug}/`)).text();
  const m = html.match(/dropifyBuyNow\s*=\s*(\{.*?\});/s);
  if (!m) throw new Error('Dropify page changed: Buy Now settings not found.');
  const cfg = JSON.parse(m[1]);
  return { ajaxUrl: cfg.ajaxUrl || `${DROPIFY}/wp-admin/admin-ajax.php`, nonce: cfg.nonce };
}

async function createDropifyOrder(cfg, o, part) {
  const body = new URLSearchParams({
    action: 'dropify_buy_now_create',
    nonce: cfg.nonce,
    product_id: String(part.item.id),
    country_code: 'AE',
    recipient_name: o.name,
    recipient_phone: o.phone,
    recipient_city: o.city,
    recipient_province: o.emirate,
    recipient_address: o.address,
    recipient_email: o.email,
    notes: `Glowud ${o.ref}${o.note ? ` - ${o.note}` : ''}`.slice(0, 250),
    selling_price: part.price.toFixed(2),
    quantity: String(part.quantity),
  });
  const res = await fetch(cfg.ajaxUrl, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded', Cookie: cookieHeader() },
    body,
  });
  const json = await res.json().catch(() => null);
  if (!json?.success) throw new Error(json?.data?.message || `Dropify answered ${res.status}`);
  return json.data?.message?.match(/DFY-\d+/)?.[0] ?? 'DFY-?';
}

// ---------------------------------------------------------------- Shopify
// The Dev Dashboard app gives a client ID and secret. They are exchanged for a
// short-lived Admin API token on each run (client credentials grant).
let shopifyToken = process.env.SHOPIFY_TOKEN;
async function token() {
  if (shopifyToken) return shopifyToken;
  const res = await fetch(`https://${STORE}/admin/oauth/access_token`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
      grant_type: 'client_credentials',
      client_id: process.env.SHOPIFY_CLIENT_ID ?? '',
      client_secret: process.env.SHOPIFY_CLIENT_SECRET ?? '',
    }),
  });
  const json = await res.json().catch(() => ({}));
  if (!json.access_token) throw new Error(`Shopify sign-in failed (${res.status}). Check the client ID and secret.`);
  shopifyToken = json.access_token;
  return shopifyToken;
}

async function gql(query, variables = {}) {
  const res = await fetch(API, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': await token() },
    body: JSON.stringify({ query, variables }),
  });
  const json = await res.json();
  if (json.errors) throw new Error(`Shopify: ${JSON.stringify(json.errors).slice(0, 300)}`);
  return json.data;
}

async function readyOrders() {
  const q = `query($q: String!) { orders(first: 50, query: $q, sortKey: CREATED_AT) { nodes {
    id name note email paymentGatewayNames cancelledAt
    totalOutstandingSet { shopMoney { amount } }
    shippingAddress { name phone address1 address2 city province }
    customer { phone }
    lineItems(first: 20) { nodes { quantity product { handle } } } } } }`;
  const search = `status:open fulfillment_status:unfulfilled -tag:dropify-sent -tag:dropify-skip created_at:>=${START_DATE}`;
  return (await gql(q, { q: search })).orders.nodes.filter((o) => !o.cancelledAt);
}

// Split one Shopify order into Dropify orders, so that the courier collects
// exactly what the customer owes. Extra Dropify orders get their break-even
// price, and the first one gets the rest.
export function toDropify(order) {
  const a = order.shippingAddress ?? {};
  const parts = [];
  for (const li of order.lineItems.nodes) {
    for (const key of PRODUCTS[li.product?.handle] ?? []) {
      const found = parts.find((p) => p.key === key);
      if (found) found.quantity += li.quantity;
      else parts.push({ key, item: ITEMS[key], quantity: li.quantity });
    }
  }
  const total = Number(order.totalOutstandingSet.shopMoney.amount);
  let rest = total;
  for (const p of parts.slice(1)) {
    p.price = p.item.cost + DELIVERY / p.quantity;
    rest -= p.price * p.quantity;
  }
  if (parts[0]) parts[0].price = Math.round((rest / parts[0].quantity) * 100) / 100;
  return {
    ref: order.name,
    name: a.name ?? '',
    phone: a.phone || order.customer?.phone || '',
    email: order.email ?? '',
    address: [a.address1, a.address2].filter(Boolean).join(', '),
    city: a.city ?? '',
    emirate: a.province ?? '',
    note: (order.note ?? '').replace(/\s+/g, ' '),
    cod: order.paymentGatewayNames.some((g) => /cash on delivery|cod/i.test(g)),
    total,
    parts,
    zambeel: order.lineItems.nodes.filter((li) => ZAMBEEL.has(li.product?.handle)).length,
    temu: order.lineItems.nodes.filter((li) => TEMU.has(li.product?.handle)).length,
    unknown: order.lineItems.nodes.filter(
      (li) => !PRODUCTS[li.product?.handle] && !ZAMBEEL.has(li.product?.handle) && !TEMU.has(li.product?.handle),
    ).length,
  };
}

async function addTags(id, tags) {
  const d = await gql(
    `mutation($id: ID!, $tags: [String!]!) { tagsAdd(id: $id, tags: $tags) { userErrors { message } } }`,
    { id, tags },
  );
  const err = d.tagsAdd.userErrors[0];
  if (err) throw new Error(`Shopify tag: ${err.message}`);
}

// ---------------------------------------------------------------- main
if (args.has('--probe')) {
  const res = await dropifyFetch(`/product/${ITEMS.jelly.slug}/`);
  const html = await res.text();
  console.log(`Dropify status ${res.status}, product page found: ${html.includes('data-product-id')}`);
  if (process.env.DROPIFY_PASSWORD) {
    await dropifyLogin();
    const cfg = await buyNowConfig();
    console.log(`Dropify sign-in OK, order form ready: ${Boolean(cfg.nonce)}`);
  }
  if (process.env.SHOPIFY_CLIENT_SECRET) {
    await token();
    console.log('Shopify sign-in OK');
  }
  process.exit(res.ok ? 0 : 1);
}

const orders = (await readyOrders()).map((o) => ({ id: o.id, ...toDropify(o) }));
console.log(`${orders.length} order(s) to send`);
if (args.has('--dry')) {
  for (const o of orders) {
    const lines = o.parts.map((p) => `${p.key} x${p.quantity} @ ${p.price}`).join(' + ');
    console.log(`${o.ref}: cod=${o.cod} total=${o.total} -> ${lines}`);
  }
  process.exit(0);
}
if (!orders.length) process.exit(0);

await dropifyLogin();
const cfg = await buyNowConfig();
let failed = 0;
for (const o of orders) {
  try {
    if (o.zambeel && !o.parts.length && !o.unknown) {
      await addTags(o.id, ['dropify-skip', 'zambeel']);
      console.log(`${o.ref} is a Zambeel order: Zambeel ships it`);
      continue;
    }
    if (o.temu && !o.parts.length && !o.zambeel && !o.unknown) {
      await addTags(o.id, ['dropify-skip', 'temu']);
      console.log(`${o.ref} is a Temu order: order it by hand`);
      continue;
    }
    if (o.zambeel) throw new Error('mixes Zambeel and Dropify items, send the Dropify part by hand');
    if (o.temu) throw new Error('mixes Temu and Dropify items, send the Dropify part by hand');
    if (!o.cod) throw new Error('not a cash on delivery order, send it by hand');
    if (o.unknown || !o.parts.length) throw new Error('has a product that is not on Dropify');
    if (!o.phone || !o.address) throw new Error('missing phone or address');
    const numbers = [];
    for (const part of o.parts) numbers.push(await createDropifyOrder(cfg, o, part));
    await addTags(o.id, ['dropify-sent', ...numbers]);
    console.log(`${o.ref} sent as ${numbers.join(', ')}`);
  } catch (e) {
    failed++;
    await addTags(o.id, ['dropify-skip', 'dropify-error']).catch(() => {});
    console.log(`${o.ref} NOT sent: ${e.message}`);
  }
}
if (failed) {
  console.log(`${failed} order(s) need you: send them by hand, then remove the tag dropify-error.`);
  process.exit(1);
}
