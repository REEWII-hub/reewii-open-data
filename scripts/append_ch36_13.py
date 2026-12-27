# -*- coding: utf-8 -*-
import io, os, sys

P = r'C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md'
ANCHOR = '挂起前站点页面为：Home、Partnership、Temp（空白）。'

CH = '''

### 36.13 收口：Temp 与 Partnership 一并删除，站点收缩为单页纯目录，并发布上线

**背景**：上一节停在「Temp 空白页待删、Partnership 待定处置」，且删除动作都没点发布，线上还是 252,792 B 的旧版。

**动作 1 - 删 Temp**。按 36.12 的三步法：点 Temp 行齿轮（URL 变为 `/temp` 即确认选中）→ 重新取树，「删除此页面」落到 group `1169` → 点它 → 弹窗读到 `确定删除 "Temp" 页面？请注意，所有页面内容将会被删除。` → 点「确定」。删除后左侧页面变为 Home / Partnership。

**动作 2 - 删 Partnership**。判断依据：该页三张卡（行业领先企业 / 学术研究机构 / 政府支持单位）描述的是我们并不存在的合作方，FAQ 还是中文，且按钮全是 `javascript:void(0)`。改成英文说明页要删两个版块再插文本块，成本高于收益；而首页已含实体段（TREELEN + 香港地址）、许可声明（CC BY 4.0）和 25 条目录链接，站点不缺「实体说明」这一层。所以直接删。同样三步法：点齿轮（URL 变 `/partnership`）→ 重新取树 → 点 group `1169` 的「删除此页面」→ 弹窗读到 `确定删除 "Partnership" 页面？` → 点确定。

**这一步踩到的新坑**：弹窗里的「确定」按钮（当时索引 `1491`）在点击瞬间报 `ELEMENT_INVALID: UIA_ELEMENTNOTAVAILABLE`。**但删除其实已经生效** —— 重新 `getState({disableDiffing:true})` 后，左侧只剩 Home，弹窗已消失，页面标题回到 `ReeWii Open Data`。教训：删除/发布这类写操作报元素失效时，先重取全量树确认结果，**不要重放点击**，否则可能误删下一张页。

**动作 3 - 发布**。点左侧「发布」（group 含文本「发布」）→ 约 5 秒后弹「正在使用的付费功能（商城—销售多款商品）」→ 按老办法用截图坐标 `click([429,638])` 点「上线免费版网站」（AX 索引点击会 `STALE_ELEMENT`）→ 8 秒后弹出「已发布 / 太棒了！你的网址是: https://reewii-open-data.mystrikingly.com」→ 点右上 `×` 关闭。

**动作 4 - 顺带把后台界面语言切英文**。左侧「简」按钮 → 语言列表 → `EN ENGLISH`。切换后整站后台变英文（`Delete this page` / `Rename this page` / `SAVE` / `ADD IMAGE/VIDEO`），页面结构不变，Home 页 25 条链接完好。**注意：这只改后台语言，线上页脚的 Strikingly 强制 cookie 提示条仍为中文**（`Cookie的使用 / 我们使用cookies来确保流畅的浏览体验 / 了解更多`），那是平台模板文案，与界面语言无关，免费版改不了。它由 JS 注入、不在索引正文里，判定为可接受残留。

**线上实测（`check_strikingly_v4.py`，走 `-x http://127.0.0.1:7890`）**

| 项目 | 结果 |
|---|---|
| 首页 | 200 / **201,937 B**（旧版 252,792 B，差额=四个子页 + 五项导航的模板负担） |
| 指向 reewii.com 的链接 | **25 条 / 25 个唯一目标**，`nofollow` **0** |
| `¥` / 「立即购买」/ `Sunnyvale` | 0 / 0 / 0 |
| `TREELEN INTERNATIONAL LIMITED` | 6 次 |
| 香港地址串 `33 Mong Kok Road, Mong Kok, Kowloon, Hong Kong` | 2 次 |
| 中文业务文案 | 0（仅剩平台 cookie 条 1 处「了解更多」） |
| 站内路径 | `/`、`/home` |
| `/data` `/partnership` `/updates` `/about` `/temp` | **全部 404** |

**当前站点形态**：单页纯目录 —— 标题 `ReeWii Open Data - Mirror Directory`，一段英文数据集说明（24 表 / 275 行 / CC BY 4.0 / 指向 `reewii.com/pages/open-data` 总目录），正文 24 条 + 总目录 1 条 = 25 条 dofollow，一级导航只有 Home，页脚 © 声明含 TREELEN。无商城、无中文、无假合作方、无空白页。

**留给下次的两件事**：① 若要给 Strikingly 加第二张内容页，只能是英文实体/dataset 说明（写 TREELEN 注册信息、许可、DOI 三件套，并带 3 条指向 reewii.com 的链接），别再碰平台模板；② 后台界面已英文，后续自动化定位文案要换成 `Delete this page` / `Rename this page` / `Change URL` / `SEO settings` / `ADD IMAGE/VIDEO` 这套英文字串。
'''

with io.open(P, 'r', encoding='utf-8') as f:
    s = f.read()

assert ANCHOR in s, 'anchor missing'
assert '36.13' not in s, 'ch36.13 already exists'

s = s.rstrip('\n') + CH
if not s.endswith('\n'):
    s += '\n'

with io.open(P, 'w', encoding='utf-8', newline='\n') as f:
    f.write(s)

print('ok bytes=', os.path.getsize(P))
