"""第二课 | 从公告栏走进每一条通知

和第一课放在同一个文件夹，用同一个 .venv 运行。先只写动手 1。
先看输入和预期，保存后点运行。自测会停在第一处未通过的地方。
如果从仓库根目录运行 PowerShell，可以用下面的命令。
./Foundation2/.venv/Scripts/python.exe ./Foundation2/tutorials/01_requests_xpath/02_notice_details.py

本次路线：拼完整网址 → 配对标题和网址 → 读一篇正文 → 批量收集。
下面的网址只是纸面例子。程序用本机临时网页，端口每次可能不同。
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
from importlib import import_module
from threading import Thread
from urllib.parse import urljoin

from lxml import html

# 第一课文件名以数字开头，所以用字符串导入。它的自测不会跟着启动。
lesson = import_module("01_first_page")
fetch_page = lesson.fetch_page
titles = lesson.titles
links = lesson.links
report = lesson.report  # 沿用第一课的自测显示工具


# 动手 1 | 把 href 变成 requests 能访问的完整网址
# 假设你正在浏览 https://example.org/books/list.html
# /cover.png 从网站根目录找，cover.png 从当前目录 books 里找。
# 完整网址已经写明了网站和路径，就直接用它。
#
# 语法：from urllib.parse import urljoin 已经在文件开头写好了。
# page = "https://example.org/books/list.html"
# print(urljoin(page, "/cover.png"))  # https://example.org/cover.png
# print(urljoin(page, "cover.png"))   # https://example.org/books/cover.png
#
# 要求：page_url 是当前网页的完整网址，href 是第一课取到的属性值。
# 用这两个参数拼出完整网址并返回。只处理一条，不发请求，一行就够。
#
# 输入示例  page_url = "https://example.org/news/list.html"，href = "13"
# 中间结果  当前目录为 https://example.org/news/，13 从这个目录开始找。
# 预期输出  "https://example.org/news/13"（str）
# 自查提示  把 "13" 换成 "/13" 试试，结果里还会有 news 吗？
# 用途：根据当前页面的网址和一个 href，返回可直接访问的完整网址。
def full_url(page_url: str, href: str) -> str:
    return urljoin(page_url, href)


# 动手 2 | 让每个标题和自己的链接配对
# 第一课 titles(source) 返回标题列表，links(source) 返回链接列表。
# 两个函数都接收网页文字 source。这一步假设每条通知恰好有一个标题和一个链接。
#
# 语法：zip 按位置同时取出两个列表里的元素。
# result = []
# for book, shelf in zip(["诗集", "地图"], ["A1", "B2"]):
#     result.append((book, shelf))
# print(result)  # [("诗集", "A1"), ("地图", "B2")]
# 内层括号把两个值打包成一个元组，外层括号属于 append。
# 默认 zip 遇到较短的列表就会停。真实网页缺字段时要另外检查配对。
#
# 要求：先拿到两个列表，再循环配对。每轮调用你写的 full_url，
# 把 (标题, 完整网址) 存进结果列表。循环结束后返回列表，没有通知就返回 []。
# 这一题不用 fetch_page，source 已经是网页文字。
#
# 输入示例  page_url = "https://example.org/news/list.html"，source = '<li><a href="13">还书</a></li>'
# 中间结果  标题列表为 ["还书"]，链接列表为 ["13"]，配对后得到 ("还书", "13")。
# 预期输出  [("还书", "https://example.org/news/13")]（list，里面是元组）
# 自查提示  检查元组里放的是完整网址还是原始 href。
# 用途：按顺序配对标题和链接，返回由（标题，完整网址）组成的列表。
def notice_pairs(page_url: str, source: str) -> list[tuple[str, str]]:
    result = []
    for title, href in zip(titles(source), links(source)):
        result.append((title, full_url(page_url, href)))
    return result

# 动手 3 | 从一篇详情页中提取正文
# 本课的详情页长这样：
# <h1>借书提醒</h1><article><p>请带借阅证。</p><p>周一开放。</p></article>
# <footer><p>网站维护中</p></footer>
# 只取 article 里面各个 p 的直接文字。先仿照第一课的 titles 得到列表。
#
# 语法：字符串的 join 把多段文字合成一段，前面的字符串是分隔符。
# print("、".join(["甲", "乙"]))  # 甲、乙
# 换行符写成 "\n"。空列表拼接后得到空字符串。
# 要求：每段占一行，末尾不多加换行。不要把标题和页脚一起拿走。
#
# 输入示例  source = '<article><p>请带借阅证。</p><p>周一开放。</p></article><footer><p>维护</p></footer>'
# 中间结果  提取段落后得到 ["请带借阅证。", "周一开放。"]。
# 预期输出  "请带借阅证。\n周一开放。"（str）
# 自查提示  注意 \n 代表一个换行符，最后一段后面没有换行。
# 用途：提取 article 内各段的直接文字，用换行连接后返回正文字符串。
def body_text(source: str) -> str:
    tree = html.fromstring(source)
    paragraphs = tree.xpath("//article/p/text()")
    return "\n".join(paragraphs)


# 动手 4 | 让前面的函数一起工作
# 先用 fetch_page 请求一次公告栏 page_url。把它的返回值传给 notice_pairs
# 的第二个参数，第一个参数仍是 page_url。这样就拿到了所有 (标题, 完整网址)。
#
# 语法：for 可以直接拆开每个元组，字典可以作为一个整体放入列表。
# rows = []
# for name, location in [("诗集", "A1"), ("地图", "B2")]:
#     rows.append({"书名": name, "位置": location})
#
# 要求：在循环里逐个请求详情网址，用 body_text 处理每一篇收到的 HTML。
# 每条通知保存为一个字典，键名固定为 "title"、"url"、"content"。
# 分别存标题、完整网址、正文。按网页顺序返回整个列表，空公告栏返回 []。
# 小心 return 的缩进，还记得只投了一次骰子的故事吗？
#
# 输入示例  page_url = "https://example.org/news/list.html"，假设列表只有一条“还书”，href 为 "13"。
# 中间结果  配对后为 [("还书", "https://example.org/news/13")]，详情页为 <article><p>请走北门。</p></article>。
# 预期输出  [{"title": "还书", "url": "https://example.org/news/13", "content": "请走北门。"}]（list）
# 自查提示  自测改用本机网页，观察第二条的正文是否与第一条不同。
# 用途：从列表页逐条访问详情页，返回包含标题、完整网址和正文的字典列表。
def collect(page_url: str) -> list[dict[str, str]]:
    fetched_page = fetch_page(page_url)
    rows = []
    notices = notice_pairs(page_url, fetched_page)
    for title, url in notices:
        content = body_text(fetch_page(url))
        rows.append({"title": title, "url": url, "content": content})
    return rows



# 以下为本机网页和检查器，不用修改。
BOARD = """<ul>
<li><a href="/notice/12">夜间阅览室开放</a></li>
<li><a href="13">图书归还提醒</a></li>
</ul><a href="/home">返回首页</a>"""
EMPTY = '<a href="/home">返回首页</a>'
FIRST = "<h1>夜间阅览室开放</h1><article><p>请走北门。</p><p>二楼有灯。</p></article><footer><p>联系我们</p></footer>"
SECOND = "<article><p>请把书放回还书箱。</p></article>"
PAGES = {"/news/list.html": BOARD, "/empty": EMPTY, "/notice/12": FIRST, "/news/13": SECOND}


class Board(BaseHTTPRequestHandler):
    # 用途：按请求路径发送本机的模拟列表页或详情页，路径不存在时发送 404。
    def do_GET(self):
        if self.path not in PAGES:
            self.send_error(404)
            return
        data = PAGES[self.path].encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    # 用途：关闭本机服务器默认的访问日志，方便查看自测结果。
    def log_message(self, *args):
        return


# 用途：用本机网页依次检查网址拼接、标题配对、正文提取和整页收集，打印结果。
def check(base: str) -> None:
    page = base + "/news/list.html"
    a, b = base + "/notice/12", base + "/news/13"
    pairs = [("夜间阅览室开放", a), ("图书归还提醒", b)]
    rows = [
        {"title": "夜间阅览室开放", "url": a, "content": "请走北门。\n二楼有灯。"},
        {"title": "图书归还提醒", "url": b, "content": "请把书放回还书箱。"},
    ]
    tests = [
        (full_url, [("根目录", (page, "/notice/12"), a),
                    ("当前目录", (page, "13"), b),
                    ("完整地址", (page, a), a)]),
        (notice_pairs, [("两条通知", (page, BOARD), pairs), ("空列表", (page, EMPTY), [])]),
        (body_text, [("多段和页脚", (FIRST,), rows[0]["content"]),
                     ("单段", (SECOND,), rows[1]["content"]), ("没有正文", (EMPTY,), "")]),
        (collect, [("批量读取", (page,), rows), ("空公告栏", (base + "/empty",), [])]),
    ]
    for step, (fn, cases) in enumerate(tests, 1):
        for label, args, expected in cases:
            ok, _ = lesson.report(step, label, fn, args, expected)
            if not ok:
                return
        print(f"动手 {step} 通过。")
    print("本次收集到两条通知。")


# 笔记：为什么 urljoin 的第一个参数要用当前网页地址？举一个不以 / 开头的例子。
# 我的解释：因为不以 / 开头的链接是相对路径，urljoin 会根据当前网页地址拼接出完整网址。
# 例如当前网页是 https://example.org/books/list.html，链接是 cover.png，那么完整网址就是 https://example.org/books/cover.png。


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 0), Board) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            check(f"http://127.0.0.1:{server.server_port}")
        finally:
            server.shutdown()
