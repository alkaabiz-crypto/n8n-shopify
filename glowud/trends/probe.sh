#!/bin/bash
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
for p in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do
  curl -s -m 25 -A "$UA" "https://www.storecensus.com/stores/country/united-arab-emirates/category/electronics-and-gadgets?page=$p" -o /tmp/p$p.html -w "page $p %{http_code}\n"
  sleep 1
done
cat /tmp/p*.html | grep -oE '/store/[a-z0-9.-]+\.[a-z]{2,}' | sed 's#/store/##' | sort -u > /tmp/doms.txt
wc -l /tmp/doms.txt; head -c 600 /tmp/p1.html | tr '\n' ' '; echo
grep -oE 'href="[^"]+"' /tmp/p1.html | sort -u | head -80
