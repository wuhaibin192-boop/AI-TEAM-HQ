#!/usr/bin/env python3
"""
AUTOMATE 演示样板：客户咨询 / 线索自动整理

输入一批杂乱的咨询文本（微信、小红书、邮件、评论等复制过来的原话），
自动完成四件事：
  1. 分类：询价 / 售后 / 合作 / 垃圾信息 / 待人工确认
  2. 提取关键信息：联系方式、预算、数量、时间要求、紧急程度
  3. 为每条咨询生成回复草稿（草稿需人工确认后再发送，本工具不自动发送）
  4. 生成按优先级排序的跟进清单

只用 Python 标准库，不联网、不调用任何付费 API。
演示数据全部为模拟数据。

用法：
  python3 demo.py                      # 用自带模拟数据，输出到 output/sample_report.md
  python3 demo.py --input 我的咨询.txt  # 用自己的文件（每条咨询之间用一行 === 分隔）
  python3 demo.py --input in.txt --output report.md
"""

import argparse
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

# 分类规则：顺序即优先级 垃圾 > 售后 > 合作 > 询价，避免投诉被误判成询价而漏处理。
CATEGORY_RULES = [
    ("垃圾信息", ["刷单", "兼职日结", "加微信领", "博彩", "贷款", "额度", "提现",
                  "发票代开", "免费领取", "点击链接", "免息"]),
    ("售后", ["退款", "退货", "坏了", "没收到", "打不开", "投诉", "维修",
              "质量问题", "不满意", "售后", "付了钱"]),
    ("合作", ["合作", "代理", "渠道", "批发", "供货", "联名", "转载", "授权",
              "直播分享", "distributor", "partnership"]),
    ("询价", ["多少钱", "价格", "报价", "怎么收费", "收费", "套餐", "想买",
              "想订", "订货", "预算", "方案吗", "price", "how much", "quantity"]),
]

URGENT_WORDS = ["尽快", "很急", "急", "今天", "马上", "立刻", "urgent", "asap"]

# 常见需求关键词；正式交付时会按客户行业定制这张表。
NEED_KEYWORDS = [
    "短视频代运营", "logo设计", "企业培训", "伴手礼", "包装", "packaging",
    "课程", "保温杯", "直播", "代运营", "设计", "培训",
]


@dataclass
class Inquiry:
    raw: str
    channel: str = "未知渠道"
    sender: str = ""
    category: str = "待人工确认"
    phone: str = ""
    email: str = ""
    wechat: str = ""
    budget: str = ""
    quantity: str = ""
    deadline: str = ""
    urgent: bool = False
    needs: list = field(default_factory=list)
    priority: str = "P3"
    reply_draft: str = ""
    next_action: str = ""


HEADER_RE = re.compile(r"^\[(?P<channel>[^\]]+)\]\s*(?P<sender>[^：:]{0,20})[：:]\s*(?P<body>.*)$", re.S)
PHONE_RE = re.compile(r"1[3-9]\d{9}")
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
WECHAT_RE = re.compile(r"微信[:：\s]*([A-Za-z][A-Za-z0-9_-]{5,19})")
BUDGET_RE = re.compile(r"(预算[^，。；]{0,12}|单价[^，。；]{0,12}|\d+(?:\.\d+)?\s*(?:万元|元|块))")
QUANTITY_RE = re.compile(r"(\d+)\s*(件|份|个|人|pcs|套|台)")
DEADLINE_RE = re.compile(r"(下周[一二三四五六日天]?|下个月|本周[一二三四五六日天]?|今天|明天|月底|年会)")


def parse_blocks(text):
    blocks = []
    for chunk in re.split(r"^===\s*$", text, flags=re.M):
        chunk = chunk.strip()
        if not chunk or chunk.startswith("#") or "以下咨询均为虚构" in chunk:
            continue
        blocks.append(chunk)
    return blocks


def classify(body):
    lowered = body.lower()
    for category, keywords in CATEGORY_RULES:
        if any(kw.lower() in lowered for kw in keywords):
            return category
    return "待人工确认"


def extract(inq, body):
    m = PHONE_RE.search(body)
    if m:
        inq.phone = m.group(0)
    m = EMAIL_RE.search(body)
    if m:
        inq.email = m.group(0)
    m = WECHAT_RE.search(body)
    if m:
        inq.wechat = m.group(1)
    budgets = BUDGET_RE.findall(body)
    if budgets:
        inq.budget = "；".join(dict.fromkeys(b.strip() for b in budgets))
    m = QUANTITY_RE.search(body)
    if m:
        inq.quantity = "%s%s" % (m.group(1), m.group(2))
    m = DEADLINE_RE.search(body)
    if m:
        inq.deadline = m.group(1)
    inq.urgent = any(w in body for w in URGENT_WORDS)
    hits = [kw for kw in NEED_KEYWORDS if kw.lower() in body.lower()]
    inq.needs = [kw for kw in hits
                 if not any(kw != other and kw in other for other in hits)][:3]


def assign_priority(inq):
    if inq.category == "垃圾信息":
        inq.priority, inq.next_action = "忽略", "不回复，定期清理"
    elif inq.category == "售后":
        inq.priority = "P1"
        inq.next_action = "今天内回复并确认处理进度" + ("（对方催得急）" if inq.urgent else "")
    elif inq.category == "询价" and (inq.budget or inq.phone or inq.email or inq.wechat):
        inq.priority, inq.next_action = "P1", "今天内发报价/方案并约下一步沟通"
    elif inq.category in ("询价", "合作"):
        inq.priority, inq.next_action = "P2", "24 小时内回复，补问需求细节"
    else:
        inq.priority, inq.next_action = "P3", "人工看一眼，确认意图后再回复"


