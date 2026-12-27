# -*- coding: utf-8 -*-
"""追加 §36.85：Harvard Dataverse 副本卡点（账号身份）取证与处置。"""
import io, sys

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

sec = """
## §36.85 Harvard Dataverse 副本卡在「账号身份」：自助通道穷尽，仅剩工单 #436812

**目标口径**：`doi:10.7910/DVN/QESCI5`（datasetId 14559893、versionId 789025、集合 `dataverse/reewii` id 14559892）当前是 **v1.0 / 25 文件 / 24 表 275 行**，页面标题仍写 v2.2.0、Notes 里 Zenodo 仍是旧 concept `10.5281/zenodo.25290889`；需升到 **25 表 287 行**（补 `lighting-placement` 12 行、其余 24 表同步），并改指 concept DOI `10.5281/zenodo.25243603`。

**卡点根因**：当前登录账号 username `ReeWiibrand`（id 114379、displayName `reewii liu`、email `reewiin@gmail.com`、token `465b3d9a-…`、superuser false）对该数据集 `canEditDataset=false`，写入一律 403 `You do not have permission to edit this dataset.`。该数据集 metadata 里 depositor 与 datasetContactName 都是 `ReeWii Open Data`，dateOfDeposit 2026-12-17 —— **12-17 存缴时用的是另一个账号**，与现在能登进去的账号不是同一个。

**五路取证（全部做过、全部做不通）**：

1. 邮箱重置：向 `passwordreset.xhtml` 提交 `reewiin@gmail.com`（含 `ReeWiin@`、`REEWIIN@` 大小写变体），页面均回 `Password Reset Initiated`，但收件箱 **零新增邮件** → 该邮箱下只挂 ReeWiibrand 一个账号，大小写不区分。
2. `brandshopsale@gmail.com`（TREELEN）：`in:anywhere subject:Dataverse` 全盘只命中 1 封，即今天 12:20 走 Google OAuth 产生的「您与 Harvard Dataverse 共享了一些 Google 账号数据」通知；**从未收到建号信或重置信** → 该邮箱根本没有 Dataverse 账号。
3. `reewiin@gmail.com` 全量检索：22 条命中、去重 11 封，12-17 只有三条（15:06 GitHub「A third-party OAuth application (Harvard Dataverse) authorized」、15:28「Request to add organization: TREELEN」、15:57 OpenAIRE 工单），**没有 12-17 的建号欢迎信**；建号欢迎信只有今天 11:11 那封（ReeWiibrand）。
4. OAuth 逐身份试登（全部回调报 `Sorry, signup for new accounts using … authentication is currently disabled.`）：GitHub（REEWII-hub）、Google 四个身份 `reewiin@` / `brandshopsale@` / `boyserve@`(YES NEAT) / `iaiwasale@`(QIHAO LIU)；ORCID 侧报 `We could not find an ORCID iD associated with the email: reewiin@gmail.com`。
5. 枚举探测：`/api/users/{identifier}` 对非超管一律 404（含 root），无探测力；`/api/users/:me` 的 `userIdentifier` 为空。

**结论**：12-17 存缴账号要么用的是 GitHub `…@users.noreply.github.com` 私有地址（因此任何以 reewiin 为关键词的重置都找不到它），要么 OAuth 绑定已被站方清理。**两条可读 Gmail 都不是它的注册邮箱**，自助通道已穷尽，不再重复尝试。

**已处置**：向工单 #436812（`https://help.hmdc.harvard.edu/Ticket/Display.html?id=436812`，回执发件人 `Dataverse user support via RT`）补发第二封英文邮件，主题 `Re: [hmdc.harvard.edu #436812] Ownership transfer request - doi:10.7910/DVN/QESCI5`，收件人 `support@dataverse.harvard.edu`，Gmail 已回显「邮件已发送」。正文列上述四条证据，并给三个可执行选项：(a) 给我方 id 114379 授 Admin；(b) 直接转移数据集所有权；(c) 告知原账号用户名、由我自助重置。同时写明目标版本口径（v2.4.0、25 表 287 行、concept DOI）。

**未采纳的替代路线**：新建 dataverse + 新 DOI 重传。会另起 DOI 打断现有引用链（Zenodo / GitHub / 站内 `llms.txt` 都指 QESCI5），用户此前未接受，须其明确改口才动。

**连带影响**：站内与 `/llms.txt` 仍保留「Dataverse 尚未刷新」标注，Dataverse 版本号与行数与 Zenodo 不一致；待 support 处置完、副本真正升到 v2.4.0 后再统一撤标。
"""

if "## §36.85" in io.open(LEDGER, encoding="utf-8").read():
    print("already present, abort")
    sys.exit(0)
with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as fh:
    fh.write(sec)
print("appended", len(sec), "chars")
