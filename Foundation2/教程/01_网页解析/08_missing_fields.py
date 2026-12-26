"""第 8 课 | 中间一条通知缺字段，后面的还要继续读

按 F5 离线运行。先只写动手 1，看到 5/5 再做动手 2。
本课约定：缺少标题或网址时跳过整条。缺少日期或部门时保留通知，缺失值填 ""。
这是本课练习规则。正式采集时要记录缺失并尝试补全，不能把缺项当作合格数据。
"""

from importlib import import_module
from pprint import pformat
import traceback

from lxml import html

listing = import_module("04_notice_list")
fields = import_module("05_notice_fields")
PAGE = "https://example.org/news/list.htm"
SHOW_HTML = False

# 看看四条通知分别少了什么。第二条没有 href，第三条没有 span，第四条没有部门。
SAMPLE = """<ul class="list-gl">
<li><span>2030-03-04</span>【书库】<a href="1.htm">新书上架</a></li>
<li><span>2030-03-03</span>【书库】<a>链接待补</a></li>
<li><a href="/3.htm">借阅提醒</a></li>
<li><span>2030-03-01</span><a href="4.htm">恢复开放</a></li>
</ul>"""


# 动手 1 | 安全读取一个字段
# 上一课的 read_date 直接取 [0]。如果查询结果是 []，这一步会抛出 IndexError。
# 新语法：try 里放可能出错的那一步。遇到指定错误，Python 会转到 except。
# 独立示例：拿到书名列表的第一项。先在脑中把 books 换成 ["星图"] 试试。
# books = []
# try:
#     name = books[0]
# except IndexError:
#     name = "未登记"
# print(name)  # 未登记
# 只处理这里预料到的 IndexError。XPath 拼写错误等问题应该保留报错，方便调试。
#
# 输入  node 是第三条 li，query 是 "./span/text()"。本题只传查询文字或属性的路径。
# 中间结果  node.xpath(query) 得到 []，取第 0 项会报错。
# 要求  先查询，再尝试取第一项。找到就去除首尾空白并返回，没找到返回空字符串。
# 预期  第三条的日期返回 ""，第一条的标题返回 "新书上架"。返回类型都是 str。
# 提示  直接在 try 和 except 中分别 return 也可以。不要 print 代替 return。
# 用途：取当前节点中指定字段的第一段文字，去掉首尾空白，缺失时返回空字符串。
def first_text(node, query: str) -> str:
    try:
        return node.xpath(query)[0].strip()
    except IndexError:
        return ""


# 动手 2 | 跳过当前记录，保留后面的记录
# 新语法：continue 跳到下一轮循环。break 会结束循环，return 会退出整个函数。
# 独立示例
# names = ["星图", "", "海图"]
# kept = []
# for name in names:
#     if not name:
#         continue
#     kept.append(name)
# print(kept)  # ["星图", "海图"]
#
# 输入  nodes 为上面四个 li 节点，page_url 为 PAGE。这里不发网络请求。
# 要求  按原顺序收集字典，四个键沿用第 7 课。空输入返回 []。
# ① 用 first_text 分别取标题 ./a/text() 和原始链接 ./a/@href。
# ② 任一为空就跳过。if not title or not href: 表示至少一项为空。
#    先判断原始 href 再拼网址，否则 "" 经过 urljoin 可能变成列表页本身。
# ③ 用 listing.full_url(page_url, href) 补全网址。日期也用 first_text 取。
#    部门仍用 fields.read_publisher(node)，它已经能处理部门缺失。
# ④ 把本条记录追加到列表，全部处理完再返回。第 7 课的 read_row 会直接取 [0]，
#    本题先自己组装字典，避免缺日期时再次报错。
# 中间结果  每轮结束保留的记录数依次为 1、1、2、3。
# 预期  只留下“新书上架”“借阅提醒”“恢复开放”。完整返回值见下方 EXPECTED。
# 用途：按顺序收集标题和网址齐全的通知，返回字典列表，日期或部门缺失时填空字符串。
def collect_valid(nodes: list, page_url: str) -> list[dict[str, str]]:
    rows = []
    for node in nodes:
        title = first_text(node, "./a/text()")
        href = first_text(node, "./a/@href")
        if not title or not href:
            continue
        url = listing.full_url(page_url, href)
        date = first_text(node, "./span/text()")
        publisher = fields.read_publisher(node)
        row = {
            "title": title,
            "url": url,
            "date": date,
            "publisher": publisher
        }
        rows.append(row)
    return rows


