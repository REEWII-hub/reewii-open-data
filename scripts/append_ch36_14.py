# -*- coding: utf-8 -*-
"""Append section 36.14 (Substack, site #11) to the ReeWii outbound-link ledger."""
import io, os, sys

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

ANCHOR = "后台界面已英文，后续自动化定位文案要换成 `Delete this page` / `Rename this page` / `Change URL` / `SEO settings` / `ADD IMAGE/VIDEO` 这套英文字串。"

SECTION = """

---

## 36.14 第 11 站 Substack（DA 92）：publication 建站 + 25 条 dofollow 上线

### 36.14.1 账号与 publication

- 登录邮箱 `reewiiin@gmail.com`（三个 i），Substack `user_id 586088079`，显示名 `ReeWii`
- publication 子域 `https://reewiiin.substack.com`（由邮箱前缀决定，注册后不可改）
- 设置项（`/publish/settings#basics-settings`）：名称 `ReeWii Open Data`、语言由「简体中文」改为 `English`、描述 `Free furniture and appliance sizing tables for real homes - 24 open datasets on clearance, fit and layout, published by TREELEN INTERNATIONAL LIMITED, Hong Kong.`
- 创建向导四步，全部点「跳过」即可走完：导入邮件列表（CSV/XLSX/TXT 上传区 → 跳过）→ 邀请朋友邮箱（跳过）→ 兴趣分类（选「科技」→ 继续）→ 推荐订阅（`订阅 N 并继续` / `跳过`，选跳过）→ 末页「完成」

### 36.14.2 编辑器实操：三个必须记住的坑

**坑 1（决定性）：CF_HTML 剪贴板进不去 ProseMirror。**
用 PowerShell（`-STA`）把带 `Version:0.9 / StartHTML / EndHTML / StartFragment / EndFragment` 头的 HTML 片段写进剪贴板 `HTML Format` + `UnicodeText` 双格式，Chrome 里 `ctrl+v` 到正文：文本进了、`<h2>` 与 `<a href>` **全丢**，只剩纯文本。结论：Substack 正文**不能靠粘贴 HTML 批量建链接**，链接必须用编辑器 UI 一条一条加。

**坑 2：点完 `Link` 按钮后焦点在按钮上，`ctrl+k` 会打到 Chrome 地址栏。**
正确节奏（每一条链接一轮）：

1. `performSecondaryAction(460, 'set_focus')` —— 把焦点打回正文（`click(460)` 不可靠，点击落点会改光标，且被链接悬浮条吞掉）
2. `pressKey('ctrl+End')` → `pressKey('Return')` —— 到文末新建一段
3. `pressKey('ctrl+k')` 打开链接弹窗（两个输入框 `Enter text…` / `Enter URL...` + 弹窗内的 `Link` 按钮）
4. 用树里解析出的索引 `setValue(锚文本)` → `setValue(URL)` → `click(弹窗 Link)`

弹窗内 `Link` 按钮的索引必须取**树里最后一个** `button "Link"` 匹配，前面的那个是工具栏的 Link。

**坑 3：AX 对长正文虚拟化，不能用 AX 节点数清点链接。**
正文超过一屏后，`hyperlink` 节点只暴露视口内那几条（有时只 2 条），`edit` 的 Value 却是全文。判断"25 条是否都在"**只能发布后抓线上 HTML**。

**正文拼装方式**：先粘贴纯文本 head（intro / `WHAT IS INSIDE` / 三条 bullet / `THE 24 TABLES`）→ 用 Ctrl+K 逐条插 25 条锚文本链接（每行一条）→ 再粘贴纯文本 tail（`FULL DIRECTORY` / `HOW TO USE AND CITE IT` / `WHO PUBLISHES IT`，含 TREELEN 注册名与香港地址）。

### 36.14.3 发布

`Continue`（Identifier `publish`）→ 发布面板：可见性 `Everyone`、评论 `Everyone`、**不勾** `Send via email and the Substack app` → 点 `Send to everyone now` → 弹「加订阅按钮」问询 → 点 `Publish without buttons` → `Published at 19:34`。

- 线上地址 `https://reewiiin.substack.com/p/24-furniture-sizing-tables-free-to`
- 标题 `24 Furniture Sizing Tables, Free to Use and Cite`；副标题 `The clearance, fit and layout numbers behind ReeWii Open Data, published under CC BY 4.0.`

### 36.14.4 线上实测（`curl.exe -x http://127.0.0.1:7890`）

| 指标 | 结果 |
| --- | --- |
| HTTP / 体积 | `200` / 109,103 B |
| `<a href="https://reewii.com...">` | **25 条，25 唯一**（24 表 + `/pages/open-data`） |
| `rel="nofollow"` | **0**（整页 0 处） |
| `TREELEN INTERNATIONAL LIMITED` | 7 次 |
| `33 Mong Kok Road` | 2 次 |
| canonical | `https://reewiiin.substack.com/p/24-furniture-sizing-tables-free-to` |

### 36.14.5 站内接入（sameAs / mirrors）

- 白名单：`python scripts\\patch_allow_host.py .substack.com` → `put: 200`
- sameAs：`python scripts\\shopify_sameas_add_netlify.py https://reewiiin.substack.com` → `put: 200`
- mirrors：`python scripts\\shopify_page_add_mirror.py "https://reewiiin.substack.com" "Substack" "24 sizing tables as one long-form post, published by TREELEN INTERNATIONAL LIMITED, with every table linked in plain HTML."` → `put ok len 51915 linked: True`
- 线上核验 `check_sameas_live.py`：**sameAs 28 条**，含 `https://reewiiin.substack.com`

### 36.14.6 口径更新

镜像层由 10 站 → **11 站**，dofollow 总量 **250 → 275 条**（每站 25 条）。Substack 是当前镜像层里 DA 最高的免费站（DA 92），且正文链接为 dofollow，优先级应排在 Strikingly / Weebly 之前。

**留给下次的三件事**：① Substack 目前只有一篇，可再补 2-3 篇分主题长文（每篇带同一套 25 条），但注意同域重复链接对权重的边际贡献递减，建议改成"每篇带 5-8 条 + 指向总目录"；② publication 子域写死 `reewiiin`，若要更像品牌可考虑绑自定义域名（需 DNS）；③ Substack 正文是纯文本段落，`THE 24 TABLES` 等小标题是普通段落而非真 heading，若在意语义结构可在编辑器里给这几行套 Heading 样式。
"""

def main():
    raw = open(LEDGER, encoding="utf-8").read()
    assert ANCHOR in raw, "anchor not found"
    assert "36.14" not in raw, "section 36.14 already exists"
    new = raw.rstrip("\n") + SECTION.rstrip("\n") + "\n"
    with io.open(LEDGER, "w", encoding="utf-8", newline="") as f:
        f.write(new)
    print("ok bytes=", os.path.getsize(LEDGER))

if __name__ == "__main__":
    main()
