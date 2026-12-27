"""Upload the static open-data mirror to Neocities via API.

Neocities API: POST https://neocities.org/api/upload  (multipart/form-data, HTTP Basic auth)
Each file is a form field whose NAME is the target path on the site.

Usage:
    python scripts/neocities_deploy.py --dry-run
    python scripts/neocities_deploy.py

Credentials live in .neocities_cred (user:pass) next to this repo root.
If the API answers {"error_type": "invalid_auth", "message": "stale account ..."},
the account has not been signed in yet: open https://neocities.org/dashboard once in
a browser (email must be confirmed first), then rerun.
"""
import base64
import json
import mimetypes
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
CRED = os.path.join(ROOT, ".neocities_cred")
PROXY = "http://127.0.0.1:7890"
ENDPOINT = "https://neocities.org/api/upload"

# files to publish, source (local) -> target (on neocities)
TARGETS = [
    ("docs/index.html", "index.html"),
    ("docs/robots.txt", "robots.txt"),
    ("docs/d4b1bcc7dd97cab1e7df37a983230f51.txt", "d4b1bcc7dd97cab1e7df37a983230f51.txt"),
]

opener = urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": PROXY, "https": PROXY})
)


def read_cred():
    if not os.path.exists(CRED):
        sys.exit(
            "missing %s — write 'user:password' into it first" % CRED
        )
    raw = open(CRED, encoding="utf-8").read().strip()
    user, _, pwd = raw.partition(":")
    return user, pwd


def multipart(files):
    boundary = "----reewii" + base64.urlsafe_b64encode(os.urandom(12)).decode().rstrip("=")
    chunks = []
    for local, target in files:
        path = os.path.join(ROOT, local)
        if not os.path.exists(path):
            sys.exit("missing local file: %s" % path)
        ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
        chunks.append(("--" + boundary + "\r\n").encode())
        chunks.append(
            (
                'Content-Disposition: form-data; name="%s"; filename="%s"\r\n'
                % (target, os.path.basename(target))
            ).encode()
        )
        chunks.append(("Content-Type: %s\r\n\r\n" % ctype).encode())
        chunks.append(open(path, "rb").read())
        chunks.append(b"\r\n")
    chunks.append(("--" + boundary + "--\r\n").encode())
    return b"".join(chunks), "multipart/form-data; boundary=" + boundary


def main():
    dry = "--dry-run" in sys.argv
    files = []
    for local, target in TARGETS:
        path = os.path.join(ROOT, local)
        if os.path.exists(path):
            files.append((local, target))
            print("queue %-46s -> %-46s %8d bytes" % (local, target, os.path.getsize(path)))
        else:
            print("skip  %-46s (not found)" % local)
    if dry:
        print("dry run, nothing uploaded")
        return
    user, pwd = read_cred()
    payload, ctype = multipart(files)
    token = base64.b64encode(("%s:%s" % (user, pwd)).encode()).decode()
    req = urllib.request.Request(
        ENDPOINT,
        data=payload,
        method="POST",
        headers={"Authorization": "Basic " + token, "Content-Type": ctype},
    )
    try:
        with opener.open(req, timeout=120) as resp:
            body = resp.read().decode()
            print("status:", resp.status)
            print(body[:1200])
    except urllib.error.HTTPError as exc:
        print("http error:", exc.code)
        print(exc.read().decode()[:1200])


if __name__ == "__main__":
    main()
