# -*- utf-8 -*-
"""只读查浏览器保存的 figshare 登录记录（Chrome / Edge 的 Login Data，SQLite）。"""
import os, shutil, sqlite3, tempfile, glob

cands = [
    r"C:\Users\Administrator\AppData\Local\Google\Chrome\User Data\Default\Login Data",
    r"C:\Users\Administrator\AppData\Local\Google\Chrome\User Data\Profile 1\Login Data",
    r"C:\Users\Administrator\AppData\Local\Microsoft\Edge\User Data\Default\Login Data",
]
tmp = os.path.join(tempfile.gettempdir(), "ld_copy.db")
for p in cands:
    if not os.path.exists(p):
        print("MISS", p); continue
    shutil.copy2(p, tmp)
    con = sqlite3.connect(tmp)
    try:
        rows = con.execute("SELECT origin_url, username_value, length(password_value) FROM logins").fetchall()
    except Exception as e:
        print("ERR", p, e); continue
    hits = [r for r in rows if r[0] and ("figshare" in r[0] or "digitalcommons" in r[0])]
    print(p, "total_logins", len(rows))
    for h in hits:
        print("  HIT", h)
    con.close()
    os.remove(tmp)
