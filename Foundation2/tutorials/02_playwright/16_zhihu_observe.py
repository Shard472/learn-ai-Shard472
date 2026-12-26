r"""第 16 课 | 先观察真实话题页

目标：在真实知乎话题页上数清楚有哪些链接，先分清问题链接和回答链接；这一课不写 CSV。
运行：
  默认离线：在 VS Code 打开本文件按 F5，只用本地假页面，不联网。
  真实页面：在仓库根目录打开终端运行
      & .\Foundation2\.venv\Scripts\python.exe .\Foundation2\tutorials\02_playwright\16_zhihu_observe.py --live
联网：默认不联网；--live 会打开知乎，需要你本人在浏览器窗口里扫码登录。
写入：默认不写文件；--live 把登录状态保存在项目外的本地浏览器资料目录
      %LOCALAPPDATA%/xier-zhihu-profile。
"""

import os
import sys
from importlib import import_module
from pathlib import Path

from playwright.sync_api import sync_playwright

# 第十五课文件名以数字开头，用字符串导入；它的演示和自测不会跟着启动。
lesson15 = import_module("15_browser_basics")
collect_hrefs = lesson15.collect_hrefs
unique_in_order = lesson15.unique_in_order

TOPIC_URL = "https://www.zhihu.com/topic/19554298/top-answers"

FAKE_HTML = """
<head><title>本地假话题页</title></head>
<body>
<article>
  <a href="/question/101">图书馆几点开门？</a>
  <a href="/question/101/answer/1001">图书馆 8 点开门。</a>
  <a href="/question/101/answer/1002">周末 9 点。</a>
  <a href="/answer/2002">另一个回答。</a>
  <a href="/question/101">重复的问题链接</a>
</article>
<article>
  <a href="/question/202">如何续借？</a>
</article>
<a href="/people/alice">某读者</a>
<a href="/topic/12345">话题首页</a>
</body>
"""


# 用途：判断当前页面是不是登录或安全验证页，返回 True 或 False。
def needs_login(page) -> bool:
    title = page.title()
    url = page.url.lower()
    return "安全验证" in title or "登录" in title or "signin" in url or "unhuman" in url


# 用途：把 href 分成问题链接（含 /question/ 且不含 /answer/）、回答链接（含 /answer/）和其他三组，返回三个原始列表。
def group_hrefs(hrefs: list[str]) -> tuple[list[str], list[str], list[str]]:
    questions, answers, others = [], [], []
    for href in hrefs:
        if "/answer/" in href:
            answers.append(href)
        elif "/question/" in href:
            questions.append(href)
        else:
            others.append(href)
    return questions, answers, others


# 用途：打印一个页面上的链接分类、数量、去重结果和前几条样例，不修改页面。
def show_links(page, label: str) -> None:
    all_hrefs = collect_hrefs(page)
    all_unique = unique_in_order(all_hrefs)
    questions, answers, others = group_hrefs(all_hrefs)
    question_unique = unique_in_order(questions)
    answer_unique = unique_in_order(answers)
    other_unique = unique_in_order(others)

    print(f"\n── {label} ──")
    print("标题", repr(page.title()))
    print("网址", page.url)
    print("全部 href", len(all_hrefs), "条；去重后", len(all_unique), "条")
    print("问题链接（含 /question/，不含 /answer/）", len(questions), "条；去重后", len(question_unique), "条")
    print("  样例", question_unique[:5])
    print("回答链接（含 /answer/）", len(answers), "条；去重后", len(answer_unique), "条")
    print("  样例", answer_unique[:5])
    print("其他链接", len(others), "条；去重后", len(other_unique), "条")
    print("  样例", other_unique[:5])


# 用途：用本地假页面检查观察函数，不联网、不登录。
def offline_check() -> None:
    print("本地假页面预期：问题去重 2 条，回答去重 3 条，其他去重 2 条。")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(FAKE_HTML)
        show_links(page, "本地假页面")
        browser.close()


# 用途：打开带本地登录状态的浏览器，等你本人登录后观察真实话题页的链接；只打印摘要，不打印 cookie。
def live_observe() -> None:
    profile = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "xier-zhihu-profile"
    print("登录状态保存在项目外的本地浏览器资料目录：", profile)
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(profile),
            headless=False,
            locale="zh-CN",
            viewport={"width": 1280, "height": 900},
        )
        page = context.pages[0] if context.pages else context.new_page()
        try:
            page.goto(TOPIC_URL, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(5000)
            if needs_login(page):
                print("现在停在登录或安全验证页。")
                print("请在这个浏览器窗口里用你自己的账号扫码登录；不要发二维码、验证码、cookie 或浏览器资料。")
                input("登录完成后，回到终端按 Enter 继续...")
                page.goto(TOPIC_URL, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(5000)
                if needs_login(page):
                    print("仍然在登录或安全验证页，先停下，不重复请求。确认登录后再运行。")
                    return
            show_links(page, "真实话题页")
            print("\n先只观察链接，不写 CSV。对照上面的输出填写观察记录。")
        finally:
            context.close()


# 观察记录 | 跑完 --live 后填：
# 1. 问题链接和回答链接的 href 分别长什么样？
# 2. 同一个问题的多条回答，网址哪里相同、哪里不同？
# 我的观察：


if __name__ == "__main__":
    if "--live" in sys.argv:
        live_observe()
    else:
        offline_check()
