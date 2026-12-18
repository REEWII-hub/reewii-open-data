import sys, json, ssl, urllib.request, urllib.parse

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
PROXY = "http://127.0.0.1:7890"
PAGE_ID = 173418971430
MARKER = '<ul class="rw-d-mirrorlist">'

EXTRA = '''    <li>
<a href="https://reewii-hub.github.io/reewii-open-data/" target="_blank" rel="noopener">GitHub Pages - static mirror</a> - the same 24 tables as plain static HTML, no JavaScript and no login, handy when a corporate proxy blocks other hosts.</li>
    <li>
<a href="https://huggingface.co/spaces/reewii/reewii-open-data-explorer" target="_blank" rel="noopener">Hugging Face Space - explorer</a> - a browsable version of the same tables that sits next to the dataset card.</li>
'''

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
print('len', len(html), 'page has github.io already:', 'reewii-hub.github.io' in html)
if 'reewii-hub.github.io' in html and 'spaces/reewii/reewii-open-data-explorer' in html:
    print('both mirrors already linked, skip')
    sys.exit(0)

i = html.find(MARKER)
if i == -1:
    print('ERROR: mirrorlist ul not found')
    sys.exit(1)
j = html.find('</ul>', i)
print('insert at', j)
new = html[:j] + EXTRA + html[j:]
res = call('pages/%d.json' % PAGE_ID, 'PUT', {'page': {'id': PAGE_ID, 'body_html': new}})['page']
print('put ok updated_at', res['updated_at'], 'len', len(res['body_html']))
print('github.io in body:', 'reewii-hub.github.io' in res['body_html'],
      '| hf space in body:', 'spaces/reewii/reewii-open-data-explorer' in res['body_html'])
