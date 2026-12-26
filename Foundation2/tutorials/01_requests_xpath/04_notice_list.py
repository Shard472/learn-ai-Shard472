"""第四课 | 教务通知列表：先准确拿到第一条

用原来的 .venv。默认离线，先看两条通知的查询对照。通过后可在命令末尾加 --live
读取一次公开列表，只显示第一条标题和网址，不写文件，不访问详情页。
在仓库根目录的 PowerShell 里运行：
./Foundation2/.venv/Scripts/python.exe ./Foundation2/tutorials/01_requests_xpath/04_notice_list.py --live
"""
import sys
from importlib import import_module
from lxml import html
import requests

lesson = import_module("02_notice_details")
full_url = lesson.full_url
report = lesson.report  # 沿用前两课的自测显示工具
PAGE_URL = "https://jwch.fzu.edu.cn/jxtz.htm"

# 结构参考公开列表，内容为虚构数据。导航栏也有 li 和 a。
SAMPLE = """
<ul class="nav"><li><a href="/">首页</a></li></ul>
<ul class="list-gl">
  <li>
    <span class="doclist_time">2030-01-02</span>【阅览室】
    <a href="info/10/42.htm" title="夜间开放安排">夜间开放安排</a>
  </li>
  <li><span>2030-01-01</span>【借阅处】<a href="/info/10/41.htm">还书提醒</a></li>
</ul>
"""

# 动手 1 | 只选公告列表里的 li，返回节点列表。不要拿文字，也不要只取第一条。
# 第一课的 //li/a 会把导航栏一起选中。现在需要给 ul 加条件。
# 例：tree.xpath('//div[@class="books"]/p') 选中 class 恰好为 books 的 div 的直接子元素 p。
# [] 表示筛选条件，@class 表示 HTML 的 class 属性。这里的 = 是 XPath 语法。
# 对照 SAMPLE，找出要替换的三个位置：父标签、class 值、子标签。
# 自测已经把字符串解析成 tree 了。只需返回一次 XPath 查询的结果。
#
# 输入示例  tree 是上方 SAMPLE 解析出的整棵树。
# 中间结果  整页有 3 个 li，导航区占 1 个，公告区占 2 个。
# 预期输出  [第一条通知的 li 节点, 第二条通知的 li 节点]（list，自测会展开显示标签）
# 自查提示  如果拿到了字符串，就没法继续对每个节点使用 xpath。

# 用途：从网页树中选出公告列表里的 li 节点，按网页顺序返回节点列表。
def notice_nodes(tree) -> list:
    return tree.xpath('//ul[@class="list-gl"]/li')



# 动手 2 | 只在传入的这一条 li 内找标题和网址，返回 (标题, 完整网址)。
# 例：node.xpath("./p/text()") 取当前节点下直接子元素 p 的文字列表。
# ./ 从当前节点出发，// 会从整份文档搜索，可能每次都拿到导航栏。
# 复习：用 /@href 取网址。两次查询各得到一个列表，本题每条都有一个链接，
# 用 [0] 取第一项。标题用 strip() 去首尾空白，网址交给 full_url(page_url, href)。
# 逗号可以把两个值组合成元组，例如 return (name, age)。
#
# 输入示例  node 是 SAMPLE 的第二条通知，page_url = "https://example.org/news/list.htm"。
# 中间结果  ./a/text() 得到 ["还书提醒"]，./a/@href 得到 ["/info/10/41.htm"]。
# 预期输出  ("还书提醒", "https://example.org/info/10/41.htm")（tuple）
# 自查提示  先看当前 li，再看查询结果里的 [0] 取了谁。

# 用途：从单个 li 节点提取标题并补全链接，返回（标题，完整网址）元组。
def read_notice(node, page_url: str) -> tuple[str, str]:
    title = node.xpath("./a/text()")[0].strip()
    href = node.xpath("./a/@href")[0]
    return title, full_url(page_url, href)

# 用途：离线核对通知节点、标题和网址。带 --live 运行时再读取公开列表，打印条数和第一条通知。
def check():
    tree = html.fromstring(SAMPLE)
    expected = tree.xpath('//ul[2]/li')
    ok, nodes = report(1, "含导航和通知", notice_nodes, (tree,), expected)
    if not ok:
        print("请只返回公告区的两个 li 节点。")
        return
    nav = html.fromstring('<ul class="nav"><li>首页</li></ul>')
    ok, _ = report(1, "只有导航", notice_nodes, (nav,), [])
    if not ok:
        return
    print("动手 1 通过。")
    base = "https://example.org/news/list.htm"
    wants = [("夜间开放安排", "https://example.org/news/info/10/42.htm"),
             ("还书提醒", "https://example.org/info/10/41.htm")]
    for i, (node, want) in enumerate(zip(nodes, wants), 1):
        print(f"\n第 {i} 条通知的查询对照")
        for query in ("//a/text()", "./a/text()", "./a/@href"):
            print(query, "得到", node.xpath(query))
        ok, _ = report(2, f"第 {i} 条通知", read_notice, (node, base), want)
        if not ok:
            return
    print("动手 2 通过。离线样例的两条记录均匹配。")
    if "--live" not in sys.argv:
        return
    try:
        response = requests.get(PAGE_URL, timeout=10)
        response.raise_for_status()
    except requests.RequestException as error:
        print("离线自测已通过，联网请求失败：", error)
        return
    live = notice_nodes(html.fromstring(response.content, parser=html.HTMLParser(encoding="utf-8")))
    if not live:
        print("真实页面没有匹配的节点，请检查返回的网页结构。")
        return
    print("匹配节点数：", len(live))
    print("第一条：", read_notice(live[0], response.url))


# 笔记：如果在第二条 li 里使用 //a/text()，为什么还可能取到“首页”？


if __name__ == "__main__":
    check()
