"""第 15 课 | 浏览器里的链接

目标：用 Playwright 打开本地页面，读出所有 <a> 的 href，并按首次出现的顺序去重。
运行：在 VS Code 中选择 Foundation2/.venv/Scripts/python.exe，打开本文件按 F5。
联网：不需要。页面内容在内存中，浏览器在本机启动；不访问知乎，不写文件。
准备：第一次运行前，在仓库根目录打开终端，运行下面两行（只需一次）：
    Foundation2/.venv/Scripts/python.exe -m pip install playwright
    Foundation2/.venv/Scripts/python.exe -m playwright install chromium
"""

import traceback

from playwright.sync_api import sync_playwright

DEMO_HTML = """
<a href="/question/101">图书馆几点开门？</a>
<a href="/question/101">图书馆几点开门？</a>
<a href="/question/202">如何续借？</a>
"""


# 用途：启动浏览器，打开内存里的演示页，打印链接数量和第一条链接的文字、href。
def demo():
    print("\n── 演示：浏览器读页面 ──")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # False：显示浏览器窗口
        page = browser.new_page()                    # 新建一张标签页
        page.set_content(DEMO_HTML)                  # 把本地 HTML 放进页面，不发网络请求
        links = page.locator("a")                    # 描述“页面里的所有 <a>”
        print(links.count())                         # 3
        print(links.first.inner_text())              # 图书馆几点开门？
        print(links.first.get_attribute("href"))     # /question/101
        browser.close()


# 动手 1 | 把页面里的链接取出来
# 可以嵌套在 div、span 里，也可能有重复。page.locator("a") 按页面顺序找到所有 <a>。
# links.count() 得到数量；links.nth(i) 定位第 i 个（从 0 开始）；links.first 就是 nth(0)。
# get_attribute("href") 取 href，和 XPath 里的 @href 是同一种信息；没有 href 时返回 None。
# 只收集有 href 的链接。先写 links = page.locator("a")，再循环取出。
# 输入 DEMO_HTML，预期 ["/question/101", "/question/101", "/question/202"]（list[str]）。
# 输入只有 <p> 的页面，预期 []；有的 <a> 没有 href 时，跳过它。
# 用途：按页面顺序返回所有带 href 的链接地址。
def collect_hrefs(page) -> list[str]:
    hrefs = []
    links = page.locator("a")
    for i in range (links.count()):
        href = links.nth(i).get_attribute("href")
        if href:
            hrefs.append(href)
    return hrefs


# 动手 2 | 去重，但保留第一次出现的顺序
# 输入 ["/question/101", "/question/101", "/question/202"]，预期 ["/question/101", "/question/202"]。
# 输入 []，预期 []。输入 ["/question/202", "/question/101", "/question/202"]，预期 ["/question/202", "/question/101"]。
# 想一想第 14 课的 seen 集合：见过的地址不再加入，没见过的才加入结果列表。
# 用途：返回去掉重复 href 后的列表，每个地址只保留第一次出现的位置。
def unique_in_order(links: list[str]) -> list[str]:
    seen = set()
    new_links = []
    for link in links:
        if link not in seen:
            seen.add(link)
            new_links.append(link)
    return new_links
# 笔记 | 为什么不能直接用 list(set(links)) 来代替这个函数？
# 我的解释：用 list(set(links)) 可能会打乱 links 的顺序


# 用途：找一个输入顺序和 set 输出顺序不同的链接列表，专门检查函数是否保留了原顺序。
def make_order_trap():
    base = [f"/question/{300 + n}" for n in range(8)]
    for i in range(1, len(base)):
        candidate = base[i:] + base[:i]
        if list(set(candidate)) != candidate:
            return candidate
    return list(reversed(base))


