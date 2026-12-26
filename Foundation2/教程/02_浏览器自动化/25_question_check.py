"""第 25 课 | 单题实测前，先判断网页能不能读。

动手 1：F5 离线运行，对比 HTTP 200 的正常页、异常页和登录页。
动手 2：第二张回答卡只剩空格，预测卡片数和有效回答数。
动手 3：去掉描述区，预测描述长度和按钮状态。
三组输入已准备好，先预测再运行，无需修改代码。

--live 问题编号 只打开一次指定问题，复用课程浏览器。遇到限制就停。
只观察当前已加载内容，不展开、不翻页、不写 CSV。
"""
import argparse
from importlib import import_module
import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

fields = import_module("20_zhihu_fields")
URL = "https://www.zhihu.com/question/"
TITLE = "h1.QuestionHeader-title"
AREA = "#QuestionAnswers-answers"
CARDS = AREA + " .AnswerItem"


# 用途：识别访问限制和登录提示，返回需要停止的原因或空字符串。
def stop_reason(page, status):
    if status in (403, 429):
        return "访问受限"
    if status == 401 or any(s in page.url.lower() for s in ("signin", "unhuman")):
        return "需要登录或验证"
    body = page.locator("body").inner_text().strip()
    if body.startswith("{"):
        try:
            data = json.loads(body)
        except ValueError:
            return "响应异常"
        error = data.get("error")
        if isinstance(error, dict) and str(error.get("code")) == "40362":
            return "访问受限"
        return "响应异常"
    if status != 200:
        return "响应异常"
    if (page.title().startswith(("登录", "安全验证", "知乎安全验证"))
            or page.locator(".SignFlow:visible, .SignFlowModal:visible").count()):
        return "需要登录或验证"
    return ""


# 用途：只在页面结构符合预期时调用第 20 课，返回状态和各字段的统计值。
def inspect_question(page, status):
    reason = stop_reason(page, status)
    if reason:
        return reason
    if page.locator(TITLE).count() != 1 or page.locator(AREA).count() != 1:
        return "页面未就绪"
    if page.locator(".QuestionRichText .RichText").count() > 1:
        return "描述节点不唯一"
    title = fields.read_title(page)
    if not title or not page.locator(TITLE).is_visible():
        return "页面未就绪"
    description = fields.read_description(page)
    cards = page.locator(CARDS)
    answers = fields.read_answers(page)
    expand = page.locator(".QuestionRichText").get_by_role("button", name="显示全部", exact=True)
    return (len(title), len(description), cards.count(), len(answers),
            expand.count() == 1 and expand.is_visible())


SAMPLE = """
<h1 class="QuestionHeader-title">借书吗？</h1>
<div class="QuestionRichText"><span class="RichText">周末</span><button>显示全部</button></div>
<div id="QuestionAnswers-answers">
  <div class="AnswerItem"><div class="RichContent-inner"><span class="RichText">可以</span></div></div>
  <div class="AnswerItem"><div class="RichContent-inner"><span class="RichText">记得带卡</span></div></div>
  <div class="AnswerItem">正文还没加载</div>
</div>
"""


# 用途：逐项展示模拟输入、预期值、实际值和总分，失败时返回非零退出码。
def check(page):
    blank = SAMPLE.replace("记得带卡", "   ")
    no_desc = "\n".join(line for line in SAMPLE.splitlines() if "QuestionRichText" not in line)
    cases = [
        ("动手 2，第二张只有空格", 200, blank, (4, 2, 3, 1, True)),
        ("动手 3，没有描述区", 200, no_desc, (4, 0, 3, 2, False)),
        ("正常页，第三张卡缺正文", 200, SAMPLE, (4, 2, 3, 2, True)),
        ("空回答区", 200, '<h1 class="QuestionHeader-title">借书吗？</h1><div id="QuestionAnswers-answers"></div>', (4, 0, 0, 0, False)),
        ("错误 JSON", 200, '<pre>{"error":{"code":40362}}</pre>', "访问受限"),
        ("拒绝访问", 403, "", "访问受限"),
        ("请求过多", 429, "", "访问受限"),
        ("登录遮罩", 200, SAMPLE + '<div class="SignFlow">登录</div>', "需要登录或验证"),
        ("只有导航", 200, "<nav>首页</nav>", "页面未就绪"),
    ]
    passed = 0
    for label, status, markup, expected in cases:
        page.set_content(markup)
        actual = inspect_question(page, status)
        passed += actual == expected
        print(f"输入 {label} HTTP {status} | 预期 {expected!r} | 实际 {actual!r}")
    print(f"测试已通过 {passed}/{len(cases)}")
    return int(passed != len(cases))


# 用途：访问一个问题，等待首批卡片并输出统计，不保存页面和回答。
def live(chromium, qid):
    profile = Path(os.environ["LOCALAPPDATA"]) / "xier-zhihu-profile"
    if not profile.is_dir():
        raise SystemExit("未找到课程浏览器目录，停止。")
    context = chromium.launch_persistent_context(str(profile), headless=False, locale="zh-CN")
    try:
        page = context.new_page()
        page.set_default_timeout(5000)
        response = page.goto(URL + qid, wait_until="domcontentloaded", timeout=30000)
        if response is None:
            raise SystemExit("未收到主文档响应。")
        status = response.status
        print("HTTP", status)
        if not stop_reason(page, status):
            try:
                page.locator(CARDS).first.wait_for(state="visible")
            except PlaywrightTimeoutError:
                print("5 秒内未见首张卡片，检查当前页面。")
        print("单题观察", inspect_question(page, status))
    finally:
        context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", metavar="问题编号")
    args = parser.parse_args()
    if args.live is not None and not args.live.isdecimal():
        parser.error("问题编号只能包含数字")
    print("统计顺序（标题字数，描述字数，卡片数，有效回答数，描述区有可见的显示全部按钮）")
    with sync_playwright() as p:
        if args.live:
            live(p.chromium, args.live)
        else:
            browser = p.chromium.launch()
            try:
                raise SystemExit(check(browser.new_page()))
            finally:
                browser.close()
