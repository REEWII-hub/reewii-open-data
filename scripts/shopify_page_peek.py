import os, sys, json, ssl, urllib.request, urllib.parse

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
PROXY = "http://127.0.0.1:7890"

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
    h = urllib.request.ProxyHandler({'http': PROXY, 'https': PROXY})
    return urllib.request.build_opener(h, urllib.request.HTTPSHandler(context=ctx))

env = load_env(ENV)
shop = env['SHOPIFY_SHOP']
ver = env['SHOPIFY_API_VERSION']
cid = env.get('SHOPIFY_CLIENT_ID')
csec = env.get('SHOPIFY_CLIENT_SECRET')
op = opener()

body = urllib.parse.urlencode({'grant_type': 'client_credentials', 'client_id': cid, 'client_secret': csec}).encode()
req = urllib.request.Request('https://%s/admin/oauth/access_token' % shop, data=body,
                             headers={'Content-Type': 'application/x-www-form-urlencoded'})
tok = json.loads(op.open(req, timeout=60).read())['access_token']
print('token ok', tok[:8] + '...')

def api(path):
    url = 'https://%s/admin/api/%s/%s' % (shop, ver, path)
    r = urllib.request.Request(url, headers={'X-Shopify-Access-Token': tok})
    return json.loads(op.open(r, timeout=90).read())

handle = sys.argv[1] if len(sys.argv) > 1 else 'open-data'
data = api('pages.json?limit=250&fields=id,handle,title,updated_at,body_html')
pages = data.get('pages', [])
print('total pages:', len(pages))
hit = [p for p in pages if p['handle'] == handle]
if not hit:
    print('NOT FOUND handle=%s' % handle)
    print('handles:', [p['handle'] for p in pages])
else:
    p = hit[0]
    print('id', p['id'], 'title', p['title'], 'len', len(p['body_html'] or ''))
    print('has_mirrors_marker:', 'Open data mirrors' in (p['body_html'] or ''))
    print('--- head ---')
    print((p['body_html'] or '')[:600])
    print('--- tail ---')
    print((p['body_html'] or '')[-900:])