# 用途：运行一个列表测试，展示输入、预期、调试输出、实际值和类型，返回是否通过。
def run_case(fn, label, value, expected):
    print(f"\n── {label} ──")
    print("输入", type(value).__name__, repr(value))
    print("预期", type(expected).__name__, repr(expected))
    print("┌ 你的调试输出")
    try:
        actual = fn(value)
    except Exception:
        print("└ 函数抛出异常")
        print(traceback.format_exc().rstrip())
        return False
    print("└ 调试结束")
    print("实际", type(actual).__name__, repr(actual))
    ok = type(actual) is type(expected) and actual == expected
    print("通过" if ok else "未通过")
    return ok


# 用途：在一个本地页面上运行浏览器测试，展示输入、预期、调试输出、实际值和类型，返回是否通过。
def run_page_case(browser, fn, label, html_text, expected):
    print(f"\n── {label} ──")
    print("输入 HTML", type(html_text).__name__, repr(html_text))
    print("预期", type(expected).__name__, repr(expected))
    print("┌ 你的调试输出")
    page = None
    try:
        page = browser.new_page()
        page.set_content(html_text)
        actual = fn(page)
    except Exception:
        print("└ 函数抛出异常")
        print(traceback.format_exc().rstrip())
        return False
    finally:
        if page is not None:
            page.close()
    print("└ 调试结束")
    print("实际", type(actual).__name__, repr(actual))
    ok = type(actual) is type(expected) and actual == expected
    print("通过" if ok else "未通过")
    return ok


# 用途：逐组运行离线自测（一个本地浏览器），显示每组、总成绩和未通过的样例名。
def check():
    print("\n提示：pass 默认返回 None，可能碰巧通过“没有结果”的测试。")
    page_cases = [
        ("演示页：三个链接，两个问题", DEMO_HTML,
         ["/question/101", "/question/101", "/question/202"]),
        ("没有链接", "<p>这个话题还没有提问。</p>", []),
        ("嵌套在 div 和 span 里",
         '<div><a href="/question/301">甲</a></div>'
         '<span><a href="/question/302">乙</a></span>',
         ["/question/301", "/question/302"]),
        ("有的 a 没有 href",
         '<a href="/question/303">有链接</a><a>没有 href</a>',
         ["/question/303"]),
    ]
    trap = make_order_trap()
    list_cases = [
        ("演示页的原始链接",
         ["/question/101", "/question/101", "/question/202"],
         ["/question/101", "/question/202"]),
        ("没有链接", [], []),
        ("重复地址保留首次出现的位置",
         ["/question/202", "/question/101", "/question/202", "/question/303", "/question/101"],
         ["/question/202", "/question/101", "/question/303"]),
        ("较长列表仍要保留原顺序", trap, trap.copy()),
        ("全部重复", ["/question/101", "/question/101"], ["/question/101"]),
    ]

    failed = []
    total = 0
    scores = []
    passed = 0
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                for label, html_text, expected in page_cases:
                    if run_page_case(browser, collect_hrefs, label, html_text, expected):
                        passed += 1
                    else:
                        failed.append(f"动手 1 · {label}")
            finally:
                browser.close()
    except Exception:
        print("\n浏览器测试没能完成，检查 Playwright 和 Chromium 是否安装：")
        print(traceback.format_exc().rstrip())
        for label, _, _ in page_cases[passed:]:
            failed.append(f"动手 1 · {label}")
    total += len(page_cases)
    scores.append(f"动手 1 · 测试已通过 {passed}/{len(page_cases)}")
    print(scores[-1])

    passed = 0
    for label, value, expected in list_cases:
        if run_case(unique_in_order, label, value, expected):
            passed += 1
        else:
            failed.append(f"动手 2 · {label}")
    total += len(list_cases)
    scores.append(f"动手 2 · 测试已通过 {passed}/{len(list_cases)}")
    print(scores[-1])

    print("\n========== 测试汇总 ==========")
    print(*scores, sep="\n")
    print(f"总计通过 {total - len(failed)}/{total}")
    if failed:
        print("待检查", "、".join(failed))


if __name__ == "__main__":
    demo()   # 想看浏览器窗口时保留；只想看自测可以临时注释掉这一行
    check()
