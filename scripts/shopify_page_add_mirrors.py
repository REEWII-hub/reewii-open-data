import os, sys, json, ssl, urllib.request, urllib.parse

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
PROXY = "http://127.0.0.1:7890"
PAGE_ID = 173418971430

BLOCK = '''
  <h2 id="mirrors">Where else the same tables live</h2>
  <p>If this site is slow to load or blocked in your region, the identical explorer is served from four static mirrors. Same 24 CSV files, same version number, no login needed to read the tables.</p>
  <ul>
    <li><a href="https://reewii-hub.github.io/reewii-open-data/" target="_blank" rel="noopener">GitHub Pages mirror</a> - served straight from the open-data repository.</li>
    <li><a href="https://reewii-open-data-explorer.netlify.app" target="_blank" rel="noopener">Netlify mirror</a> - global CDN with instant rollback between versions.</li>
    <li><a href="https://reewii-open-data-explorer.vercel.app" target="_blank" rel="noopener">Vercel mirror</a> - edge network, same build artefacts.</li>
    <li><a href="https://huggingface.co/spaces/reewii/reewii-open-data-explorer" target="_blank" rel="noopener">Hugging Face Space</a> - browsable next to the dataset card.</li>
  </ul>
  <p>The source repository is <a href="https://github.com/REEWII-hub/reewii-open-data" target="_blank" rel="noopener">REEWII-hub/reewii-open-data</a>, release v2.3.0. The same deposit also sits on <a href="https://kaggle.com/datasets/reewiishop/reewii-open-data" target="_blank" rel="noopener">Kaggle</a> and <a href="https://doi.org/10.6084/m9.figshare.35336998" target="_blank" rel="noopener">figshare</a>.</p>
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
    h = urllib.request.ProxyHandler({'http': PROXY, 'https': PROXY})
    return urllib.request.build_opener(h, urllib.request.HTTPSHandler(context=ctx))

env = load_env(ENV)
shop = env['SHOPIFY_SHOP']
ver = env['SHOPIFY_API_VERSION']
op = opener()

body = urllib.parse.urlencode({'grant_type': 'client_credentials',
                               'client_id': env['SHOPIFY_CLIENT_ID'],
                               'client_secret': env['SHOPIFY_CLIENT_SECRET']}).encode()
req = urllib.request.Request('https://%s/admin/oauth/access_token' % shop, data=body,
                             headers={'Content-Type': 'application/x-www-form-urlencoded'})
tok = json.loads(op.open(req, timeout=60).read())['access_token']

def call(path, method='GET', payload=None):
    url = 'https://%s/admin/api/%s/%s' % (shop, ver, path)
    hdr = {'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'}
    data = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(url, data=data, headers=hdr, method=method)
    return json.loads(op.open(r, timeout=90).read())

page = call('pages/%d.json' % PAGE_ID)['page']
html = page['body_html'] or ''
print('before len', len(html), 'has_markers', 'id="mirrors"' in html)
if 'id="mirrors"' in html:
    print('already has mirrors block, nothing to do')
    sys.exit(0)

idx = html.rfind('</div>')
if idx == -1:
    print('ERROR: no closing div found')
    sys.exit(1)
new_html = html[:idx] + BLOCK + '\n' + html[idx:]
print('after len', len(new_html))

res = call('pages/%d.json' % PAGE_ID, 'PUT', {'page': {'id': PAGE_ID, 'body_html': new_html}})
p2 = res['page']
print('put ok updated_at', p2['updated_at'], 'len', len(p2['body_html']))
print('verify marker', 'reewii-open-data-explorer.vercel.app' in p2['body_html'])
