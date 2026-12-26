r"""第 18 课 | 看话题页怎么加载更多问题

目标：第一屏只有 11 个不同问题，考核要 20 个。这一课只观察：滚到底部后
      会不会出现新的回答链接和问题 ID，每轮新增几个，什么时候停；仍然不写 CSV。
运行：
  默认离线：在 VS Code 打开本文件按 F5，用假数据看“每轮新增问题”的输出。
  真实页面：在仓库根目录打开终端运行
      & .\Foundation2\.venv\Scripts\python.exe .\Foundation2\tutorials\02_playwright\18_zhihu_load_more.py --live
联网：默认不联网；--live 使用第十六课保存的登录资料，滚动真实话题页，只打印，不写文件。
说明：第一屏实测：111 条 href，11 个不同问题 ID。考核要求 20 个不同问题，每题 10 条回答。
"""

import os
import sys
from importlib import import_module
from pathlib import Path

from playwright.sync_api import sync_playwright

lesson15 = import_module("15_browser_basics")
lesson16 = import_module("16_zhihu_observe")
lesson17 = import_module("17_zhihu_question_ids")

collect_hrefs = lesson15.collect_hrefs
unique_question_ids = lesson17.unique_question_ids
needs_login = lesson16.needs_login
TOPIC_URL = lesson16.TOPIC_URL

FAKE_ROUNDS = [
    ["/question/101", "/question/102", "/question/103"],
    ["/question/101", "/question/102", "/question/103", "/question/104", "/question/105"],
    ["/question/101", "/question/102", "/question/103", "/question/104", "/question/105", "/question/106"],
    ["/question/101", "/question/102", "/question/103", "/question/104", "/question/105", "/question/106"],
    ["/question/101", "/question/102", "/question/103", "/question/104", "/question/105", "/question/106"],
]


# 用途：返回 current 里还没有在 previous 中出现的问题 ID，保持 current 中的顺序。
def new_qids(previous: list[str], current: list[str]) -> list[str]:
    seen = set(previous)
    result = []
    for qid in current:
        if qid not in seen:
            result.append(qid)
    return result


# 用途：统计一轮的 href 和问题 ID，打印数量与新增问题，返回 (当前问题列表, 新增问题列表)。
def report_round(round_no, hrefs, previous_qids):
    qids = unique_question_ids(hrefs)
    added = new_qids(previous_qids, qids)
    print(f"\n第 {round_no} 轮：全部 href {len(hrefs)} 条，不同问题 {len(qids)} 个")
    print("新增问题", added)
    print("目前问题", qids)
    return qids, added


# 用途：用假数据检查“每轮新增问题”的统计，不联网。
def offline_check():
    print("本地假数据预期：第 0 轮 3 个，第 1 轮 5 个（新增 2），第 2 轮 6 个（新增 1），第 3、4 轮 6 个（新增 0，真实脚本连续两轮后会停）。")
    previous = []
    for round_no, hrefs in enumerate(FAKE_ROUNDS):
        previous, added = report_round(round_no, hrefs, previous)
    print("\n离线检查结束；真实页面请加 --live。")


# 用途：打开带登录状态的真实话题页，滚到底部若干轮，观察每轮新增多少问题，不写 CSV。
def live_observe():
    profile = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "xier-zhihu-profile"
    print("使用第十六课保存的登录资料：", profile)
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
                print("当前还是登录/安全验证页。先运行 16_zhihu_observe.py --live 完成本人登录，再回来运行本文件。")
                return
            hrefs = collect_hrefs(page)
            previous, added = report_round(0, hrefs, [])
            if len(previous) >= 20:
                print("初始页面已经达到 20 个不同问题，不需要滚动。")
                return
            stagnant = 0
            for round_no in range(1, 7):
                # page.evaluate 在页面里执行一小段 JavaScript；这里只滚动和读位置，不修改页面数据。
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                page.wait_for_timeout(2500)
                if needs_login(page):
                    print("页面又跳到登录/安全验证页，先停下，不继续滚动。")
                    break
                # window.scrollY 和 document.body.scrollHeight 都是浏览器里的数字，用来确认真的滚动了。
                print("滚动位置", page.evaluate("window.scrollY"), "页面高度", page.evaluate("document.body.scrollHeight"))
                hrefs = collect_hrefs(page)
                previous, added = report_round(round_no, hrefs, previous)
                if not added:
                    stagnant += 1
                else:
                    stagnant = 0
                if len(previous) >= 20:
                    print("已经达到 20 个不同问题，可以停止滚动。")
                    break
                if stagnant >= 2:
                    print("连续两轮没有新问题，先停下；下一步检查页面是否有“加载更多”按钮或其它入口。")
                    break
            print("\n滚动结束：当前不同问题", len(previous), "个。")
            print("如果达到 20 个，下一步抽 1 个问题和 1 条回答的纯文本；如果不够，下一步检查加载更多按钮或其它入口。")
        finally:
            context.close()


# 观察记录 | 跑完 --live 后填：
# 初始问题数：____
# 每次滚动后的问题数：____
# 第几轮达到 20 个（或为什么停）：____
# 页面是靠滚动加载、按钮加载，还是根本没有更多：____
# 我的观察：


if __name__ == "__main__":
    if "--live" in sys.argv:
        live_observe()
    else:
        offline_check()
