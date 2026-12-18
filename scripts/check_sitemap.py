import ssl, urllib.request, re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
op = urllib.request.build_opener(urllib.request.ProxyHandler({'http': 'http://127.0.0.1:7890',
                                                              'https': 'http://127.0.0.1:7890'}),
                                 urllib.request.HTTPSHandler(context=ctx))

H = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36',
     'Accept': 'application/xml,text/xml,*/*'}

def get(u):
    r = op.open(urllib.request.Request(u, headers=H), timeout=60)
    return r.status, r.read().decode('utf-8', 'replace')

st, body = get('https://reewii.com/sitemap.xml')
print('index', st, len(body))
subs = re.findall(r'<loc>([^<]+)</loc>', body)
for s in subs:
    print('  sub:', s)

pages = [s for s in subs if 'pages' in s]
if not pages:
    print('no pages sitemap listed')
else:
    st, pb = get(pages[0])
    locs = re.findall(r'<loc>([^<]+)</loc>', pb)
    print('pages sitemap', st, 'urls', len(locs), 'has open-data:', any('open-data' in l for l in locs))
    for l in locs[:40]:
        print('   ', l)
