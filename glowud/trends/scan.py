"""Glowud daily trend scan.

Collects demand signals for UAE buyers, matches them to UAE-stock supplier
items, and writes a shortlist of new candidates. A noon price check runs
after this step (noon blocks datacenter servers, so it runs in a browser).

Signals:
  1. Google Trends, geo AE: daily trending searches (RSS) and rising related
     queries for EN and AR seed terms.
  2. UAE competitor Shopify stores: best-selling and newest products from
     the public products.json endpoint.
  3. UAE supplier best-sellers (Zambeel UAE, Dropify Gulf).

Output: out/shortlist.json (new candidates only) and out/seen.json.
"""

import json
import math
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import socket

_gai = socket.getaddrinfo


def _gai_v4(host, *a, **kw):
    # Some supplier hosts publish IPv6 records that the runner cannot reach.
    res = _gai(host, *a, **kw)
    return [r for r in res if r[0] == socket.AF_INET] or res


socket.getaddrinfo = _gai_v4
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'out'
OUT.mkdir(parents=True, exist_ok=True)
CFG = json.loads((HERE / 'config.json').read_text())
UA = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
    '(KHTML, like Gecko) Chrome/131.0 Safari/537.36',
    'Accept-Language': 'en-AE,en;q=0.9,ar;q=0.8',
}
NOW = datetime.now(timezone.utc)
LOG = []


def log(*a):
    msg = ' '.join(str(x) for x in a)
    LOG.append(msg)
    print(msg, flush=True)


def get(url, timeout=25, tries=2, quiet=False):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - network errors are expected
            if i == tries - 1 and not quiet:
                log('fetch failed', url[:90], repr(e)[:80])
            time.sleep(30 if '429' in repr(e) else 2)
    return None


def get_json(url, **kw):
    raw = get(url, **kw)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except ValueError:
        return None


# ---------- text helpers ----------

STOP = set(CFG['stopwords'])
BLOCK = [w.lower() for w in CFG['block_words']]
BRANDS = [w.lower() for w in CFG['brand_words']]
WOW = [w.lower() for w in CFG['wow_words']]


def tokens(text):
    text = re.sub(r'<[^>]+>', ' ', text or '').lower()
    toks = re.findall(r'[a-z0-9]+|[؀-ۿ]+', text)
    toks = [t[:-1] if len(t) > 4 and t.endswith('s') and t.isascii() else t for t in toks]
    return [t for t in toks if len(t) > 2 and t not in STOP and not t.isdigit()]


def has_any(text, words):
    t = ' ' + (text or '').lower() + ' '
    return any(re.search(r'(?<![a-z0-9])' + re.escape(w) + r'(?![a-z0-9])', t) for w in words)


def allowed(title):
    """Keep wow items. Drop household/utility words, brands, drones."""
    if has_any(title, BLOCK) or has_any(title, BRANDS):
        return False
    return has_any(title, WOW)


# ---------- 1. Google Trends ----------


def trends_rss():
    raw = get('https://trends.google.com/trending/rss?geo=AE')
    out = []
    if not raw:
        return out
    ns = {'ht': 'https://trends.google.com/trending/rss'}
    for item in ET.fromstring(raw).iter('item'):
        q = item.findtext('title') or ''
        traffic = item.findtext('ht:approx_traffic', default='', namespaces=ns)
        out.append({'source': 'Google Trends AE (daily)', 'text': q, 'weight': traffic})
    log('trends rss:', len(out))
    return out


def trends_rising():
    out = []
    try:
        from pytrends.request import TrendReq
    except ImportError:
        log('pytrends missing')
        return out
    tr = TrendReq(hl='en-US', tz=-240)
    # Google rate-limits runner IPs, so rotate a few seeds each day.
    seeds = CFG['trend_seeds']
    n = CFG['trend_seeds_per_day']
    start = (NOW.toordinal() * n) % len(seeds)
    for kw in (seeds + seeds)[start:start + n]:
        try:
            tr.build_payload([kw], geo='AE', timeframe='today 1-m')
            rel = tr.related_queries().get(kw) or {}
            df = rel.get('rising')
            if df is not None:
                for row in df.head(25).to_dict('records'):
                    out.append({
                        'source': f'Google Trends AE rising ("{kw}")',
                        'text': row['query'],
                        'weight': f"+{row['value']}%",
                    })
        except Exception as e:  # noqa: BLE001 - Google rate limits often
            log('trends seed failed', kw, repr(e)[:80])
        time.sleep(CFG.get('trend_sleep', 8))
    log('trends rising:', len(out))
    return out


# ---------- 2/3. Shopify stores and suppliers ----------


def shopify_items(domain, sort=None, pages=1):
    items = []
    for page in range(1, pages + 1):
        base = f'https://{domain}/collections/all/products.json' if sort else f'https://{domain}/products.json'
        q = {'limit': 250, 'page': page}
        if sort:
            q['sort_by'] = sort
        data = get_json(base + '?' + urllib.parse.urlencode(q))
        if not data or not data.get('products'):
            break
        items += data['products']
        time.sleep(0.5)
    return items


