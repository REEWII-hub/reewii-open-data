# -*- coding: utf-8 -*-
import io, sys, os

P = r'C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md'

anchor = '若以后要清，进文本框把光标放到该行行首按两次 `BackSpace` 即可。'

CH = '''
### 36. Strikingly 首页清理（第 10 站收尾）

### 36.1 为什么要清

Strikingly 这一站上线时用的是 AI 自动建站出的一套中文模板，除了我们粘贴进去的「数据介绍」版块（25 条 dofollow），还留着三块不相干的东西：顶部中文大横幅「公司简介横幅」、带 3 个 ¥ 标价商品卡的「数据集展示」（免费版商城橱窗）、以及写着美国地址和 415-111-2233 的「联系我们」。一个只做数据镜像的公开页面上挂着假地址和人民币标价，对实体一致性是负分，所以清掉。

### 36.2 删掉「公司简介横幅」

- 左侧「版块」列表选中该行 → 该行右侧的 `×` → 弹「请确认是否删除版块？」→ 「确定」。
- 删除后左侧列表 4 条 → 3 条（数据集展示 / 数据介绍 / 联系我们），页面顶部大图与中文主标题一并消失，直接从站点导航进入 H1。

### 36.3 删掉「数据集展示」（商城版块）

- 同样选中该行 → `×` → 这次弹的是「你确定要删除网站的商城版块吗？系统会保存所有设置和商品信息，方便删除后再次添加该版块！」→ 「确定」。
- 结果：3 个 ¥ 商品卡（家具尺寸数据集 ¥93.00 / 房间空间数据集 ¥99.00 / 综合数据集 ¥85.00）整块移除；左侧一级菜单里的「商城」自动变回「添加商店」，说明商城橱窗已彻底下线。
- 列表剩 2 条：数据介绍（H1 + 25 条链接）、联系我们。

### 36.4 「联系我们」的 `×` 点不到，先留着

- 该版块未选中时，左侧列表行只在鼠标悬停时才渲染 `×` 与齿轮，AX 树里只暴露「数据介绍」那一行的 `×`（点它会误删链接版块），所以没敢盲点。
- 该版块内容仍是模板原样：中文标题「联系我们」、`123 Sunnyvale Rd, San Jose / California, United States`、`星期一至星期五 10am-5pm，星期六 1pm-5pm`、`415-111-2233`、中文占位表单（名字/邮箱/留言/提交），另嵌了一张 San Jose 的 Google 地图 iframe。
- 处置口径（下次进编辑器直接照做）：优先「隐藏/显示版块...」把该版块设为隐藏（`combobox` 由「显示」改「隐藏」→ 点「保存」），比删除更稳，也不用碰 `×`；如果改为保留，则必须把标题改成 Contact、地址换成 `TREELEN INTERNATIONAL LIMITED, 33 Mong Kok Road, Mong Kok, Kowloon, Hong Kong`、电话删掉、表单换成 `sale@reewii.com`，不能让假地址留在页面上。

### 36.5 当前状态：编辑器已保存，**尚未发布**

- 编辑器左上角状态是「已保存」，但左下「发布」按钮带红色 `!`，说明改动只在草稿里。
- 线上抓取（走 7890 代理）仍是旧版：**200 / 347,512 B**、`href` 指 reewii.com 25 条 / 25 唯一、`nofollow` 0、页面上 `¥` 3 处、「立即购买」3 处、`TREELEN` 0 次、`联系我们` 仍在。
- 发布动作本身没做，是因为浏览器自动化在这一步被 `Wait for explicit user resume` 挂起（窗口在、标题是 Strikingly，但 gcu 判定需要用户点一次继续），连续三次调用都是同一报错。等用户恢复后只需：点「发布」→ 弹「正在使用的付费功能」→「上线免费版网站」→ 等 `!` 消失，然后复测。

### 36.6 发布后要复测的四项

1. HTTP 200 与字节数（预期从 347,512 B 掉到 30 万 B 以下，商品卡与横幅的 DOM 都消失）。
2. `href` 指 reewii.com 仍为 25 条 / 25 唯一目标，`nofollow` 0 —— 清理不能把链接删掉。
3. `¥` 与「立即购买」应为 0。
4. 「联系我们」若已隐藏，页面里不应再出现 `415-111-2233` 与 `Sunnyvale`。

### 36.7 仍未英化的部分（记着，别忘）

- 顶部站点导航五项仍是中文：首页 / 数据资源 / 合作与支持 / 新闻与更新 / 关于我们。改导航等于改 5 个页面名，走「页面 → 重命名该页面」逐个改，属于收益低、动作多的活，排在发布之后。
- 页脚仍是「©2026 - 使用 Strikingly 制作」，可在页脚编辑框里改成 `©2026 ReeWii Open Data. A data program of TREELEN INTERNATIONAL LIMITED.`
'''

try:
    with io.open(P, 'r', encoding='utf-8') as f:
        d = f.read()
except FileNotFoundError:
    print('ERR: ledger not found')
    sys.exit(1)

if anchor not in d:
    print('ERR: anchor not found')
    sys.exit(1)
if '### 36. Strikingly 首页清理' in d:
    print('SKIP: chapter 36 already present')
    sys.exit(0)

if not d.endswith('\n'):
    d += '\n'
d = d + CH

with io.open(P, 'w', encoding='utf-8', newline='\n') as f:
    f.write(d)

print('appended | bytes', os.path.getsize(P))
