"""第 10 课 A | 从详情页找出附件，区分文件编号与下载次数

先按 F5 看查询对照，再写两个 pass。全部使用虚构数据，不联网，不下载附件。
上一课的 tree 是整篇详情页。附件列表和正文容器并列，要从 tree 开始找。
"""

from lxml import html
from urllib.parse import urljoin, urlsplit, parse_qs
from pprint import pformat
import traceback

PAGE = "https://example.org/info/10/42.htm"
SAMPLE = """<main>
<div class="v_news_content"><p>看<a href="/home">首页</a>。</p></div>
<ul>
<li>附件【<a href="/system/_content/download.jsp?owner=7&amp;wbfileid=42"> 星图.pdf </a>】已下载<span id="nattach42"><script>getClickTimes(42,7,"wbnewsfile","attach")</script></span>次</li>
<li>附件【<a href="/system/_content/download.jsp?wbfileid=86&amp;owner=7">目录.xlsx</a>】已下载<span id="nattach86"></span>次</li>
</ul>
<ul><li><a href="/news/12">下一篇</a></li></ul>
</main>"""


# 动手 1 | 过滤普通链接
# 旧写法 //a 会把“首页”和“下一篇”也选进来。附件的 href 有一段共同路径。
# 新语法 contains(属性, "片段") 表示属性中包含这段文字。
# 独立示例：tree.xpath('//a[contains(@href, "/books/")]') 匹配 href 包含 /books/ 的 a。
# 输入  SAMPLE 解析出的整棵树，有 4 个 a。先看运行时打印出来的 href 列表。
# 要求  选出 li 里面直接包含的、href 含 /system/_content/download.jsp 的 a。
# 预期  按页面顺序返回 2 个 a 节点组成的列表。没有附件时返回 []。
# 提示  从 //li/a 开始，把筛选条件放在 a 后面。先不要取 /text() 或 /@href。
# 用途：从整篇通知中找出附件链接节点，排除导航和正文中的普通链接。
def attachment_nodes(tree) -> list:
    return tree.xpath("//li/a[contains(@href, '/system/_content/download.jsp')]")


# 动手 2 | 读取一个附件的文件名、完整网址和编号
# 先复习第 4 课。这里传进来的 node 已经是 a，./text() 取文字，./@href 取属性。
# 新语法  把网址中 ? 后面的参数拆成字典。下面用书架举例。
# address = "https://example.org/books?room=2&book=17"
# query = urlsplit(address).query    得到 "room=2&book=17"
# params = parse_qs(query)           得到 {"room": ["2"], "book": ["17"]}
# params.get("book", [""])[0]       得到 "17"。查不到时从默认列表取出 ""。
# 输入  第一个附件 a 和 PAGE。HTML 源码里的 &amp; 会由 lxml 自动还原为 &。
# 中间结果  原始 href 为 "/system/_content/download.jsp?owner=7&wbfileid=42"
# 要求  清理文件名首尾空白，用 urljoin 补全网址，按键取 wbfileid，缺失时填 ""。
# 预期  {"name": "星图.pdf", "url": "https://example.org/system/_content/download.jsp?owner=7&wbfileid=42", "file_id": "42"}
# 提示  参数顺序可能会变，别靠切最后几个字符取编号。这里不需要下载文件。
# 用途：把一个附件链接节点整理成字典，保留文件名、完整链接和字符串形式的文件编号。
def read_attachment(node, page_url: str) -> dict[str, str]:
    name = node.text_content().strip()
    href = node.xpath("./@href")[0]
    fullurl = urljoin(page_url,href)
    query = urlsplit(fullurl).query
    params = parse_qs(query)
    file_id = params.get("wbfileid", [""])[0]
    row = {
        "name": name,
        "url": fullurl,
        "file_id": file_id
    }
    return row





# 浏览器实验 | 打开之前选好的带附件通知，按 F12，在“网络”面板过滤 clicktimes.jsp。
# 刷新网页一次，在查询参数中找 type=wbnewsfile 的请求。对照 wbnewsid 和链接里的 wbfileid。
# 点“响应”看返回的数据。不要点附件本身。没有看到请求也不要把下载次数记作 0。
# 笔记 | 为什么下载链接里的 wbfileid 不能作为下载次数？
# 我的解释：


# 用途：展示实际 HTML 节点或普通 Python 数据，便于比较预期和实际结果。
def show(value):
    if isinstance(value, html.HtmlElement):
        return html.tostring(value, encoding="unicode", with_tail=False)
    if isinstance(value, list):
        return "[" + ", ".join(show(item) for item in value) + "]"
    return pformat(value, sort_dicts=False)


# 用途：跑一个样例，保留函数里的调试输出，返回本次测试是否通过。
def run_case(fn, label, args, want):
    print(f"\n── {label} ──")
    for arg in args:
        print("输入", type(arg).__name__, show(arg))
    print("预期", type(want).__name__, show(want))
    print("┌ 你的调试输出")
    try:
        got = fn(*args)
    except Exception:
        print("└ 函数抛出异常\n", traceback.format_exc().rstrip())
        return False
    print("└ 调试结束")
    print("实际", type(got).__name__, show(got))
    print("通过" if got == want else "未通过")
    return got == want


# 用途：展示查询对照，分别测试节点筛选与附件字段提取，按组和总计显示成绩。
def check():
    tree = html.fromstring(SAMPLE)
    print("整页的链接", tree.xpath("//a/@href"))
    print("只在正文里找", tree.xpath('//div[@class="v_news_content"]//a/@href'))
    print("下载次数位置的直接文字", tree.xpath('//span[@id="nattach42"]/text()'))
    print("里面的脚本", tree.xpath('//span[@id="nattach42"]/script/text()'))
    a, b = tree.xpath("//ul[1]/li/a")
    empty = html.fromstring('<ul><li><a href="/home">首页</a></li></ul>')
    one = html.fromstring('<ul><li><a href="/system/_content/download.jsp?owner=8">说明.txt</a></li></ul>')
    c = one.xpath("./li/a")[0]
    base = "https://example.org/system/_content/download.jsp?"
    tests = [
        (attachment_nodes, [
            ("两个附件", (tree,), [a, b]),
            ("只有导航", (empty,), []),
            ("只有一个附件", (one,), [c]),
        ]),
        (read_attachment, [
            ("文件名首尾空白", (a, PAGE), {"name": "星图.pdf", "url": base + "owner=7&wbfileid=42", "file_id": "42"}),
            ("参数顺序改变", (b, PAGE), {"name": "目录.xlsx", "url": base + "wbfileid=86&owner=7", "file_id": "86"}),
            ("缺少编号", (c, PAGE), {"name": "说明.txt", "url": base + "owner=8", "file_id": ""}),
        ]),
    ]
    summaries, failed = [], []
    total = 0
    for step, (fn, cases) in enumerate(tests, 1):
        print(f"\n========== 动手 {step} · {fn.__name__} ==========")
        passed = 0
        for label, args, want in cases:
            if run_case(fn, label, args, want):
                passed += 1
            else:
                failed.append(f"动手 {step} · {label}")
        total += len(cases)
        summaries.append(f"动手 {step} · 测试已通过 {passed}/{len(cases)}")
        print(summaries[-1])
    print("\n========== 测试汇总 ==========")
    print(*summaries, sep="\n")
    print(f"总计通过 {total-len(failed)}/{total}")
    if failed:
        print("待检查", "、".join(failed))


if __name__ == "__main__":
    check()
