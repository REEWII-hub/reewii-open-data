import re, urllib.request, os, sys

url = sys.argv[1] if len(sys.argv) > 1 else 'https://reewii-open-data.mystrikingly.com/'
proxy = urllib.request.ProxyHandler({'http': 'http://127.0.0.1:7890', 'https': 'http://127.0.0.1:7890'})
op = urllib.request.build_opener(proxy)
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
try:
    r = op.open(req, timeout=45)
    code, body = r.status, r.read()
except Exception as e:
    print('ERR', e)
    raise SystemExit(1)

h = body.decode('utf-8', 'ignore')
d = 'https://reewii.com/'
hrefs = re.findall(r'href="(https://reewii\.com/[^"]*)"', h)
print('status', code, 'bytes', len(body))
print('reewii_hrefs', len(hrefs), 'unique', len(set(hrefs)))
print('nofollow', h.lower().count('nofollow'))
print('yen_sign', h.count('\u00a5'))
print('has_mirror_h1', 'Mirror Directory' in h)
print('has_kufang', '\u5e93\u623f\u5bb6\u5177\u6807\u51c6' in h)
print('has_contact_cn', '\u8054\u7cfb\u6211\u4eec' in h)
print('treelen', h.count('TREELEN'))
print('shop_btn', h.count('\u7acb\u5373\u8d2d\u4e70'))
