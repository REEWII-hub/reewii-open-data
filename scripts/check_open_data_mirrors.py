import re, ssl, urllib.request

PROXY = "http://127.0.0.1:7890"
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
op = urllib.request.build_opener(urllib.request.ProxyHandler({'http': PROXY, 'https': PROXY}),
                                 urllib.request.HTTPSHandler(context=ctx))
req = urllib.request.Request('https://reewii.com/pages/open-data', headers={'User-Agent': 'Mozilla/5.0'})
html = op.open(req, timeout=90).read().decode('utf-8', 'replace')
print('bytes', len(html))
i = html.find('id="mirrors"')
if i == -1:
    print('no mirrors section')
else:
    seg = html[i:i + 2600]
    seg = re.sub(r'<style[\s\S]*?</style>', '', seg)
    print(seg)
print('--- link presence ---')
for u in ['reewii-hub.github.io/reewii-open-data',
          'reewii-open-data-explorer.netlify.app',
          'reewii-open-data-explorer.vercel.app',
          'huggingface.co/spaces/reewii/reewii-open-data-explorer',
          'github.com/REEWII-hub/reewii-open-data',
          'kaggle.com/datasets/reewiishop',
          'doi.org/10.6084/m9.figshare.35336998']:
    print(('YES ' if u in html else 'no  ') + u)
