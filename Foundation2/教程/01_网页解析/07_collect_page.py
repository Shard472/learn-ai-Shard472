"""第 7 课 | 从一条通知到一整页

直接按 F5。只改两个 pass，先写动手 1，再写动手 2。无需联网。
想看每条输入的完整 HTML，把 SHOW_HTML 改成 True。
先看一眼三条通知的差异：链接的开头不同，最后一条没有部门。
"""

from importlib import import_module
from pprint import pformat
import traceback

from lxml import html

listing = import_module("04_notice_list")
fields = import_module("05_notice_fields")
SHOW_HTML = False

PAGE_URL = "https://example.org/news/list.htm"
SAMPLE = """<ul class="nav"><li><a href="/">首页</a></li></ul>
<ul class="list-gl">
  <li>
    <span> 2030-02-03 </span>【 资料室 】
    <a href="info/21.htm"> 地图借阅说明 </a>
  </li>
  <li><span>2030-02-02</span>【阅览室】<a href="/info/22.htm">夜间开放</a></li>
  <li><span>2030-02-01</span><a href="23.htm">临时闭馆</a></li>
</ul>"""


# 动手 1 | 把同一条通知的四个值放在一起
# 知识点  一个字典代表一条记录。左边是固定的键名，右边是变量保存的值。
# 独立示例  假设函数返回 ("星图", "A3")，可以拆成两个变量。
# name, shelf = ("星图", "A3")
# book = {"name": name, "shelf": shelf}
# print(book)          得到 {'name': '星图', 'shelf': 'A3'}
# print(book["name"])  得到 '星图'。如果写成 {"name": "name"}，保存的就是字面文字 name。
#
# 要求  传入一个 li 节点和列表页的完整网址，返回字典，键名见下方。这里不需要循环。
# 输入  node 是 SAMPLE 第一条通知，page_url 是上面的 PAGE_URL。
# 三个现成函数已经导入。先把每行的结果存到变量里，可以随时用 print 检查。
# listing.read_notice(node, page_url) → ("地图借阅说明", "https://example.org/news/info/21.htm")
# fields.read_date(node)             → "2030-02-03"
# fields.read_publisher(node)        → "资料室"
# 预期返回值（dict）
# {"title": "地图借阅说明", "url": "https://example.org/news/info/21.htm",
#  "date": "2030-02-03", "publisher": "资料室"}
# 提示  先用两个变量接住第一个函数的结果。没有部门时保留空字符串。
# 用途：把一条通知整理成包含标题、完整网址、日期和发布部门的字典并返回。
def read_row(node, page_url: str) -> dict[str, str]:
    title, url = listing.read_notice(node, page_url)
    date = fields.read_date(node)
    publisher = fields.read_publisher(node)
    return {
        "title": title,
        "url": url,
        "date": date,
        "publisher": publisher
    }


# 动手 2 | 从一个字典变成一列字典
# 知识点  nodes 是列表，循环每次把其中一个元素交给 node。别在循环里反复取 nodes[0]。
# 独立示例
# def pack_books(names):
#     books = []
#     for name in names:
#         book = {"name": name}
#         books.append(book)
#     return books
# pack_books(["星图", "海图"]) → [{"name": "星图"}, {"name": "海图"}]
#
# 要求  按传入顺序处理每个节点，每轮调用自己刚写的 read_row，返回列表。
# 输入  nodes 是 SAMPLE 的三个通知 li，page_url 仍是 PAGE_URL。这里不用重新请求或解析网页。
# 中间结果  开始 [] → 第一轮 [第一条字典] → 第二轮 [第一条字典, 第二条字典] → ...
# 预期返回值（list[dict[str, str]]）完整内容见下面的 EXPECTED；空输入返回 []。
# 提示  创建空列表、追加字典、返回整个列表，这三步里哪一步每轮都要做？
# 自查  可在追加后 print(len(rows))，三条通知应依次显示 1、2、3。
# 用途：按输入顺序把多个通知节点整理成字典列表并返回，空列表输入对应空列表输出。
def collect_rows(nodes: list, page_url: str) -> list[dict[str, str]]:
    rows = []
    for node in nodes:
        row = read_row(node, page_url)
        rows.append(row)
    return rows


