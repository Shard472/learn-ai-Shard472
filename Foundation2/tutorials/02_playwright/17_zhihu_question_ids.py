r"""第 17 课 | 从回答链接里认出问题

目标：真实话题页上的 17 条回答链接不等于 17 个问题。先从 href 里取出问题 ID，
      再按问题 ID 去重；这一课仍然不写 CSV。
运行：
  默认离线：在 VS Code 打开本文件按 F5。
  真实页面：在仓库根目录打开终端运行
      & .\Foundation2\.venv\Scripts\python.exe .\Foundation2\tutorials\02_playwright\17_zhihu_question_ids.py --live
联网：默认不联网；--live 使用第十六课已经登录的本地资料目录，只打印，不写文件。
说明：真实话题页第一次观察：105 条 href、去重 85 条；直接问题链接 2 条，
      回答链接 17 条。回答链接里同一个问题 ID 可能出现多次。
"""

import os
import sys
from importlib import import_module
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

lesson15 = import_module("15_browser_basics")
lesson16 = import_module("16_zhihu_observe")

collect_hrefs = lesson15.collect_hrefs
unique_in_order = lesson15.unique_in_order
run_case = lesson15.run_case
needs_login = lesson16.needs_login
TOPIC_URL = lesson16.TOPIC_URL

# 按话题页结构虚构的 5 条回答链接、2 条问题链接和 2 条非问题链接。
REAL_HREFS = [
    "//www.zhihu.com/question/70001/answer/70002",
    "//www.zhihu.com/question/70003/answer/70004",
    "//www.zhihu.com/question/70005/answer/70006",
    "//www.zhihu.com/question/70001/answer/70007",
    "//www.zhihu.com/question/70008/answer/70009",
    "https://www.zhihu.com/question/70010",
    "https://www.zhihu.com/question/70011",
    "javascript:void(0)",
    "https://www.zhihu.com/people/alice",
]


# 动手 1 | 从 href 里取出问题 ID
# 真实页面上见过的两种形状：
#   https://www.zhihu.com/question/70010
#   //www.zhihu.com/question/70001/answer/70002
# 问题 ID 都是 /question/ 后面的那一段。
# 提示：urlsplit(href).path 只取路径；path.split("/") 得到路径各段。
# 检查路径的第一段是不是 "question"，再取下一段；没有就返回 None。
# 输入 "https://www.zhihu.com/question/70010"，预期 "70010"（str）。
# 输入 "//www.zhihu.com/question/70001/answer/70002"，预期 "70001"。
# 输入 "javascript:void(0)" 或用户页，预期 None。
# 注意：不要只在 href 里搜 "question"，/people/question/abc 也会被误判。
# 用途：返回 /question/ 后面的问题 ID；不是问题链接时返回 None。
def question_id(href: str) -> str | None:
    parts = urlsplit(href).path.split("/")
    if len(parts) >= 3 and parts[1] == "question" and parts[2]:
        return parts[2]
    else:
        return None


# 动手 2 | 从一堆 href 中列出不同的问题
# 输入 REAL_HREFS（真实页面小样本），预期
#   ["70001", "70003", "70005", "70008", "70010", "70011"]（list[str]）。
# 同一个问题的两条回答链接，问题 ID 相同；只保留第一次出现。没有问题链接时返回 []。
# 提示：先收集 question_id 的非 None 结果，再用第十五课的 unique_in_order 去重。
# 用途：按首次出现顺序返回不同的问题 ID 列表。
def unique_question_ids(hrefs: list[str]) -> list[str]:
    question_list = []
    for href in hrefs:
        if question_id(href):
            question_list.append(question_id(href))
    return unique_in_order(question_list)

# 笔记 | 为什么不能把 17 条回答链接直接当成 17 个问题？
# 我的解释：回答链接数量和问题数量不一定一比一对等，可能多个回答链接对应一个问题


# 用途：逐组运行离线自测，显示每组、总成绩和未通过的样例名。
def check():
    print("\n提示：pass 默认返回 None，可能碰巧通过“不是问题链接”的测试。")
    groups = [
        ("动手 1", question_id, [
            ("回答链接（协议相对）",
             "//www.zhihu.com/question/70001/answer/70002", "70001"),
            ("问题链接（https）", "https://www.zhihu.com/question/70010", "70010"),
            ("相对问题路径", "/question/123", "123"),
            ("不是问题链接", "javascript:void(0)", None),
            ("用户页", "https://www.zhihu.com/people/alice", None),
            ("路径里只是碰巧有 question",
             "https://www.zhihu.com/people/question/abc", None),
        ]),
        ("动手 2", unique_question_ids, [
            ("真实页面小样本", REAL_HREFS,
             ["70001", "70003", "70005", "70008", "70010", "70011"]),
            ("没有问题链接", ["javascript:void(0)", "https://www.zhihu.com/people/alice"], []),
            ("同一问题两种链接",
             ["https://www.zhihu.com/question/70010",
              "//www.zhihu.com/question/70010/answer/999"],
             ["70010"]),
            ("保持首次出现顺序",
             ["https://www.zhihu.com/question/202",
              "https://www.zhihu.com/question/101",
              "https://www.zhihu.com/question/202"],
             ["202", "101"]),
        ]),
    ]
    failed = []
    total = 0
    scores = []
    for step, (name, fn, cases) in enumerate(groups, 1):
        passed = 0
        for label, value, expected in cases:
            if run_case(fn, label, value, expected):
                passed += 1
            else:
                failed.append(f"{name} · {label}")
        total += len(cases)
        score = f"{name} · 测试已通过 {passed}/{len(cases)}"
        scores.append(score)
        print(score)
    print("\n========== 测试汇总 ==========")
    print(*scores, sep="\n")
    print(f"总计通过 {total - len(failed)}/{total}")
    if failed:
        print("待检查", "、".join(failed))


# 用途：在已登录的真实话题页上运行 question_id，打印不同问题 ID 和数量，不写 CSV。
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
            qids = unique_question_ids(hrefs)
            print("全部 href", len(hrefs), "条")
            print("不同的问题 ID", len(qids), "个")
            print("问题 ID 前 30 个", qids[:30])
            if len(qids) < 20:
                print("少于 20 个问题；先不写采集，下一步看页面怎么加载更多。")
            else:
                print("已经达到 20 个不同问题。")
        finally:
            context.close()


if __name__ == "__main__":
    if "--live" in sys.argv:
        live_observe()
    else:
        check()
