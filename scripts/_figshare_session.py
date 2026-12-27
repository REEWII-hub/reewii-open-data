# -*- utf-8 -*-
"""从 Chrome 本地 cookie 库还原 figshare 会话，并测试 /v2/account 是否已登录。
只做本地解密与只读 API 探测，不修改任何远端内容。
"""
import base64, ctypes, json, os, shutil, sqlite3, tempfile

CH = r"C:\Users\Administrator\AppData\Local\Google\Chrome\User Data\Default"
CK = os.path.join(CH, "Network", "Cookies")
LS = r"C:\Users\Administrator\AppData\Local\Google\Chrome\User Data\Local State"

# --- 1. 取 AES key ---
state = json.load(open(LS, "r", encoding="utf-8"))
enc_key = base64.b64decode(state["os_crypt"]["encrypted_key"])[5:]  # 去 "DPAPI"
buf = ctypes.create_string_buffer(enc_key)

class DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", ctypes.c_ulong), ("pbData", ctypes.POINTER(ctypes.c_char))]

inb = DATA_BLOB(len(enc_key), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
outb = DATA_BLOB()
if not ctypes.windll.crypt32.CryptUnprotectData(ctypes.byref(inb), None, None, None, None, 0, ctypes.byref(outb)):
    raise SystemExit("DPAPI 解密失败")
aes_key = ctypes.string_at(outb.pbData, outb.cbData)

# --- 2. 解密 cookie ---
from Crypto.Cipher import AES  # pycryptodome

def dec(v):
    if v[:3] in (b"v10", b"v11"):
        nonce, ct = v[3:15], v[15:]
        c = AES.new(aes_key, AES.MODE_GCM, nonce=nonce)
        try:
            return c.decrypt_and_verify(ct[:-16], ct[-16:]).decode("utf-8")
        except Exception as e:
            return "<ERR:%s>" % e
    return "<legacy>"

tmp = os.path.join(tempfile.gettempdir(), "ck2.db")
shutil.copy2(CK, tmp)
con = sqlite3.connect(tmp)
rows = con.execute("SELECT host_key,name,encrypted_value,expires_utc,is_secure FROM cookies WHERE host_key LIKE '%figshare%'").fetchall()
con.close()
os.remove(tmp)

jar = {}
for host, name, ev, exp, sec in rows:
    val = dec(ev)
    print(host, name, "len=%d" % len(val), "exp", exp)
    if val.startswith("<"):
        continue
    jar[name] = val

print("cookies usable:", list(jar.keys()))

import requests
s = requests.Session()
for k, v in jar.items():
    s.cookies.set(k, v, domain=".figshare.com")
try:
    r = s.get("https://api.figshare.com/v2/account", timeout=20)
    print("GET /v2/account ->", r.status_code, r.text[:300])
except Exception as e:
    print("api err", e)

# 备用：网页端个人信息页
try:
    r2 = s.get("https://figshare.com/account/home", timeout=25, allow_redirects=True)
    print("GET /account/home ->", r2.status_code, "len", len(r2.text), "login" in r2.text.lower())
except Exception as e:
    print("web err", e)
