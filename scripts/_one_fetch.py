# -*- utf-8 -*-
"""One-shot direct fetch of a storefront URL with slow retries; prints marker counts."""
import re, sys, time, urllib.request

url = sys.argv[1]
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0 Safari/537.36"
x = None
for attempt in range(5):
    try:
        r = op.open(urllib.request.Request("%s?cb=%d" % (url, int(time.time())),
                                           headers={"User-Agent": UA, "Accept": "text/html",
                                                    "Accept-Language": "en-US,en;q=0.9"}), timeout=45)
        x = r.read().decode("utf-8", "replace")
        break
    except Exception as e:
        print("  retry %d %s" % (attempt, e), flush=True)
        time.sleep(45)
if x is None:
    print("FAILED all attempts"); raise SystemExit(1)
print("len", len(x))
for k in ["FAQPage", '"Question"', "acceptedAnswer", "CollectionPage", "BreadcrumbList", "<h1", "rw-collection-faq"]:
    print("  %-18s %d" % (k, x.count(k)))
m = re.search(r'<meta name="description" content="([^"]*)"', x)
print("meta desc:", (m.group(1)[:200] if m else "none"))
t = re.search(r"<title>([^<]*)</title>", x)
print("title:", (t.group(1) if t else "none"))
