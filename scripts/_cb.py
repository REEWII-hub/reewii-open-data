import json, re, urllib.request
proxy='http://127.0.0.1:7890'
op=urllib.request.build_opener(urllib.request.ProxyHandler({'http':proxy,'https':proxy}))
for u in ['https://reewii.com/pages/open-data?v=1797525272','https://reewii.com/pages/open-data?cb=1797525272']:
    r=urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)','Cache-Control':'no-cache'})
    h=op.open(r,timeout=60).read().decode('utf-8','replace')
    print(u.split('?')[1], 'netlify.app in html:', h.count('netlify.app'), '| sameAs items approx:', h.count('"sameAs"'))
    m=re.search(r'\"sameAs\"\s*:\s*\[(.*?)\]', h, re.S)
    if m:
        items=re.findall(r'\"(https?://[^\"]+)\"', m.group(1))
        print('  count:', len(items), '| has netlify:', any('netlify' in i for i in items))
    break
