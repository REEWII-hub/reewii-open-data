# -*- coding: utf-8 -*-
"""生成并向台账追加 §36.84：答案块第 10–41 批总账（91 -> 391）。
用法: python scripts\gen_ledger_36_84.py [dry|write]
数据来源：scripts\write_answer_blocks_batch{N}.py 里的 BLOCKS 字面量（真实写入内容）+ 线上 productsCount。
"""
import ast, csv, io, json, os, re, sys, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MODE = (sys.argv[1] if len(sys.argv) > 1 else "dry").lower()

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


def gql(q):
    p = json.dumps({"query": q}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


def rows_of(table):
    with io.open(os.path.join(ROOT, "dist", "huggingface", "data", table), encoding="utf-8", newline="") as fh:
        return len(list(csv.DictReader(fh)))


batches = []
for n in range(10, 42):
    p = os.path.join(ROOT, "scripts", "write_answer_blocks_batch%d.py" % n)
    if not os.path.exists(p):
        continue
    src = io.open(p, encoding="utf-8").read()
    tree = ast.parse(src)
    blocks = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "BLOCKS":
            blocks = ast.literal_eval(node.value)
    if not blocks:
        continue
    norm = []
    for it in blocks:
        if len(it) == 2:
            norm.append((it[0], it[1], None, None))
        elif len(it) == 3:
            norm.append((it[0], it[1], it[2], None))
        else:
            norm.append(tuple(it))
    batches.append((n, norm))

handles = []
for n, blocks in batches:
    for h, t, tb, pg in blocks:
        handles.append(h)
print("batches:", len(batches), "blocks:", len(handles))

counts = {}
uniq = list(dict.fromkeys(handles))
for i in range(0, len(uniq), 25):
    chunk = uniq[i:i + 25]
    q = '{ collections(first: 25, query: %s) { nodes { handle productsCount { count } } } }' % json.dumps(
        " OR ".join("handle:%s" % h for h in chunk))
    for nd in gql(q)["collections"]["nodes"]:
        counts[nd["handle"]] = nd["productsCount"]["count"]

lines = []
lines.append("")
nrows_total = sum(len(bl) for _, bl in batches)
lines.append("## §36.84 答案块第 10–41 批总账（%d 批 / %d 块脚本口径）：覆盖率 91 → 391 / 1,008" % (len(batches), nrows_total))
lines.append("")
lines.append("流水线固定为「10 个集合一批」：复制上一批脚本改 `BLOCKS` → `inspect` 三重自检（词数 40–60、handle 存在、已有块跳过、定性块用正则 `\\d` 断言零数字、数字块行数从 CSV 实读）→ `apply`（`metafieldsSet`，`userErrors` 必须 `[]`）→ 清空 `HTTPS_PROXY`/`HTTP_PROXY` 后直连 storefront 分片核验（每片 5 个）→ `scan_answer_block_state.py` 重扫真值。")
lines.append("")
lines.append("两套 note 口径（自 batch 23 起固定）：")
lines.append("")
lines.append("- 数字块：`Inches unless stated, cm in brackets. Source: ReeWii Open Data, <table> (<N> rows, v2.4.0, concept DOI 10.5281/zenodo.25243603), table page <page>; verified 2026-12-21.`")
lines.append("- 定性块：`Qualitative guidance, no dataset row. Source: ReeWii Open Data has no table covering this category (25 tables, v2.4.0, concept DOI 10.5281/zenodo.25243603); editorial answer, verified 2026-12-21.`")
lines.append("")
lines.append("| 批次 | handle | 商品数 | 依据表（行数） | 数据页 | 词数 |")
lines.append("| --- | --- | --- | --- | --- | --- |")

nrows = 0
for n, blocks in batches:
    for h, t, tb, pg in blocks:
        basis = "%s (%d)" % (tb, rows_of(tb)) if tb else "定性（无表）"
        page = pg if pg else "—"
        lines.append("| %d | %s | %d | %s | %s | %d |" % (n, h, counts.get(h, 0), basis, page, len(t.split())))
        nrows += 1

num_ct = sum(1 for _, bl in batches for h, t, tb, pg in bl if tb)
qual_ct = nrows - num_ct
lines.append("")
lines.append("**结构统计**：%d 批 / %d 块（脚本口径，实际新增 300，差额为「已有块跳过」重复指定），其中数字块 %d、定性块 %d；覆盖真值 **391 / 1,008（38.8%%）**，无块集合 627 个。" % (len(batches), nrows, num_ct, qual_ct))
lines.append("")
lines.append("**过程要点（只记踩过的坑）**：")
lines.append("")
lines.append("- Shopify 页面缓存：首抓 `probe=False`、`note=True` 时先重抓一次再判定（`seasonal-lighting` 首次即此类假阴性），30 秒后重抓转 True。")
lines.append("- HTML 转义：正文撇号在 HTML 里变成 `&#39;`，精确匹配会假阴性（`artificial-flowers` 的 `arm's length`），探针句一律取不含撇号/引号/破折号的纯字母片段。")
lines.append("- 一次性超时：`led-strip-lights` 单 handle read timeout，改用 `slice 1 2` 单跑即过；一次核验超过 5 个 handle 会撞工具超时，必须分片。")
lines.append("- 词数被拒写：`kitchen-fixtures` 首版 36 词被自检拦下，补一句「shut the supply off at the valve rather than the main」到 48 词才放行。自检放行后 `apply` 全部 `userErrors: []`，无一次部分写入。")
lines.append("- batch 38 的 `apply` 被打断（工具超时），复查 10 个 handle 全部 `block=EXISTS`，确认实际写入成功且无重复写——**超时不等于失败，先查再重试**。")
lines.append("")
lines.append("**同期其它动作**：")
lines.append("")
lines.append("- GitHub `REEWII-hub/reewii-open-data` 的 `validate` 工作流在 commit `2151b21` 失败，注解「JSON 镜像与 CSV 不一致」。根因是 `data/lighting-placement.json` 由另一路径写成浮点（`36.0`），而 `scripts/build.mjs` 规范输出整数（`36`），CI 第三步 `git status --porcelain data/*.json` 要求跑完 build 无改动。修复：本地跑 `node scripts/build.mjs` 重建 25 个镜像、`python scripts/validate.py` 全绿后提交 `40fe6e4`，re-run 后 validate ✅ 16s、pages-build-deployment ✅ 29s。")
lines.append("- Harvard Dataverse 副本仍停在 24 表 / 275 行 / 页面标题 v2.2.0，距今 25 表 / 287 行差 1 表 12 行（`lighting-placement`）。** blockage 已定性为账号身份错位，见 §36.85。**")
lines.append("")
lines.append("**脚本资产**：`scripts/write_answer_blocks_batch10.py` … `batch41.py`（32 个，inspect/apply 双模式）、`scripts/verify_b10_slice.py` … `verify_b41_slice.py`（分片核验）、`scripts/list_noblock_largest.py`（输出 `dist\\_noblock_top.txt`）、`scripts/scan_answer_block_state.py`（真值，当前首行 `collections 1008 | with answer_block 391`）。")
lines.append("")
lines.append("**下一轮开工点**：batch 42 候选按新排名取 `emergency-light-fixtures`(129)、`cookie-cutters-stamps`(129)、`tapestries`(127)、`chair-pads`(127)、`decorative-wreath-storage`(126)、`balloons-foil`(126)、`outdoor-and-garden-fire-pits-and-grills`(125)、`holiday-decorations`(125)、`diffusers-and-oils-oil`(125)、`comforter-and-bedding-sets`(125)；`big-sale`/`on-sale-now`/`sale`/`new-in`/`other`/`w5281-product` 属活动与垃圾句柄，永久排除。")
lines.append("")
sec = "\n".join(lines)
print(sec[:800])
print("...")
print("chars:", len(sec), "rows:", nrows)
if MODE != "write":
    print("(dry run)")
    sys.exit(0)

old = io.open(LEDGER, encoding="utf-8").read()
if "## §36.84" in old:
    print("already present, abort")
    sys.exit(0)
with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as fh:
    fh.write(sec)
print("appended:", len(sec), "bytes")
