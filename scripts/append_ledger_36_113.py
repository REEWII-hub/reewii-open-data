# -*- coding: utf-8 -*-
"""追加 §36.113（93 条通用类文案差异化重写）。"""
import io, json, os

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
d = json.load(io.open(os.path.join(ROOT, "dist", "_generic_rewrite.json"), encoding="utf-8"))
lens = [len(x["text"].split()) for x in d]

sec = "## §36.113 通用类答案块差异化重写（93 条）：模板句全部退场\n\n"
sec += "| 项 | 数值 |\n|---|---|\n"
sec += "| 重写集合数 | %d |\n" % len(d)
sec += "| 词数区间 / 均值 | %d–%d / %.1f |\n" % (min(lens), max(lens), sum(lens) / len(lens))
sec += "| 写入元字段 | 186（answer_block + answer_note 覆盖写） |\n"
sec += "| 线上核验 | 93 / 93 PASS（两段：50 + 43） |\n\n"
sec += "做法：\n\n"
sec += "- 上一批 305 条里有 93 条落到「通用判据」，其中 60 条其实是「风格 × 房间」集合（glam / rustic / traditional / minimalist / farmhouse / shabby-chic / french-country / scandinavian / mid-century / industrial / boho × bedroom / living / dining / entryway / kitchen / small-space）。\n"
sec += "- 这 60 条改为按风格特征（饰面、线条、五金、涂装、腿部收分）与房间通行（床尾更衣通道、餐椅拉出、厨房双人错身、玄关开门余量）交叉生成，每条同时带一条该房间的实测动作。\n"
sec += "- 其余 33 条单品集合（保险柜、围栏、凉亭、遮阳篷、隐私屏、躺椅、手推车、首饰盒、香薰、隔断、工具五金、露营、手工、宠物、餐盒、塔吉锅、制冰机、打蛋头、床护栏、床垫底座、King 床品套、免费色卡、清仓、新年等）逐条手写，按各自使用场景给三条判据。\n"
sec += "- 落地 93 条全部 **40–59 词（均值 49.2）**，正文仍不含任何数字；note 口径与上一批一致（有相关测量表用 `no figure quoted here`，确无表用 `no dataset row`）。\n"
sec += "- 至此 1,008 个集合里 **996 个的答案块不再是模板句**，剩余 12 个为活动/垃圾集合，按名单排除。\n\n"

if "## §36.113" in io.open(LEDGER, encoding="utf-8").read():
    print("already appended")
else:
    with io.open(LEDGER, "a", encoding="utf-8") as fh:
        fh.write("\n" + sec)
    print("appended §36.113")
