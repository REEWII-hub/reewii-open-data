import sys, json, ssl, urllib.request, urllib.parse

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
PROXY = "http://127.0.0.1:7890"
PAGE_ID = 173418971430
MARKER = '<ul class="rw-d-mirrorlist">'

def load_env(path):
    d = {}
    with open(path, encoding='utf-8-sig') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            k, v = line.split('=', 1)
            d[k.strip()] = v.strip()
    return d

def opener():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return urllib.request.build_opener(urllib.request.ProxyHandler({'http': PROXY, 'https': PROXY}),
                                       urllib.request.HTTPSHandler(context=ctx))

url = sys.argv[1].rstrip('/')
label = sys.argv[2]
desc = sys.argv[3]

env = load_env(ENV)
shop, ver = env['SHOPIFY_SHOP'], env['SHOPIFY_API_VERSION']
op = opener()
body = urllib.parse.urlencode({'grant_type': 'client_credentials',
                               'client_id': env['SHOPIFY_CLIENT_ID'],
                               'client_secret': env['SHOPIFY_CLIENT_SECRET']}).encode()
req = urllib.request.Request('https://%s/admin/oauth/access_token' % shop, data=body,
                             headers={'Content-Type': 'application/x-www-form-urlencoded'})
tok = json.loads(op.open(req, timeout=60).read())['access_token']

def call(path, method='GET', payload=None):
    r = urllib.request.Request('https://%s/admin/api/%s/%s' % (shop, ver, path),
                               data=json.dumps(payload).encode() if payload else None,
                               headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'},
                               method=method)
    return json.loads(op.open(r, timeout=90).read())

html = call('pages/%d.json' % PAGE_ID)['page']['body_html'] or ''
if url in html or url.replace('https://', '') in html:
    print('already linked:', url)
    sys.exit(0)

i = html.find(MARKER)
if i == -1:
    print('ERROR: mirrorlist ul not found')
    sys.exit(1)
j = html.find('</ul>', i)
li = '    <li>\n<a href="%s/" target="_blank" rel="noopener">%s</a> - %s</li>\n' % (url, label, desc)
new = html[:j] + li + html[j:]
res = call('pages/%d.json' % PAGE_ID, 'PUT', {'page': {'id': PAGE_ID, 'body_html': new}})['page']
print('put ok updated_at', res['updated_at'], 'len', len(res['body_html']), '| linked:', url in res['body_html'])
