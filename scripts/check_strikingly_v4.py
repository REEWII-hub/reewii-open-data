import re, urllib.request

PROXY = 'http://127.0.0.1:7890'

def fetch(url):
    op = urllib.request.build_opener(urllib.request.ProxyHandler({'http': PROXY, 'https': PROXY}))
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    r = op.open(req, timeout=45)
    b = r.read()
    return r.status, b, b.decode('utf-8', 'ignore')

BASE = 'https://reewii-open-data.mystrikingly.com'
s, b, h = fetch(BASE + '/')
hrefs = re.findall(r'href="(https://reewii\.com/[^"]*)"', h)
print('HOME', s, 'bytes', len(b))
print('  reewii_links', len(hrefs), 'unique', len(set(hrefs)), '| nofollow', h.lower().count('nofollow'))
print('  yen', h.count('\u00a5'), '| buy_cn', h.count('\u7acb\u5373\u8d2d\u4e70'), '| sunnyvale', h.count('Sunnyvale'))
print('  TREELEN', h.count('TREELEN INTERNATIONAL LIMITED'), '| hk_addr', h.count('33 Mong Kok Road, Mong Kok, Kowloon, Hong Kong'))
# 中文残留
cn_hits = {k: h.count(k) for k in ['\u9996\u9875', '\u5173\u4e8e\u6211\u4eec', '\u5408\u4f5c', '\u6570\u636e\u96c6', '\u4e13\u4e1a\u7248', '\u7acb\u5373\u8d2d\u4e70', '\u4e86\u89e3\u66f4\u591a']}
print('  cn_hits', {k: v for k, v in cn_hits.items() if v})
# 导航项
nav = re.findall(r'<li[^>]*>\s*<a[^>]*>([^<]{1,30})</a>', h)
print('  nav_items', nav)
# 页面数（导航内站内链接）
internal = sorted(set(re.findall(r'href="(?:https://reewii-open-data\.mystrikingly\.com)?(/[a-z0-9\-]*)"', h)))
print('  internal_paths', internal[:20])

for p in ['/partnership', '/data', '/updates', '/about', '/temp']:
    try:
        s2, b2, h2 = fetch(BASE + p)
        print(p, s2, len(b2))
    except Exception as e:
        print(p, 'ERR', e)
