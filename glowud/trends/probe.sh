#!/bin/bash
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
for c in electronics-and-gadgets home-and-garden toys-and-games automotive gifts; do for p in $(seq 1 19); do
  curl -s -m 25 -A "$UA" "https://www.storecensus.com/stores/country/united-arab-emirates/category/$c?page=$p" | grep -oE 'href="/stores/[a-z0-9.-]+\.[a-z]{2,}"' | sed 's#href="/stores/##;s#"##'
done; done | sort -u > /tmp/doms.txt
wc -l < /tmp/doms.txt
python3 - <<'PY'
import json,urllib.request,concurrent.futures as cf
UA={'User-Agent':'Mozilla/5.0'}
def chk(d):
    try:
        r=urllib.request.urlopen(urllib.request.Request(f'https://{d}/products.json?limit=250',headers=UA),timeout=15)
        ps=json.load(r)['products']
        v={p['vendor'] for p in ps}
        pr=[float(p['variants'][0]['price']) for p in ps if p['variants']]
        return d,len(ps),len(v),round(sum(pr)/max(1,len(pr))),'|'.join(p['title'][:30] for p in ps[:3])
    except Exception as e: return d,None,None,None,str(e)[:40]
with cf.ThreadPoolExecutor(16) as ex:
    for row in ex.map(chk,[l.strip() for l in open('/tmp/doms.txt')]):
        if row[1]: print('OK',*row,sep='\t')
PY
