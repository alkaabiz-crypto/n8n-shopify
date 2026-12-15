#!/bin/bash
# One-off reachability check from the runner.
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
for u in "https://trends.google.com/trending/rss?geo=AE" \
 "https://www.noon.com/_svc/catalog/api/v3/u/search?q=star%20projector&limit=5" \
 "https://www.noon.com/uae-en/search/?q=star%20projector" \
 "https://9039b4.myshopify.com/products.json?limit=1" \
 "https://odsfulfillment.com/products.json?limit=1" \
 "https://dropifygulf.com/wp-json/wc/store/v1/products?per_page=1" ; do
  echo "== $u"; curl -s -m 25 -o /tmp/o -w "%{http_code} %{size_download}\n" -A "$UA" -H "x-locale: en-ae" -H "x-mp: noon" -H "accept-language: en-AE" "$u"; head -c 400 /tmp/o; echo
done
pip install -q pytrends
python - <<'PY'
from pytrends.request import TrendReq
t=TrendReq(hl='en-US',tz=-240,retries=3,backoff_factor=2)
for kw in ['gift','هدية']:
    try:
        t.build_payload([kw],geo='AE',timeframe='now 7-d')
        r=t.related_queries()[kw]
        print(kw,'RISING',None if r['rising'] is None else r['rising'].head(15).to_dict('records'))
        print(kw,'TOP',None if r['top'] is None else r['top'].head(10).to_dict('records'))
    except Exception as e: print(kw,'ERR',e)
PY
