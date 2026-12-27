# -*- coding: utf-8 -*-
import io, sys, os

P = r'C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md'
anchor = '- 站内 `sameAs` 与 `/pages/open-data` 的 mirrors 里记录的是**根域** `https://reewii-open-data.mystrikingly.com`，slug 变动不影响这两处，无需重写。'

CH = '''
### 36.12 子页处置：删掉 AI 中文模板页，站点回归纯目录

**为什么不再补内链，而是删。** 逐个点进去看过后，四个子页的真实内容是 AI 建站自动生成的中文模板：

| 页面 | 实际内容 | 结论 |
|---|---|---|
| Data | 「家具与空间数据类别」三张中文卡（家具尺寸数据 / 房间空间信息 / 空间与家具配合）+「免费下载家具与空间数据集」+「数据使用指南」（3 条链到 `mystrikingly.com/blog/*` 的假文章） | 全中文、按钮全是 `javascript:void(0)` 假链接 |
| Partnership | 「合作伙伴与支持机构」三张中文卡（行业领先企业 / 学术研究机构 / 政府支持单位）+ 中文 FAQ 三问 | 内容是我们没有的合作方，属于编造 |
| Updates | 中文模板页 | 无内容 |
| About | 中文模板页 | 无内容 |

四条页面**一条指向 reewii.com 的链接都没有**，所以「给它们补 6 条内链」在权重上是零增量（同一域名、同一批目标 URL，重复链接不计权），反而会留下四张低质薄页。结论：删，站点回到「一个内容扎实的目录页」。

**已删三个**：Data、Updates、About。删除确认框文案是 `确定删除 "X" 页面？请注意，所有页面内容将会被删除。`

**踩到的坑（重要）**：左侧页面列表在每次删除后会重排，AX 索引整体漂移。如果在同一个操作里连点「页面齿轮 → 删除此页面」，第二次点击会落到重排后的「添加新页面」上 —— 实测因此误建了一个空白页（默认名「新页面 3」，被临时改成 `Temp`）。正确姿势是**分三步、每步之间重新取一次树**：

1. 点该页行的齿轮（选中该页，同时左侧出现「重命名该页面 / 更改网址 / SEO 设置 / 删除此页面」）；
2. 重新 `getState`，从新树里取「删除此页面」的当前索引再点；
3. 弹窗出现后**先读弹窗里的页面名**，确认是目标页再点「确定」。

**尚未处理的**：Partnership 页仍在（三张中文假合作方卡片 + 中文 FAQ），待定处置为「清空版块后写入一段英文的 dataset/entity 说明」或「直接删除」。当前会话在删除 Temp 这一步被浏览器控制挂起（`Wait for explicit user resume` / `CU request lost control; dispatch_replay_safe=false`），需用户恢复后才能继续。挂起前站点页面为：Home、Partnership、Temp（空白）。
'''

with io.open(P, 'r', encoding='utf-8') as f:
    d = f.read()

if anchor not in d:
    print('ERR: anchor not found')
    sys.exit(1)
if '### 36.12 子页处置' in d:
    print('SKIP: already present')
    sys.exit(0)

if not d.endswith('\n'):
    d += '\n'
d += CH

with io.open(P, 'w', encoding='utf-8', newline='\n') as f:
    f.write(d)

print('appended | bytes', os.path.getsize(P))