# 以下为离线自测。EXPECTED 只用来核对，两个函数不应读取它。
EXPECTED = [
    {"title": "地图借阅说明", "url": "https://example.org/news/info/21.htm",
     "date": "2030-02-03", "publisher": "资料室"},
    {"title": "夜间开放", "url": "https://example.org/info/22.htm",
     "date": "2030-02-02", "publisher": "阅览室"},
    {"title": "临时闭馆", "url": "https://example.org/news/23.htm",
     "date": "2030-02-01", "publisher": ""},
]


# 用途：用虚构通知检查单条记录和整页列表，包括顺序变化与空输入，最后汇总失败项。
def check():
    nodes = listing.notice_nodes(html.fromstring(SAMPLE))
    if len(nodes) != 3:
        print("应有 3 条通知，请先检查第 4 课的 notice_nodes。")
        return
    print("列表页地址", PAGE_URL)
    failed = []
    cases = [
        (1, "第一条", read_row, nodes[0], EXPECTED[0]),
        (1, "根目录链接", read_row, nodes[1], EXPECTED[1]),
        (1, "缺少部门", read_row, nodes[2], EXPECTED[2]),
        (2, "整页", collect_rows, nodes, EXPECTED),
        (2, "只传第二条", collect_rows, [nodes[1]], [EXPECTED[1]]),
        (2, "改变顺序", collect_rows, [nodes[2], nodes[0]], [EXPECTED[2], EXPECTED[0]]),
        (2, "没有通知", collect_rows, [], []),
    ]
    totals = {}
    passed = {}
    for step, *_ in cases:
        totals[step] = totals.get(step, 0) + 1
        passed[step] = 0
    for index, (step, label, fn, arg, want) in enumerate(cases):
        tag = f"动手 {step} · {label}"
        print(f"\n========== {tag} ==========")
        items = arg if isinstance(arg, list) else [arg]
        print("输入", type(arg).__name__, [n.xpath("./a/text()")[0].strip() for n in items])
        if SHOW_HTML:
            for n in items:
                print(html.tostring(n, encoding="unicode", with_tail=False))
        print("┌ 你的调试输出")
        try:
            got = fn(arg, PAGE_URL)
        except Exception:
            print("└ 函数抛出异常\n", traceback.format_exc().rstrip())
            print("预期", type(want).__name__, pformat(want, sort_dicts=False))
            failed.append(tag)
        else:
            print("└ 调试结束")
            if got == want:
                passed[step] += 1
                print("通过 · 预期与实际相同", type(got).__name__, pformat(got, sort_dicts=False))
            else:
                failed.append(tag)
                print("预期", type(want).__name__, pformat(want, sort_dicts=False))
                print("实际", type(got).__name__, pformat(got, sort_dicts=False))
                if got is None:
                    print("尚未返回结果。请检查当前函数的 return。")
                elif step == 2 and isinstance(got, list) and len(got) < len(want):
                    print("记录偏少。看看空列表和 return 的缩进。")
        if index + 1 == len(cases) or cases[index + 1][0] != step:
            print(f"动手 {step} · 测试已通过 {passed[step]}/{totals[step]}")
    print("\n========== 测试汇总 ==========")
    for step, total in totals.items():
        print(f"动手 {step} · 测试已通过 {passed[step]}/{total}")
    print(f"总计 {len(cases)} 通过 {len(cases)-len(failed)} 失败 {len(failed)}")
    if failed:
        print("待检查", "、".join(failed))
    else:
        print("整页收集通过。下一步再把真实网页的 nodes 传进来。")


# 笔记 | 如果把创建空列表的那一行移进 for 循环，最后能留下几条记录？为什么？
# 我的解释：会留下 1 条记录，因为每次循环都会创建一个新的空列表，而不是在循环外创建一个列表来存储所有记录。

if __name__ == "__main__":
    check()
