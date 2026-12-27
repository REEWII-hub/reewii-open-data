# -*- coding: utf-8 -*-
import io, sys, os

P = r'C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md'

anchor = '- 页脚仍是「©2026 - 使用 Strikingly 制作」，可在页脚编辑框里改成 `©2026 ReeWii Open Data. A data program of TREELEN INTERNATIONAL LIMITED.`'

CH = '''
### 36.8 三轮发布收尾：实体段、地图、表单、导航全部英化

**第一轮**（删版块）发布后复测：200 / **252,163 B**，`href` 指 reewii.com 仍 25 条 / 25 唯一，`nofollow` 0，`¥` 0 处，「立即购买」0 处 —— 商城橱窗与中文大横幅在线上消失。

**第二轮**（联系方式英化）做了这些：
- 点地址块弹出「联系方式」侧栏，四个字段一次改完：地址 `TREELEN INTERNATIONAL LIMITED, 33 Mong Kok Road, Mong Kok, Kowloon, Hong Kong`、工作时间 `Monday to Friday, 9:00-18:00 HKT`、电话**清空**、邮箱 `sale@reewii.com`。
- 地址一改，内嵌的 Google 地图 iframe **自动跟着变**：`https://cn.strikingly.com/c/apps/google_map?loc=...` 的参数被写成新地址，地图落到「凯途发展大厦 香港九龙旺角旺角道33号」—— 等于白捡一个指向注册地的地理坐标信号。
- 点表单任意字段弹出「表单设置」面板，一次改完：表单名 `Contact`、名字标签 `Name`、邮箱标签 `Email`、留言标签 `Message`、提交按钮 `Send`、感谢语 `Thanks. Your message has been sent.`、收信邮箱 `sale@reewii.com`。面板的保存按钮在滚动区底部，`PageDown` 两次后才在 AX 树里暴露。
- 页脚 `(c)` 换成 `©`：`© 2026 ReeWii Open Data. A data program of TREELEN INTERNATIONAL LIMITED.`

**第三轮**（导航英化）用「页面 → 管理页面」这一处入口批量改名，比在大纲里逐个点省事：
- 进入方式：左侧「页面」下拉 → 「管理页面」→ 左侧变成页面清单，每行右侧有齿轮。
- 单页改名三步：点该行齿轮（选中页面，同时显示它的 URL）→ 点「重命名该页面」→ 行内出现输入框 → 写入 → 点绿勾。
- 结果：`首页 → Home`、`数据资源 → Data`、`合作与支持 → Partnership`、`新闻与更新 → Updates`、`关于我们 → About`。**改完名字 Strikingly 会自动把 slug 一起改掉**（`/1 → /data`、`/2 → /partnership`、`/3 → /updates`、`/4 → /about`），旧号段 URL 不再存在。

**发布链路的一个坑**：点「发布」有时只触发保存（左上角闪「正在保存……」），不弹发布框。要等保存完再点一次；弹出「正在使用的付费功能」后，绿色「上线免费版网站」按钮用 AX 索引点击会报 `STALE_ELEMENT`，改用截图坐标点击 `[429,638]` 一次成功。

### 36.9 最终线上状态（走 7890 代理实测）

首页 `https://reewii-open-data.mystrikingly.com/`：
- 200 / **252,792 B**（首版 347,512 B，删版块后一路降到这个数）
- `href` 指 reewii.com **25 条 / 25 唯一目标**，`nofollow` **0**
- `¥` **0**、「立即购买」**0**、`Sunnyvale` **0**、`415-111-2233` **0**
- `TREELEN INTERNATIONAL LIMITED` 出现 **6 次**，`33 Mong Kok Road, Mong Kok, Kowloon, Hong Kong` 出现 **2 次**
- 中文导航项 0 处，`Home / Data / Partnership / Updates / About` 五项全在

四个子页（均 200，但正文由 JS 注入，抓到的 HTML 里没有 reewii.com 链接）：`/data` 285,705 B、`/partnership` 261,512 B、`/updates` 357,675 B、`/about` 269,745 B。它们属于模板自带的介绍页，目前**没有挂任何指向 reewii.com 的链接**，是纯导航骨架。

### 36.10 留给下次的两件事

1. 四个子页要么补一句实体段落并挂两三条内链（指向 `/pages/open-data` 与对应数据页），要么直接删掉，避免留下四张没有出链的薄页。判断依据：现在它们对主站既不带权重也不带流量，属于可有可无。
2. 首页那句 `© 2026 ...` 已英化，但 Strikingly 底部的 `CREATE A SITE WITH Strikingly` 品牌条是免费版强制展示，去不掉。

### 36.11 这一站对整体口径的影响

- 镜像站数量不变（第 9 站），但它的质量从「带商城橱窗和假地址的中文模板页」变成「全英文、实体信息完整、25 条 dofollow 的目录页」。
- 站内 `sameAs` 与 `/pages/open-data` 的 mirrors 里记录的是**根域** `https://reewii-open-data.mystrikingly.com`，slug 变动不影响这两处，无需重写。
'''

with io.open(P, 'r', encoding='utf-8') as f:
    d = f.read()

if anchor not in d:
    print('ERR: anchor not found')
    sys.exit(1)
if '### 36.8 三轮发布收尾' in d:
    print('SKIP: already present')
    sys.exit(0)

if not d.endswith('\n'):
    d += '\n'
d = d + CH

with io.open(P, 'w', encoding='utf-8', newline='\n') as f:
    f.write(d)

print('appended | bytes', os.path.getsize(P))
