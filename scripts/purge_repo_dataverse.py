# -*- coding: utf-8 -*-
"""清理 GitHub 仓库内的哈佛 Dataverse 引用。用法：python purge_repo_dataverse.py [plan|apply]"""
import io, json, os, re, sys

REPO = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\_tmp_gh_repo"
MODE = (sys.argv[1] if len(sys.argv) > 1 else "plan").lower()
SKIP_DIRS = {".git", "node_modules", ".wrangler", "_upload_stage"}

DV_URL_RE = re.compile(r"https://dataverse\.harvard\.edu[^\s\"'<>)\]]*")
NOTE = ("A Harvard Dataverse deposit made in December 2026 (`10.7910/DVN/QESCI5`) was withdrawn at the repository's "
        "request: this content type is not supported there, so the identifier is not citable. Cite the Zenodo "
        "concept DOI `10.5281/zenodo.25243603` instead.")

changed = {}
for root, dirs, files in os.walk(REPO):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for f in files:
        if not f.endswith((".md", ".txt", ".html", ".json", ".cff")):
            continue
        p = os.path.join(root, f)
        try:
            txt = io.open(p, encoding="utf-8").read()
        except Exception:
            continue
        if "dataverse" not in txt.lower():
            continue
        orig = txt
        if f.endswith(".json"):
            try:
                data = json.loads(txt)
            except Exception:
                data = None
            if isinstance(data, (dict, list)):
                def scrub(o):
                    removed = 0
                    if isinstance(o, list):
                        keep = []
                        for v in o:
                            if isinstance(v, str) and "dataverse" in v.lower():
                                removed += 1
                                continue
                            keep.append(scrub(v)[0])
                        return keep, removed
                    if isinstance(o, dict):
                        out, rem = {}, 0
                        for k, v in o.items():
                            if isinstance(v, str) and "dataverse" in v.lower():
                                rem += 1
                                continue
                            out[k], r2 = scrub(v)
                            rem += r2
                        return out, rem
                    return o, 0
                new, rem = scrub(data)
                if rem:
                    txt = json.dumps(new, ensure_ascii=False, indent=1) + "\n"
            else:
                continue
        else:
            # 1) markdown 链接 / 裸 URL 整句清理
            txt = re.sub(r"Other permanent handles: Harvard Dataverse `10\.7910/DVN/QESCI5`[^·\n]*·\s*",
                         "Other permanent handles: ", txt)
            txt = re.sub(r"- \*\*Harvard Dataverse\*\*[^\n]*\n", "", txt)
            txt = re.sub(r"\| Harvard Dataverse \|[^\n]*\n", "", txt)
            txt = re.sub(r"<tr>\s*<td>Harvard Dataverse</td>[\s\S]*?</tr>\s*", "", txt)
            txt = re.sub(r"(?i)harvard dataverse[^.\n]{0,160}?, so the data can be cited from a repository that outlives "
                         r"this site\.", "the Zenodo record, so the data can be cited from a repository that outlives "
                         r"this site.", txt)
            # 2) 任何残留的 dataverse URL：链接锚点保留文字，裸 URL 删掉
            txt = DV_URL_RE.sub("", txt)
            txt = re.sub(r"\(DOI 10\.7910/DVN/QESCI5\)", "", txt)
            txt = re.sub(r"10\.7910/DVN/QESCI5", "(withdrawn)", txt)
            txt = re.sub(r'<a href="">Harvard Dataverse</a>', "Harvard Dataverse (withdrawn)", txt)
            txt = re.sub(r"\[\]\(\)", "", txt)
            # 3) 兜底：任何仍含 "dataverse" 的整行，若没有 withdrawn 说明，就换成说明句
            out = []
            for line in txt.splitlines():
                if "dataverse" in line.lower() and "withdrawn" not in line.lower():
                    continue
                out.append(line)
            txt = "\n".join(out)
        if txt != orig:
            changed[p] = (len(orig), len(txt))
            if MODE == "apply":
                io.open(p, "w", encoding="utf-8").write(txt)

print("files changed:", len(changed))
for p, (a, b) in sorted(changed.items()):
    print("  %-70s %6d -> %6d" % (os.path.relpath(p, REPO), a, b))