# 以下是自测，练习时不用改。切勿在答案里引用 EXPECTED。
EXPECTED = [
    {"title": "新书上架", "url": "https://example.org/news/1.htm", "date": "2030-03-04", "publisher": "书库"},
    {"title": "借阅提醒", "url": "https://example.org/3.htm", "date": "", "publisher": ""},
    {"title": "恢复开放", "url": "https://example.org/news/4.htm", "date": "2030-03-01", "publisher": ""},
]


# 用途：运行一个样例，区分调试输出和函数返回值，遇到异常时显示行号并返回 False。
def run_case(fn, label, args, want):
    print(f"\n── {label} ──")
    items, detail = args
    nodes = items if isinstance(items, list) else [items]
    print("输入", [n.xpath("./a/text()") for n in nodes], detail)
    if SHOW_HTML or fn is first_text:
        for node in nodes:
            print(html.tostring(node, encoding="unicode", with_tail=False))
    if fn is first_text:
        print("查询结果", items.xpath(detail))
    print("┌ 你的调试输出")
    try:
        got = fn(*args)
    except Exception:
        print("└ 函数抛出异常")
        print(traceback.format_exc().rstrip())
        print("预期", type(want).__name__, pformat(want, sort_dicts=False))
        return False
    print("└ 调试结束")
    if got == want:
        print("通过 · 预期与实际相同", type(got).__name__, pformat(got, sort_dicts=False))
        return True
    print("预期", type(want).__name__, pformat(want, sort_dicts=False))
    print("实际", type(got).__name__, pformat(got, sort_dicts=False))
    if got is None:
        print("尚未返回结果，请检查 pass 和 return。")
    return False


# 用途：测试缺字段、空白和空列表等情况，在每组末尾及终端底部统计通过数。
def check():
    nodes = listing.notice_nodes(html.fromstring(SAMPLE))
    blank = html.fromstring('<li><a href="  ">空链接</a></li>')
    no_title = html.fromstring('<li><a href="5.htm">  </a></li>')
    padded = html.fromstring('<li><a href="  /a.htm  "> 星图 </a></li>')
    tests = [
        (first_text, [
            ("正常日期", (nodes[0], "./span/text()"), "2030-03-04"),
            ("缺少日期", (nodes[2], "./span/text()"), ""),
            ("缺少链接", (nodes[1], "./a/@href"), ""),
            ("去除空白", (padded, "./a/@href"), "/a.htm"),
            ("纯空白标题", (no_title, "./a/text()"), ""),
        ]),
        (collect_valid, [
            ("跳过中间一条", (nodes, PAGE), EXPECTED),
            ("缺日期和部门仍保留", ([nodes[2]], PAGE), EXPECTED[1:2]),
            ("空白字段后还有好通知", ([blank, no_title, nodes[3]], PAGE), EXPECTED[2:]),
            ("全部无效", ([blank, nodes[1]], PAGE), []),
            ("空列表", ([], PAGE), []),
        ]),
    ]
    summaries = []
    failures = []
    total = 0
    for step, (fn, cases) in enumerate(tests, 1):
        passed = 0
        print(f"\n========== 动手 {step} · {fn.__name__} ==========")
        for label, args, want in cases:
            if run_case(fn, label, args, want):
                passed += 1
            else:
                failures.append(f"动手 {step} · {label}")
        total += len(cases)
        summaries.append(f"动手 {step} · 测试已通过 {passed}/{len(cases)}")
        print(summaries[-1])
    print("\n========== 测试汇总 ==========")
    print(*summaries, sep="\n")
    print(f"总计通过 {total-len(failures)}/{total}")
    if failures:
        print("待检查", "、".join(failures))


# 笔记 | 第二条缺少链接时，如果把 continue 换成 return rows，能留下哪几条通知？
# 我的解释：

if __name__ == "__main__":
    check()
