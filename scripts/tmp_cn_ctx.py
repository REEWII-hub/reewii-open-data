import re, urllib.request
P="http://127.0.0.1:7890"
op=urllib.request.build_opener(urllib.request.ProxyHandler({"http":P,"https":P}))
req=urllib.request.Request("https://reewii-open-data.mystrikingly.com/",headers={"User-Agent":"Mozilla/5.0"})
h=op.open(req,timeout=45).read().decode("utf-8","ignore")
for m in re.finditer("\u4e86\u89e3\u66f4\u591a",h):
    print("CTX:",repr(h[max(0,m.start()-260):m.end()+120]))
    print("---")
