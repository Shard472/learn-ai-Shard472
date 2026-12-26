r"""第 19 课 | 打开一个问题页，读字段

目标：已经有 21 个问题 ID，够 20 个了。这一课先读 1 个问题页，确认
      “问题名、问题具体内容、1 条回答纯文本”分别从哪个元素取；仍然不写 CSV。
运行：
  默认离线：在 VS Code 打开本文件按 F5，用本地假问题页看候选字段的输出。
  真实页面：在仓库根目录打开终端运行
      & .\Foundation2\.venv\Scripts\python.exe .\Foundation2\tutorials\02_playwright\19_zhihu_question_probe.py --live 12345
联网：默认不联网；--live 使用第十六课保存的登录资料，只打印，不写文件。
说明：命令行最后一个数字是问题 ID；12345 为示例，实测请换成自己的问题 ID。
"""

import os
import sys
from importlib import import_module
from pathlib import Path

from playwright.sync_api import sync_playwright

lesson15 = import_module("15_browser_basics")
lesson16 = import_module("16_zhihu_observe")

collect_hrefs = lesson15.collect_hrefs
unique_in_order = lesson15.unique_in_order
needs_login = lesson16.needs_login

DEFAULT_QUESTION_ID = "12345"

FAKE_HTML = """
<head><title>图书馆几点开门？ - 知乎</title></head>
<body>
<h1 class="QuestionHeader-title">图书馆几点开门？</h1>
<div class="QuestionRichText">周一到周五 8 点开门，周末 9 点。</div>
<div class="AnswerItem">
  <div class="RichContent-inner"><span class="RichText">图书馆 8 点开门。</span></div>
  <a href="/question/101/answer/1001">回答 1</a>
</div>
<div class="AnswerItem">
  <div class="RichContent-inner"><span class="RichText">周末 9 点开门。</span></div>
  <a href="/question/101/answer/1002">回答 2</a>
</div>
</body>
"""


# 用途：把多行文字压成一行、去掉多余空白，便于在终端查看。
def clean_text(text: str) -> str:
    return " ".join(text.split())


# 用途：打印某个选择器的元素数量和前几条可见文本，便于判断字段在哪个元素里。
def show_selector(page, label, selector, limit=3):
    locator = page.locator(selector)
    count = locator.count()
    print(label, "数量", count)
    for i in range(min(count, limit)):
        text = clean_text(locator.nth(i).inner_text())
        print("  ", repr(text[:120]))


# 用途：打印问题页的标题、候选字段、正文摘要和 /answer/ 链接数量，检查问题名、问题内容和回答纯文本。
def show_question_page(page, label):
    print(f"\n── {label} ──")
    print("页面标题", repr(page.title()))
    print("网址", page.url)
    show_selector(page, "h1", "h1", 2)
    show_selector(page, "QuestionHeader-title", ".QuestionHeader-title", 2)
    show_selector(page, "QuestionRichText", ".QuestionRichText", 2)
    show_selector(page, "QuestionHeader-detail", ".QuestionHeader-detail", 2)
    show_selector(page, "RichContent-inner", ".RichContent-inner", 3)
    show_selector(page, "AnswerItem", ".AnswerItem", 2)
    show_selector(page, "RichText", ".RichText", 3)

    body = clean_text(page.locator("body").inner_text())
    print("正文前 600 字", repr(body[:600]))

    hrefs = collect_hrefs(page)
    answer_hrefs = [href for href in hrefs if "/answer/" in href]
    print("页面 /answer/ 链接", len(answer_hrefs), "条；去重后", len(unique_in_order(answer_hrefs)), "条")


# 用途：用本地假问题页检查候选字段的输出，不联网、不登录。
def offline_check():
    print("本地假页面预期：h1 1 条、QuestionHeader-title 1 条、QuestionRichText 1 条、RichContent-inner 2 条、AnswerItem 2 条、/answer/ 链接 2 条。")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(FAKE_HTML)
        show_question_page(page, "本地假问题页")
        browser.close()


# 用途：打开一个真实问题页，打印问题名/问题内容/回答正文的候选字段，不写 CSV。
def live_observe(question_id):
    profile = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "xier-zhihu-profile"
    url = f"https://www.zhihu.com/question/{question_id}"
    print("使用第十六课保存的登录资料：", profile)
    print("打开问题页：", url)
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(profile),
            headless=False,
            locale="zh-CN",
            viewport={"width": 1280, "height": 900},
        )
        page = context.pages[0] if context.pages else context.new_page()
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(5000)
            if needs_login(page):
                print("当前还是登录/安全验证页。先运行 16_zhihu_observe.py --live 完成本人登录，再回来运行本文件。")
                return
            show_question_page(page, "真实问题页")
            print("\n先只读这 1 个问题和 1 条回答，不写 CSV。")
        finally:
            context.close()


# 观察记录 | 跑完 --live 后填：
# 1. 问题名在哪个元素里？
# 2. 问题具体内容在哪个元素里？没有内容时是什么表现？
# 3. 第一条回答的纯文本在哪个元素里？
# 4. 问题页上能看到多少条回答链接？
# 我的观察：


if __name__ == "__main__":
    if "--live" in sys.argv:
        question_id = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_QUESTION_ID
        live_observe(question_id)
    else:
        offline_check()