def draft_reply(inq):
    name = inq.sender or "您好"
    need = "、".join(inq.needs) if inq.needs else "您咨询的事项"
    if inq.category == "垃圾信息":
        return "（不回复）"
    if inq.category == "售后":
        return ("%s，非常抱歉给您添麻烦了。您反馈的问题我已经记录，"
                "正在帮您核查处理，稍后给您确切答复，请您稍等。" % name)
    if inq.category == "合作":
        return ("%s，感谢您对合作的关注。关于%s，方便您补充一下"
                "合作形式、预计数量和时间安排吗？我整理好资料后发您确认。" % (name, need))
    if inq.category == "询价":
        extra = ("看到您提到%s，" % inq.budget) if inq.budget else ""
        return ("%s，感谢咨询。%s关于%s，我先确认两个细节："
                "具体需求和期望交付时间。确认后我马上给您准确报价和方案。" % (name, extra, need))
    if inq.sender:
        return "%s，您好，感谢联系。方便您具体说一下想了解什么吗？我好帮您对接。" % name
    return "您好，感谢联系。方便您具体说一下想了解什么吗？我好帮您对接。"


def process(blocks):
    results = []
    for block in blocks:
        inq = Inquiry(raw=block)
        body = block
        m = HEADER_RE.match(block)
        if m:
            inq.channel = m.group("channel").strip()
            inq.sender = m.group("sender").strip()
            body = m.group("body").strip()
        inq.category = classify(body)
        extract(inq, body)
        assign_priority(inq)
        inq.reply_draft = draft_reply(inq)
        results.append(inq)
    return results


def contact_of(inq):
    parts = [p for p in [inq.phone, inq.email,
                         ("微信:" + inq.wechat) if inq.wechat else ""] if p]
    return " / ".join(parts) if parts else "—"


def render_report(inquiries):
    counts = Counter(i.category for i in inquiries)
    lines = [
        "# 客户咨询自动整理报告",
        "",
        "> 由 AUTOMATE 演示样板生成。演示数据为模拟数据；回复为草稿，发送前需人工确认。",
        "",
        "## 总览",
        "",
        "- 共收到咨询：**%d** 条" % len(inquiries),
    ]
    for cat in ["询价", "售后", "合作", "垃圾信息", "待人工确认"]:
        if counts.get(cat):
            lines.append("- %s：%d 条" % (cat, counts[cat]))
    actionable = [i for i in inquiries if i.priority in ("P1", "P2")]
    lines += ["- 需要跟进（P1/P2）：**%d** 条" % len(actionable),
              "- 已自动过滤垃圾信息：%d 条" % counts.get("垃圾信息", 0), ""]

    lines += ["## 跟进清单（按优先级）", "",
              "| 优先级 | 类型 | 客户 | 渠道 | 需求 | 预算/数量 | 联系方式 | 下一步 |",
              "|---|---|---|---|---|---|---|---|"]
    order = {"P1": 0, "P2": 1, "P3": 2, "忽略": 3}
    for inq in sorted(inquiries, key=lambda x: order[x.priority]):
        budget_qty = " / ".join(p for p in [inq.budget, inq.quantity] if p) or "—"
        lines.append(
            "| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                inq.priority, inq.category, inq.sender or "—", inq.channel,
                "、".join(inq.needs) or "—", budget_qty, contact_of(inq), inq.next_action))

    lines += ["", "## 每条咨询详情与回复草稿", ""]
    for idx, inq in enumerate(inquiries, 1):
        lines += [
            "### %d. [%s · %s] %s（%s）" % (idx, inq.category, inq.priority,
                                            inq.sender or "未知客户", inq.channel),
            "",
            "- 原文：%s" % inq.raw,
            "- 提取信息：联系方式 %s；预算 %s；数量 %s；时间 %s；紧急 %s" % (
                contact_of(inq), inq.budget or "—", inq.quantity or "—",
                inq.deadline or "—", "是" if inq.urgent else "否"),
            "- 下一步：%s" % inq.next_action,
            "- 回复草稿：%s" % inq.reply_draft,
            "",
        ]
    return "\n".join(lines)


def main(argv=None):
    here = Path(__file__).parent
    parser = argparse.ArgumentParser(description="客户咨询/线索自动整理（演示样板）")
    parser.add_argument("--input", default=str(here / "sample_inquiries.txt"),
                        help="咨询文本文件，每条之间用一行 === 分隔")
    parser.add_argument("--output", default=str(here / "output" / "sample_report.md"),
                        help="报告输出路径（Markdown）")
    args = parser.parse_args(argv)

    text = Path(args.input).read_text(encoding="utf-8")
    inquiries = process(parse_blocks(text))
    if not inquiries:
        print("没有解析到任何咨询，请检查输入格式（每条之间用一行 === 分隔）。",
              file=sys.stderr)
        return 1
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_report(inquiries), encoding="utf-8")
    counts = Counter(i.category for i in inquiries)
    print("已处理 %d 条咨询：" % len(inquiries) +
          "，".join("%s %d 条" % (k, v) for k, v in counts.items()))
    print("报告已生成：%s" % out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
