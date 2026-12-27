# -*- utf-8 -*-
import io, os
LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
TXT = u"""
## §36.133 2026-12-26 法律/服务/季节页补 FAQPage：12 + 4 页上线，pages 覆盖 106 → 122 / 127

**背景**：127 个 /pages/* 里 21 个只有 WebPage 节点、没有 FAQPage，其中退款、配送、条款、联系、批发、免费设计服务、四季灵感页正是 AI 被问「能不能退 / 多久到 / 怎么批发」时最该命中的落地页。

**做法**
1. `data/pages_faq.json`：为 12 页各写 5 问，答案逐条对齐页面正文口径（先抓 refund / shipping / terms / legal-notice / about / bulk-order / design-service / b2b / privacy 正文再写，不凭印象）：
   - 退款：30 天自签收起算、退货前须先联系、故障/损坏/错发由我们承担退运费、收到退货后 5 个工作日退回原支付方式、须保留全部原包装与五金。
   - 配送：1–3 工作日处理 + 3–7 工作日运输（合计 4–10）、全美免运费无门槛、大件货运预约、White Glove 可入室组装并带走包装（不做上墙/防倾倒件）、跟踪号 48 小时内才激活、下单前要量门洞/走廊/楼梯转角/电梯。
   - 条款：发货确认才成立合同、价格不含销售税按地址计算、账号安全归客户、色差与天然材料差异不属瑕疵。
   - 法律声明：运营主体、4388 Shirley Avenue El Monte CA 91731、+1 (213) 556-7756、客服周一至周日 8:30am–10:30pm PT、商标图像不得转载、投诉先邮件。
   - 联系：sale@reewii.com / 电话 / 表单三条通道、发货地、改地址与取消的时点、退换与索赔都从邮件开始。
   - About：品类、时效、尺码数据来源（ADA / CPSC / NKBA / IRC + 自有标准，25 表 287 行 CC BY 4.0）、免费设计服务 3 个工作日。
   - 批发：注册字段（含税号）、四类业务身份、审核后才能看批发价、审批后可用 bulk order 的 SKU / CSV（≤100 行）。
   - 隐私选择：退出的是「定向广告共享」、GPC 信号视为该浏览器/设备的退出请求、不退订删除历史数据、必要 cookie 仍保留。
2. `scripts/add_pages_faq.py`：复用 `add_style_faq.py` 的 snippet 与数据契约，给 8 个模板挂 `rw_style_faq`（page.legal / contact / about-us / content / bulk-order / b2b-registration / interior-design-service / seasonal），一次 themeFilesUpsert 9 文件、userErrors 空。
3. `data/seasonal_faq.json` + `seasonal_faq_flat.json`：winter / spring / summer / fall 各 5 问（换季只换三层织物、加热毯安全、床品分层、餐桌花器 ≤12 in、门廊收纳 36 in、夏季遮阳与伞座 50–70 lb、秋季配色只用一个锈色……），挂 4 个季节模板并写元字段。

**校验**（storefront 直连，带 cb）
- `add_pages_faq.py --verify`：12/12 PASS（可见 5 = schema 5 = 期望 5，顺序一致）。
- `verify_seasonal_faq.py`：4/4 PASS。

**累计**：pages 有 FAQ 的 122 / 127；只剩 5 个非问答型页面（llms-txt 机器可读页、open-data-changelog 版本变更、apartment-furniture-clearance-chart、ada-vs-design-guideline-clearance、lighting-placement）——后三个是长文/数据页，加 FAQ 前需要先读正文避免与表格结论冲突，留作下一轮。
"""
with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(TXT)
print(os.path.getsize(LEDGER))
