# -*- coding: utf-8 -*-
"""追加台账 §36.119.6：修巡检脚本 Zenodo 真值端点（静默回落）。"""
import io
import os

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

TEXT = """
### 36.119.6 修正：巡检脚本的 Zenodo 真值一直在静默回落（2026-12-24）

**症状**：连续三天定时任务都打印 `truth: version=2.4.0 (local-file)`，即版本真值来自本地 `dist/zenodo-version.txt`，而不是 Zenodo 线上最新版。本地文件不会自己变，等于版本这一项根本没在校验——线上发新版也照样 PASS。这是假绿灯。

**根因**：脚本用的是 `https://zenodo.org/records/<concept>/export/json`。该端点 HTTP 200 但返回体不是标准 JSON（服务端按文件下载输出），`json.loads` 抛 `JSONDecodeError: Expecting value: line 4 column 1 (char 3)`，被 `except` 吞掉后回落本地文件。因为异常被吞，日志里只表现为「正常的本地兜底」。

**实测可用端点**（代理 `127.0.0.1:7890`，2026-12-24）：
- `https://zenodo.org/api/records/25243603` → 200，8,039 字节，`id=25448057`、`doi=10.5281/zenodo.25448057`、`version=2.4.0`（concept 记录本身即指向最新版）
- `https://zenodo.org/api/records/25243603/versions/latest` → 同上
- `https://zenodo.org/api/records/25243603/export/json` → 404
- `https://zenodo.org/api/records/25243603/versions` → 404

**改动**（`scripts/check_version_consistency.py`）：
1. `truth_version()` 改走 `api/records/<concept>`，失败再走 `api/records/<concept>/versions/latest`，仍失败才回落本地文件；
2. 每次线上取值成功即**回写** `dist/zenodo-version.txt`，兜底文件不再长期陈旧；
3. docstring 写明 `export/json` 不可用、以及「静默回落等于没校验」这个坑。

**复跑结果**：`truth: version=2.4.0 (zenodo) | tables=25 rows=287` → **28 checked / 0 failed**，输出里第一次出现 `(zenodo)`。

**教训（写下来防止再犯）**：任何巡检脚本的「真值来源」必须把取数失败暴露出来，至少打 `WARN` 或直接非零退出；`except: 用本地兜底` 这种写法会把真值失效伪装成 PASS。以后加巡检项先验证真值真的来自线上。
"""

with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as fh:
    fh.write("\n" + TEXT)
print("appended §36.119.6 | size:", os.path.getsize(LEDGER))
