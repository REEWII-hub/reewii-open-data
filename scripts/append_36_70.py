# -*- coding: utf-8 -*-
import io, sys

P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- \u00a736.70 -->"
s = io.open(P, encoding="utf-8").read()
if MARK in s:
    print("already appended"); sys.exit(0)

BLOCK = MARK + r"""
## §36.70 两个决策页推到 GitHub / Hugging Face（照引擎真正在读的地方下票）

**一、为什么这么做。** §36.69 记录了三引擎引用入口三分：ChatGPT 43 条直接引 `github.com/REEWII-hub/reewii-open-data`，Perplexity 41/42/45 的来源里同时出现 github 与 huggingface。既然这两个面是引擎实际读取的，那把两个新页放进这两处的 README，等价于在引擎必读的文件里加了一行「还有这两页」。

**二、GitHub。** `README.md` 3,694 → 4,489 字符，在 `## Links` 之前新增 `## Decision pages` 段，两条各带一句「先给答案」的引子再给链接：

- 公寓净空表：10×10 ft 房间放得下 full（R15 余 18 in），放不下 king（R13 要 124 in，只有 120 in）。
- ADA 对照页：餐桌边到墙 P05 的 42 in 对 P09 的 60 in，差 18 in；36 in 台面高出 ADA 902.3 的 34 in 上限 2 in（B01 vs C06）。

提交 `1b048db`（`6573b08..1b048db main -> main`），线上 raw 核验：4,489 字符、两条各 1 次。

**三、Hugging Face。** `hf/reewii-open-data/README.md` 同步加同两段（放在「Source repository / 镜像四处」之后），卡片 10,315 字符。经 `HfApi.upload_file` 推送（必须走 `HTTPS_PROXY=http://127.0.0.1:7890`，`huggingface.co` 直连超时），commit `93a25b9c04e78f0b176599ccb3111a48452bf17c`，线上 raw 核验 10,315 字符、两条各 1 次。

**四、没做的。** Kaggle 描述（4,691 字符，含 DOI 抬头与 Cite as）不再追加两页 —— 它的更新通道要重走 blob 上传 + UploadFile.token + 旧端点 JSON 提交，收益（Kaggle 在 42/45 只作来源之一）不抵风险，等下次数据版本一起改。

**五、一个判断记下来。** 站内入链解决「爬虫能不能发现」，外站 README 解决「引擎会不会当它是被引用过的实体」。前者快、后者慢但更硬。49/50 这种「引擎答了但没用我们」的题，缺的通常是后者 —— 所以两周后如果 49/50 仍未收录，下一步不是再加站内链接，而是把这两个页做成可被别人引用的东西（图表、可下载 CSV、可引用段落）。

**六、脚本**：`scripts\push_hf_decision_pages.py`、`scripts\verify_offsite_decision_pages.py`（GitHub 直连、HF 走 7890，一处一次核验）。
"""

s = s.rstrip("\n") + "\n\n" + BLOCK + "\n"
io.open(P, "w", encoding="utf-8").write(s)
print("appended, len now", len(s))