def shopify_price(p):
    try:
        return min(float(v['price']) for v in p['variants'] if v.get('available', True))
    except (ValueError, KeyError, TypeError):
        return None


def discover_stores(cache):
    """Find UAE Shopify stores that sell wow gadgets (weekly refresh).

    StoreCensus lists Shopify stores by country and category. A store is kept
    when its catalogue looks like a gadget or gift store: enough products, a
    low average price, and many titles with wow words.
    """
    if cache.exists():
        data = json.loads(cache.read_text())
        if NOW - datetime.fromisoformat(data['date']) < timedelta(days=7):
            return data['stores']
    doms = set()
    for cat in CFG['storecensus_categories']:
        for page in range(1, 21):
            raw = get(f'https://www.storecensus.com/stores/country/united-arab-emirates/category/{cat}?page={page}', tries=1)
            if not raw:
                break
            found = set(re.findall(r'href="/stores/([a-z0-9.-]+\.[a-z]{2,})"', raw.decode('utf-8', 'ignore')))
            if not found:
                break
            doms |= found
            time.sleep(1)
    log('storecensus domains:', len(doms))
    def looks_like_gadget_store(dom):
        data = get_json(f'https://{dom}/products.json?limit=250', tries=1, timeout=12, quiet=True)
        ps = (data or {}).get('products') or []
        if len(ps) < 8:
            return None
        prices = [x for x in (shopify_price(p) for p in ps) if x]
        avg = sum(prices) / max(1, len(prices))
        wow = sum(1 for p in ps if allowed(p['title'])) / len(ps)
        ok = avg <= CFG['store_max_avg_price'] and wow >= CFG['store_min_wow_share']
        return dom if ok else None

    with ThreadPoolExecutor(16) as ex:
        keep = [d for d in ex.map(looks_like_gadget_store, sorted(doms)) if d]
    keep = sorted(set(keep) | set(CFG['competitor_stores']))
    if keep:
        cache.write_text(json.dumps({'date': NOW.isoformat(), 'stores': keep}, indent=0))
    log('competitor stores:', len(keep))
    return keep


def competitor_signals(stores):
    out = []
    since = NOW - timedelta(days=CFG['new_days'])
    for dom in stores:
        best = shopify_items(dom, sort='best-selling')[: CFG['top_n']]
        for rank, p in enumerate(best, 1):
            out.append({'source': f'{dom} best-seller #{rank}', 'text': p['title'],
                        'store_price': shopify_price(p)})
        for p in shopify_items(dom):
            try:
                created = datetime.fromisoformat(p['created_at'])
            except (KeyError, ValueError):
                continue
            if created >= since:
                out.append({'source': f'{dom} new item', 'text': p['title'],
                            'store_price': shopify_price(p)})
        log('store', dom, len(out))
    return out


def supplier_index():
    """UAE-stock supplier items: title, cost (AED incl. delivery), photo, link."""
    items = []
    z = CFG['zambeel']
    for page in range(1, z['max_pages'] + 1):
        data = get_json(f"https://{z['domain']}/products.json?limit=250&page={page}", tries=4)
        if not data or not data.get('products'):
            break
        for p in data['products']:
            tags = [t.lower() for t in (p.get('tags') or [])]
            if 'uae' not in tags or p.get('vendor') in z['skip_vendors']:
                continue
            price = shopify_price(p)
            if not price:
                continue
            items.append({
                'supplier': 'Zambeel (UAE stock)', 'title': p['title'],
                'cost': round(price + z['delivery_aed'], 2),
                'photo': (p.get('images') or [{}])[0].get('src'),
                'url': f"https://{z['domain']}/products/{p['handle']}",
                'delivery_days': z['delivery_days'],
            })
        time.sleep(1.0)
    log('zambeel uae items:', len(items))
    d = CFG['dropify']
    n0 = len(items)
    for page in range(1, d['max_pages'] + 1):
        data = get_json(f"https://{d['domain']}/wp-json/wc/store/v1/products?per_page=100&page={page}")
        if not data:
            break
        for p in data:
            try:
                price = int(p['prices']['price']) / (10 ** p['prices']['currency_minor_unit'])
            except (KeyError, ValueError, TypeError):
                continue
            if not price or not p.get('is_in_stock', True):
                continue
            items.append({
                'supplier': 'Dropify Gulf', 'title': re.sub('&amp;', '&', p['name']),
                'cost': round(price + d['delivery_aed'], 2),
                'photo': (p.get('images') or [{}])[0].get('src'),
                'url': p.get('permalink'),
                'delivery_days': d['delivery_days'],
            })
        time.sleep(0.4)
    log('dropify items:', len(items) - n0)
    return items


