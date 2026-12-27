import re, urllib.request

def fetch(url):
    proxy = urllib.request.ProxyHandler({'http': 'http://127.0.0.1:7890', 'https': 'http://127.0.0.1:7890'})
    op = urllib.request.build_opener(proxy)
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    r = op.open(req, timeout=45)
    b = r.read()
    return r.status, b, b.decode('utf-8', 'ignore')

s, b, h = fetch('https://reewii-open-data.mystrikingly.com/')
hrefs = re.findall(r'href="(https://reewii\.com/[^"]*)"', h)
print('HOME status', s, 'bytes', len(b))
print('  reewii_hrefs', len(hrefs), 'unique', len(set(hrefs)), 'nofollow', h.lower().count('nofollow'))
print('  yen', h.count('\u00a5'), 'buy', h.count('\u7acb\u5373\u8d2d\u4e70'), 'sunnyvale', h.count('Sunnyvale'))
print('  treelen', h.count('TREELEN INTERNATIONAL LIMITED'), 'hk_addr', h.count('33 Mong Kok Road, Mong Kok, Kowloon, Hong Kong'))
print('  nav_cn_home', h.count('>\u9996\u9875<'), 'nav_cn_about', h.count('>\u5173\u4e8e\u6211\u4eec<'))
print('  nav_en', all(k in h for k in ['>Home<', '>Data<', '>Partnership<', '>Updates<', '>About<']))

for path in ['/data', '/partnership', '/updates', '/about']:
    try:
        s2, b2, h2 = fetch('https://reewii-open-data.mystrikingly.com' + path)
        txt = re.sub(r'<[^>]+>', ' ', h2)
        txt = re.sub(r'\s+', ' ', txt).strip()
        print(path, s2, 'bytes', len(b2), '| has_reewii_link', 'https://reewii.com/' in h2, '| body_preview:', txt[:150])
    except Exception as e:
        print(path, 'ERR', e)
