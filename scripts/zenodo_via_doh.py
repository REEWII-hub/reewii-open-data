# -*- coding: utf-8 -*-
"""Reach zenodo by resolving through DNS-over-HTTPS and connecting to the IP with SNI."""
import json, ssl, http.client, urllib.request, urllib.parse

DOH = ["https://dns.google/resolve?name=zenodo.org&type=A",
       "https://cloudflare-dns.com/dns-query?name=zenodo.org&type=A"]


def resolve():
    for d in DOH:
        try:
            req = urllib.request.Request(d, headers={"Accept": "application/dns-json", "User-Agent": "Mozilla/5.0"})
            j = json.loads(urllib.request.urlopen(req, timeout=20).read())
            ips = [a["data"] for a in j.get("Answer", []) if a.get("type") == 1]
            if ips:
                print("DoH", d.split("/")[2], "->", ips)
                return ips
        except Exception as e:
            print("DoH fail", d, str(e)[:80])
    return []


ips = resolve()
if ips:
    ctx = ssl.create_default_context()
    for ip in ips[:2]:
        try:
            c = http.client.HTTPSConnection(ip, 443, timeout=25, context=ctx)
            c.set_tls_hostname = None
            # SNI must be zenodo.org: use a custom connection
            sock = ctx.wrap_socket(__import__("socket").create_connection((ip, 443), 25),
                                   server_hostname="zenodo.org")
            conn = http.client.HTTPSConnection("zenodo.org", timeout=25)
            conn.sock = sock
            conn.request("GET", "/api/records/25243603", headers={"Host": "zenodo.org",
                                                                  "User-Agent": "Mozilla/5.0",
                                                                  "Accept": "application/json"})
            r = conn.getresponse()
            data = r.read()
            print("status", r.status, "bytes", len(data))
            if r.status == 200:
                j = json.loads(data)
                md = j.get("metadata", {})
                print("title:", md.get("title"))
                print("version:", md.get("version"), "| doi:", j.get("doi"), "| conceptdoi:", j.get("conceptdoi"))
                print("files:", [(f.get("key"), f.get("size")) for f in j.get("files", [])][:8],
                      "... total", len(j.get("files", [])))
                print("links:", {k: j["links"].get(k) for k in ("latest", "latest_html", "versions", "self") if k in j.get("links", {})})
            break
        except Exception as e:
            print("ip", ip, "ERR", str(e)[:200])