def supplier_bestsellers(index):
    """Supplier best-seller ranks are demand signals too."""
    out = []
    z = CFG['zambeel']
    for rank, p in enumerate(shopify_items(z['domain'], sort='best-selling')[: CFG['top_n'] * 2], 1):
        tags = [t.lower() for t in (p.get('tags') or [])]
        if 'uae' in tags:
            out.append({'source': f'Zambeel best-seller #{rank}', 'text': p['title']})
    d = CFG['dropify']
    data = get_json(f"https://{d['domain']}/wp-json/wc/store/v1/products?per_page=50&orderby=popularity") or []
    for rank, p in enumerate(data, 1):
        out.append({'source': f'Dropify best-seller #{rank}', 'text': p.get('name', '')})
    log('supplier best-sellers:', len(out))
    return out


# ---------- matching ----------


class Matcher:
    """TF-IDF match of a signal text to supplier titles.

    Common words (car, led, light, smart) carry little weight, so a match
    needs shared specific words.
    """

    def __init__(self, index):
        self.index = index
        self.toks = [set(tokens(it['title'])) for it in index]
        df = {}
        for ts in self.toks:
            for t in ts:
                df[t] = df.get(t, 0) + 1
        n = max(1, len(index))
        self.idf = {t: math.log(n / c) for t, c in df.items()}
        self.norm = [math.sqrt(sum(self.idf[t] ** 2 for t in ts)) or 1 for ts in self.toks]
        self.by_tok = {}
        for i, ts in enumerate(self.toks):
            for t in ts:
                self.by_tok.setdefault(t, []).append(i)

    def match(self, text):
        st = {t for t in tokens(text) if t in self.idf}
        if not st:
            return None
        snorm = math.sqrt(sum(self.idf[t] ** 2 for t in st)) or 1
        cand = {i for t in st for i in self.by_tok.get(t, [])}
        best, best_s = None, 0.0
        for i in cand:
            common = st & self.toks[i]
            if len(common) < 2:
                continue
            s = sum(self.idf[t] ** 2 for t in common) / (snorm * self.norm[i])
            if s > best_s:
                best, best_s = i, s
        if best is None or best_s < CFG['min_match']:
            return None
        return self.index[best], round(best_s, 2)


def origin(source):
    """Group signals by where they came from (one store counts once)."""
    return source.split(' best-seller')[0].split(' new item')[0].split(' rising')[0]


def main():
    seen_path = OUT / 'seen.json'
    seen = json.loads(seen_path.read_text()) if seen_path.exists() else {}
    index = supplier_index()
    index = [it for it in index if allowed(it['title'])]
    lo, hi = CFG['cost_range']
    index = [it for it in index if lo <= it['cost'] <= hi]
    log('allowed supplier items:', len(index))
    matcher = Matcher(index)

    stores = discover_stores(OUT / 'stores.json')
    signals = trends_rss() + trends_rising() + competitor_signals(stores) + supplier_bestsellers(index)
    cands = {}
    for sig in signals:
        if has_any(sig['text'], BRANDS) or has_any(sig['text'], BLOCK):
            continue
        m = matcher.match(sig['text'])
        if not m:
            continue
        it, score = m
        c = cands.setdefault(it['url'], dict(it, signals=[], score=0.0))
        c['signals'].append(dict({k: v for k, v in sig.items() if v is not None}, match=score))
        c['score'] += score
    fee = CFG['noon_fee']
    rows = []
    for key, c in cands.items():
        if key in seen:
            continue
        # Lowest noon price that still leaves the target profit after fees.
        c['min_noon_price'] = math.ceil((c['cost'] + CFG['min_profit']) / (1 - fee))
        c['signal_count'] = len({origin(x['source']) for x in c['signals']})
        rows.append(c)
    # Need demand from at least two separate places (stores, Trends, suppliers).
    rows = [r for r in rows if r['signal_count'] >= CFG['min_sources']]
    rows.sort(key=lambda r: (-r['signal_count'], -r['score']))
    rows = rows[: CFG['max_candidates']]
    for r in rows:
        seen[r['url']] = NOW.date().isoformat()
        r['found'] = NOW.date().isoformat()
    # Keep unchecked candidates for a week, so a missed noon check is not lost.
    # The noon check writes checked.json on the data branch.
    checked_path = OUT / 'checked.json'
    checked = json.loads(checked_path.read_text()) if checked_path.exists() else {}
    old_path = OUT / 'shortlist.json'
    old = json.loads(old_path.read_text()).get('candidates', []) if old_path.exists() else []
    cutoff = (NOW - timedelta(days=7)).date().isoformat()
    keep = [c for c in old if c.get('found', '') >= cutoff and c['url'] not in checked
            and c['url'] not in {r['url'] for r in rows}]
    rows = keep + rows
    old_path.write_text(json.dumps({
        'date': NOW.isoformat(timespec='minutes'),
        'note': 'Candidates need a noon price and seller check before they become picks.',
        'candidates': rows,
    }, ensure_ascii=False, indent=1))
    seen_path.write_text(json.dumps(seen, indent=0))
    (OUT / 'log.txt').write_text('\n'.join(LOG))
    log('new candidates:', len(rows))
    for r in rows:
        log(f"- {r['title'][:70]} | {r['supplier']} cost {r['cost']} | needs noon >= {r['min_noon_price']} | {r['signal_count']} signals")


if __name__ == '__main__':
    main()
