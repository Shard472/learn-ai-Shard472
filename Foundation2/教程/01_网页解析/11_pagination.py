"""第 11 课 | 让程序自己找到下页

按 F5 先看演示，再依次完成两个 pass。全部用虚构页面，不联网。
第 1 个函数只管翻一步，第 2 个函数把每次经过的网址记下来。
"""
from urllib.parse import urljoin
import traceback

from lxml import html

HOME = "https://example.org/board.htm"
SECOND = "https://example.org/board/8.htm"
LAST = "https://example.org/board/7.htm"
PAGES = {
    HOME: '<div><a href="info/42.htm">公告</a><span class="p_next p_fun"><a href="board/8.htm">下页</a></span></div>',
    SECOND: '<div><a href="../board.htm">上页</a><a href="7.htm"> 下页 </a></div>',
    LAST: '<div><a href="8.htm">上页</a><span>下页</span></div>',
}


# 动手 1 | 从当前页找下页的完整网址
# 例子：<a href="book.htm">  查看  </a>
# tree.xpath('//a[normalize-space(.)="查看"]/@href') 得到 ["book.htm"]。
# 方括号里的 . 代表正在判断的 a。normalize-space(.) 清理文字首尾空白，
# 把中间连续的空白合成一个空格。这里用 @href 取属性，不取按钮文字。
# 输入  tree 是当前页的 HTML 树，page_url 是当前页完整网址。
# 中间  首页得到 ["board/8.htm"]，第二页得到 ["7.htm"]，末页得到 []。
# 输出  用 urljoin(page_url, 相对地址) 得到一个字符串。没有链接时返回 None。
# 提示  页面上实际写的是“下页”。先判断列表是否为空，再取 [0]。
# 用途：读取当前页的下页链接，返回完整网址或 None。
def next_page_url(tree, page_url: str) -> str | None:
    hrefs = tree.xpath('//a[normalize-space(.)="下页"]/@href')
    if not hrefs:
        return None
    href = hrefs[0]
    return urljoin(page_url, href)


# 动手 2 | 模拟连续翻页
# 输入  start_url 是起点，limit 是最多访问的页数（包括起点）。
# 已提供 load_page(url)，它从 PAGES 取出页面并返回 HTML 树，不需要 requests。
# 例子：排队时把已叫过的号码记在列表 called 中，number not in called 表示没叫过。
# 步骤  建空列表，当前网址先设为 start_url。用 while 反复判断下面三个条件。
#   ① 当前网址存在   ② 还没访问过它   ③ 已收集的网址数量小于 limit
# 每轮  先记录当前网址，再用 load_page 取树，然后用动手 1 算出新的当前网址。
# 预期  HOME, 2 得到 [HOME, SECOND]。HOME, 10 得到 [HOME, SECOND, LAST]。
# 注意  循环结束后才返回列表。limit 为 0 时返回 []，不能读取第一页。
# 用途：按顺序返回访问过的完整网址，遇到末页、重复网址或页数上限就停止。
def walk_pages(start_url: str, limit: int) -> list[str]:
    if limit == 0:
        return []
    visited_urls = []
    now_url = start_url
    while now_url and now_url not in visited_urls and len(visited_urls) < limit:
        visited_urls.append(now_url)
        now_url = next_page_url(load_page(now_url), now_url)
    return visited_urls

# 笔记 | 第二页的下页链接是 7.htm。一直拿 HOME 来拼会丢掉哪一层目录？
# 我的解释：丢掉board这一层目录


# 用途：用本地样例代替网络请求，显示访问的网址，返回页面树。
def load_page(url):
    print("读取", url)
    return html.fromstring(PAGES[url])


# 用途：演示同一段相对地址在两个不同位置会变成什么网址。
def demo():
    tree = html.fromstring('<div><a href="book.htm">  查看  </a></div>')
    print("演示输入", html.tostring(tree, encoding="unicode"))
    print("演示输出", tree.xpath('//a[normalize-space(.)="查看"]/@href'))
    for base in (HOME, SECOND):
        print("当前页", base, "相对地址 7.htm →", urljoin(base, "7.htm"))


# 用途：显示输入、预期、调试输出、实际值和异常，返回单个测试是否通过。
def run_case(fn, label, args, expected):
    print(f"\n── {label} ──")
    print("输入", repr(args))
    print("预期", type(expected).__name__, repr(expected))
    print("┌ 你的调试输出")
    try:
        if fn is next_page_url:
            actual = fn(html.fromstring(args[0]), args[1])
        else:
            actual = fn(*args)
    except Exception:
        print("└ 函数抛出异常\n", traceback.format_exc().rstrip())
        return False
    print("└ 调试结束")
    print("实际", type(actual).__name__, repr(actual))
    ok = type(actual) is type(expected) and actual == expected
    print("通过" if ok else "未通过")
    return ok


# 用途：测试单页定位和连续翻页，分别显示组内成绩与总成绩。
def check():
    demo()
    print("提示：空函数默认返回 None，可能碰巧通过末页测试。")
    loop = "https://example.org/loop.htm"
    PAGES[loop] = '<a href="loop.htm">下页</a>'
    groups = [
        (next_page_url, [
            ("首页有多个链接", (PAGES[HOME], HOME), SECOND),
            ("第二页带空白", (PAGES[SECOND], SECOND), LAST),
            ("末页只有文字", (PAGES[LAST], LAST), None),
            ("根目录链接", ('<a href="/older/3.htm">下页</a>', SECOND), "https://example.org/older/3.htm"),
        ]),
        (walk_pages, [
            ("到达上限", (HOME, 2), [HOME, SECOND]),
            ("到达末页", (HOME, 10), [HOME, SECOND, LAST]),
            ("下页指回自己", (loop, 3), [loop]),
            ("零页", (HOME, 0), []),
        ]),
    ]
    scores, failed = [], []
    total = 0
    for step, (fn, cases) in enumerate(groups, 1):
        passed = 0
        for label, args, expected in cases:
            if run_case(fn, label, args, expected):
                passed += 1
            else:
                failed.append(label)
        total += len(cases)
        scores.append(f"动手 {step} · 测试已通过 {passed}/{len(cases)}")
        print(scores[-1])
    print("\n========== 测试汇总 ==========")
    print(*scores, sep="\n")
    print(f"总计通过 {total - len(failed)}/{total}")
    if failed:
        print("待检查", "、".join(failed))


if __name__ == "__main__":
    check()
