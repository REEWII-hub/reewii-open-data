# -*- utf-8 -*-
"""只读统计 Chrome/Edge 里 figshare 相关 cookie 数量（不打印值）。"""
import os, shutil, sqlite3, tempfile
cands = [
    r"C:\Users\Administrator\AppData\Local\Google\Chrome\User Data\Default\Network\Cookies",
    r"C:\Users\Administrator\AppData\Local\Google\Chrome\User Data\Default\Cookies",
    r"C:\Users\Administrator\AppData\Local\Microsoft\Edge\User Data\Default\Network\Cookies",
]
tmp = os.path.join(tempfile.gettempdir(), "ck.db")
for p in cands:
    if not os.path.exists(p):
        print("MISS", p); continue
    shutil.copy2(p, tmp)
    try:
        con = sqlite3.connect(tmp)
        rows = con.execute("SELECT host_key, count(*) FROM cookies GROUP BY host_key").fetchall()
        hits = [(h, c) for h, c in rows if "figshare" in h]
        print(p, "hosts", len(rows), "figshare_hosts", hits)
        con.close()
    except Exception as e:
        print("ERR", p, e)
    try: os.remove(tmp)
    except Exception: pass
