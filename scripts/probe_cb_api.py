import ssl, urllib.request, urllib.error, json

PROXY = "http://127.0.0.1:7890"
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
op = urllib.request.build_opener(urllib.request.ProxyHandler({'http': PROXY, 'https': PROXY}),
                                 urllib.request.HTTPSHandler(context=ctx))

H = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'en-US,en;q=0.9',
    'Origin': 'https://www.crunchbase.com',
    'Referer': 'https://www.crunchbase.com/',
    'x-requested-with': 'XMLHttpRequest',
}

urls = [
    'https://www.crunchbase.com/v4/data/autocompletes?query=apple&collection_ids=organizations',
    'https://www.crunchbase.com/v4/data/autocompletes?query=apple&collection_ids=categories',
    'https://www.crunchbase.com/v4/search/organizations?query=apple&limit=5',
    'https://www.crunchbase.com/v4/data/locations?location_uuids=',
    'https://www.crunchbase.com/',
]

for u in urls:
    try:
        r = op.open(urllib.request.Request(u, headers=H), timeout=45)
        body = r.read()[:400].decode('utf-8', 'replace')
        print('%-8s %d  %s' % (r.status, len(body), u))
        print('   server:', r.headers.get('server'), '| cf-ray:', r.headers.get('cf-ray'),
              '| ctype:', r.headers.get('content-type'))
        print('   body:', body.replace('\n', ' ')[:260])
    except urllib.error.HTTPError as e:
        body = e.read()[:400].decode('utf-8', 'replace')
        print('%-8s HTTPError %s' % (e.code, u))
        print('   server:', e.headers.get('server'), '| cf-ray:', e.headers.get('cf-ray'))
        print('   body:', body.replace('\n', ' ')[:260])
    except Exception as e:
        print('%-8s %s -> %s' % ('ERR', u, e))
    print('-' * 70)
