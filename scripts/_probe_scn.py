import io, re, urllib.request
u="https://reewii.com/products/s-9-piece-bakeware-set-nonstick-baking-pans-set-for-oven-muffin-pan-ca-b-0h69ln4y9?x=1"
o=urllib.request.build_opener(urllib.request.ProxyHandler({}))
h=o.open(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=90).read().decode("utf-8","ignore")
i=h.find("pdp-scn__media")
print("pdp-scn present:", i>0)
if i>0:
    seg=h[i:i+900]
    print(re.findall(r'src="([^"]+)"', seg)[:3])
    print(re.findall(r'(width|height)="(\d+)"', seg)[:6])
print("pdpd count:", h.count("pdpd-media"))
