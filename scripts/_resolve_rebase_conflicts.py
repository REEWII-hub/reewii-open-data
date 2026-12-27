# -*- coding: utf-8 -*-
"""解析 rebase 冲突：逐个文件比 :2（origin）与 :3（我们的提交）里 10.7910 的数量，选择更干净的一侧。"""
import subprocess, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
FILES = """dist/hf-space/README.md
dist/hf-space/index.html
docs/README.md
docs/index.html
docs/llms.txt
hf/live-README.md
hf/reewii-open-data/README.md
llms.txt
render-site/index.html
render-site/llms.txt""".split()


def blob(stage, path):
    p = subprocess.run(["git", "show", "%d:%s" % (stage, path)], cwd=ROOT,
                       capture_output=True)
    return p.stdout.decode("utf-8", "ignore") if p.returncode == 0 else ""


for f in FILES:
    a, b = blob(2, f), blob(3, f)
    na, nb = a.lower().count("10.7910"), b.lower().count("10.7910")
    if nb <= na:
        pick = "theirs(ours-commit)"
        subprocess.run(["git", "checkout", "--theirs", "--", f], cwd=ROOT, check=False)
        chosen = b
    else:
        pick = "ours(origin)"
        subprocess.run(["git", "checkout", "--ours", "--", f], cwd=ROOT, check=False)
        chosen = a
    subprocess.run(["git", "add", "--", f], cwd=ROOT, check=False)
    print("%-30s origin=%-2d commit=%-2d -> %-18s left=%d"
          % (f, na, nb, pick, chosen.lower().count("10.7910")))
