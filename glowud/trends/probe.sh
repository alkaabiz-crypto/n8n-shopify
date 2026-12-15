#!/bin/bash
pip install -q pytrends >/dev/null
python - <<'PY'
from pytrends.request import TrendReq
import time
t=TrendReq(hl='en-US',tz=-240)
for kw in ['gift','هدية','car accessories','gadgets']:
    try:
        t.build_payload([kw],geo='AE',timeframe='today 1-m')
        r=t.related_queries()[kw]
        print(kw,'RISING',None if r['rising'] is None else r['rising'].head(15).to_dict('records'))
    except Exception as e: print(kw,'ERR',repr(e)[:200])
    time.sleep(5)
PY
