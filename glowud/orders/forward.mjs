// Forwards confirmed Glowud orders from Shopify to Dropify Gulf.
// An order is ready when it is paid, or when the COD confirmation app tagged it
// "Confirmed". Each sent order gets the tag "dropify-sent", so it is sent once.
// Dropify Gulf has no API, so the order is entered in its dashboard with Playwright.
// Selectors live in dropify.config.json. Without that file the script runs dry
// and only lists the orders it would send.
import fs from 'node:fs';

const STORE = process.env.SHOPIFY_STORE;
const TOKEN = process.env.SHOPIFY_TOKEN;
const API = `https://${STORE}/admin/api/2026-10/graphql.json`;
const CONFIG = new URL('./dropify.config.json', import.meta.url);

// Shopify SKU -> Dropify product page slugs (the Gift Set is two Dropify items).
const SKU_MAP = {
  'GW-JELLY-01': ['jellyfish-aroma-diffuser'],
  'GW-CLOUD-01': ['led-cloud-mist-aromatherapy-diffuser'],
  'GW-GALAXY-01': ['planetarium-projector-night-light'],
  'GW-QURAN-01': ['smart-quran-speaker-sq-669'],
  'GW-ZIKR-01': ['smart-zikar-digital-counter'],
  'GW-SET-RAMADAN': ['smart-quran-speaker-sq-669', 'smart-zikar-digital-counter'],
};

async function gql(query, variables = {}) {
  const res = await fetch(API, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': TOKEN },
    body: JSON.stringify({ query, variables }),
  });
  const json = await res.json();
  if (json.errors) throw new Error(JSON.stringify(json.errors));
  return json.data;
}

async function readyOrders() {
  const q = `query($q: String!) { orders(first: 50, query: $q) { nodes {
    id name tags displayFinancialStatus note
    totalOutstandingSet { shopMoney { amount } }
    shippingAddress { name phone address1 address2 city province zip }
    customer { phone }
    lineItems(first: 20) { nodes { sku quantity title } } } } }`;
  const base = 'status:open fulfillment_status:unfulfilled -tag:dropify-sent';
  const confirmed = await gql(q, { q: `${base} tag:Confirmed` });
  const paid = await gql(q, { q: `${base} financial_status:paid` });
  const all = [...confirmed.orders.nodes, ...paid.orders.nodes];
  return [...new Map(all.map((o) => [o.id, o])).values()];
}

function toDropify(order) {
  const a = order.shippingAddress ?? {};
  const items = order.lineItems.nodes.flatMap((li) =>
    (SKU_MAP[li.sku] ?? []).map((slug) => ({ slug, quantity: li.quantity })),
  );
  return {
    ref: order.name,
    name: a.name,
    phone: a.phone || order.customer?.phone,
    address: [a.address1, a.address2].filter(Boolean).join(', '),
    city: a.city,
    emirate: a.province,
    codAmount: Number(order.totalOutstandingSet.shopMoney.amount),
    items,
  };
}

async function submit(orders, cfg) {
  const { chromium } = await import('playwright');
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto(cfg.loginUrl);
  await page.fill(cfg.selectors.email, process.env.DROPIFY_EMAIL);
  await page.fill(cfg.selectors.password, process.env.DROPIFY_PASSWORD);
  await Promise.all([page.waitForLoadState('networkidle'), page.click(cfg.selectors.loginButton)]);
  const done = [];
  for (const o of orders) {
    for (const item of o.items) {
      await page.goto(cfg.submitUrl.replace('{slug}', item.slug));
      const s = cfg.selectors;
      await page.fill(s.customerName, o.name ?? '');
      await page.fill(s.phone, o.phone ?? '');
      await page.fill(s.address, `${o.address}, ${o.city ?? ''}`);
      if (s.emirate) await page.selectOption(s.emirate, { label: o.emirate ?? 'Dubai' }).catch(() => {});
      if (s.quantity) await page.fill(s.quantity, String(item.quantity));
      // Collect the full COD amount on the first Dropify order of a Gift Set, 0 on the rest.
      const amount = item === o.items[0] ? o.codAmount : 0;
      await page.fill(s.codAmount, String(amount));
      if (s.note) await page.fill(s.note, `Glowud ${o.ref}`);
      await page.click(s.submitButton);
      await page.waitForSelector(s.successMessage, { timeout: 20000 });
    }
    done.push(o.ref);
  }
  await browser.close();
  return done;
}

async function tagSent(order) {
  await gql(
    `mutation($id: ID!) { tagsAdd(id: $id, tags: ["dropify-sent"]) { userErrors { message } } }`,
    { id: order.id },
  );
}

const orders = await readyOrders();
console.log(`${orders.length} order(s) ready`);
if (!fs.existsSync(CONFIG)) {
  for (const o of orders) console.log('DRY RUN', JSON.stringify(toDropify(o)));
  process.exit(0);
}
const cfg = JSON.parse(fs.readFileSync(CONFIG, 'utf8'));
const mapped = orders.map((o) => ({ src: o, ...toDropify(o) }));
const sent = await submit(mapped, cfg);
for (const m of mapped) if (sent.includes(m.ref)) await tagSent(m.src);
console.log('sent', sent.join(', ') || 'none');
