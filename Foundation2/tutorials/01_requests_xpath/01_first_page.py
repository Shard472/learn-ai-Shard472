"""第一课 | 从一页通知里取出标题和链接

先直接运行一次。若提示找不到 requests 或 lxml，在 VS Code 按 Ctrl+Shift+P，
选择 Python: Select Interpreter，选 Foundation2 下的 .venv/Scripts/python.exe。
也可以在工作区根目录的 PowerShell 运行下面这条命令：
./Foundation2/.venv/Scripts/python.exe ./Foundation2/tutorials/01_requests_xpath/01_first_page.py

先对照每题的输入和预期，再运行看实际值。下方的本地网页服务不用背。
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from pprint import pformat
from inspect import signature

import requests
from lxml import html


# 这是练习网页。浏览器会把标签画成页面，Python 先拿到的是带标签的文字。
# h1 是栏目名，ul 是列表，li 是其中一条。a 标签中间是可点的文字，
# href 里的值是点击后要去的地址。观察最后一行，它也有 a，但不属于通知。
PAGE = """<html><body>
  <h1>图书馆公告栏</h1>
  <ul>
    <li><a href="/notice/12">夜间阅览室开放</a></li>
    <li><a href="/notice/13">图书归还提醒</a></li>
  </ul>
  <a href="/home">返回首页</a>
</body></html>"""


# 动手 1 | 拿到网页
# 函数参数 url 是网页地址。requests.get 会向这个地址发出一次 GET 请求。
# 假设地址存在变量 address 里，写法如下：
#     response = requests.get(address, timeout=5)
#     response.raise_for_status()
#     print(response.text)
# timeout 限制等待时间，raise_for_status() 遇到 404、500 等错误会抛出异常。
# response 是响应对象。response.text 才是后面要处理的字符串。
# 任务：用传进来的 url 请求一次，检查状态，再把网页文字 return 给自测。
# 不要直接返回 PAGE。稍后测试会换一个地址。
#
# 输入示例  url = 本地练习地址 + "/other"
# 中间结果  请求成功时状态码为 200，response.text 里保留 HTML 标签。
# 预期输出  '<ul><li><a href="/notice/42">失物招领</a></li></ul>'（str）
# 自查提示  换成 /missing 时应抛出 HTTPError（404），不会返回网页正文。
# 用途：请求指定网址，检查 HTTP 状态，成功后返回网页源代码字符串。
def fetch_page(url: str) -> str:
    response = requests.get(url, timeout=5)
    response.raise_for_status()
    return response.text


# 动手 2 | 用 XPath 取通知标题
# 先把网页文字解析成一棵树。用路径从树里挑出需要的内容。
#     tree = html.fromstring(source)
#     names = tree.xpath("//h1/text()")
# 上例得到 ["图书馆公告栏"]。即使只找到一项，这个查询返回的也是列表。
# //li 表示找页面中所有 li，/a 选中它直接包含的 a，/text() 取文字。
# 任务：把这三段拼成一条路径，返回所有通知标题组成的列表，保持原顺序。
# 想一想，如果直接从 //a 开始，末尾会多出哪一项？
#
# 输入示例  source = PAGE（上方含两条通知和返回首页的网页）
# 中间结果  第一条 li 中的 a 是 <a href="/notice/12">夜间阅览室开放</a>。
# 预期输出  ["夜间阅览室开放", "图书归还提醒"]（list）
# 自查提示  检查结果里有没有多出“返回首页”。
# 用途：从网页源码中按顺序提取列表项里的链接文字，返回标题列表。
def titles(source: str) -> list[str]:
    tree = html.fromstring(source)
    return tree.xpath("//li/a/text()")


# 动手 3 | 同一个标签，换一个取值位置
# <img src="/cover.jpg"> 可以用 //img/@src 取出图片地址。
# @ 表示取属性。复用上一题选择 a 的部分，改成取它的 href 属性。
# 任务：返回通知的相对链接列表。本题不用拼接域名。
#
# 输入示例  source = '<ul><li><a href="/notice/42">失物招领</a></li></ul>'
# 中间结果  同一个 a 元素的文字是“失物招领”，href 是 "/notice/42"。
# 预期输出  ["/notice/42"]（list）
# 自查提示  只有一项也要保留列表。没有通知时返回 []。
# 用途：从网页源码中按顺序提取列表项里链接的 href，返回原始网址列表。
def links(source: str) -> list[str]:
    tree = html.fromstring(source)
    return tree.xpath("//li/a/@href")


# 以下是实验环境。只在本机开启临时服务，程序结束时关闭。
OTHER = '<ul><li><a href="/notice/42">失物招领</a></li></ul>'


class Board(BaseHTTPRequestHandler):
    # 用途：处理本机练习网页的 GET 请求，向请求方发送对应页面，找不到页面时发送 404。
    def do_GET(self) -> None:
        page = {"/board": PAGE, "/other": OTHER}.get(self.path)
        if page is None:
            self.send_error(404)
            return
        body = page.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    # 用途：关闭本机服务器默认的访问日志，让终端只显示练习输出。
    def log_message(self, *args) -> None:
        pass  # 服务日志，无需修改



# 自测工具 | 下面的代码负责展示数据，练习时不用改。


# 用途：返回适合在自测里显示的类型名称，特别标出 XPath 提取的字符串。
def type_label(value):
    if isinstance(value, str) and hasattr(value, 'is_text'):
        return 'str（XPath 提取的字符串）'
    return type(value).__name__


# 用途：把自测数据转成便于阅读的字符串，遇到 HTML 节点时展开标签。
def display(value):
    if isinstance(value, html.HtmlElement):
        return html.tostring(value, encoding="unicode", with_tail=False).strip()
    if isinstance(value, list) and value and all(isinstance(x, html.HtmlElement) for x in value):
        return "[\n" + "\n".join(display(x) for x in value) + "\n]"
    if isinstance(value, str) and value.startswith("<") and "\n" in value:
        return value
    return pformat(value, width=84, sort_dicts=False)


# 用途：运行一个测试样例，打印输入和结果，返回（是否通过，实际返回值）。预期的 404 单独判断。
def report(step, label, fn, args, expected, *, missing=False):
    print(f"\n========== 动手 {step} | {fn.__name__} · {label} ==========")
    for key, value in signature(fn).bind(*args).arguments.items():
        print(f"输入 {key} ({type_label(value)})\n{display(value)}")
    if missing:
        print("预期异常 HTTPError (404)")
    else:
        print(f"预期输出 ({type_label(expected)})\n{display(expected)}")
    try:
        actual = fn(*args)
    except Exception as error:
        print(f"实际异常 ({type(error).__name__})\n{error}")
        if missing and isinstance(error, requests.HTTPError) and error.response is not None and error.response.status_code == 404:
            print("检查结果  通过")
            return True, None
        print("检查结果  未通过，请看下方报错行号。")
        raise
    print(f"实际输出 ({type_label(actual)})\n{display(actual)}")
    ok = not missing and actual == expected
    if not ok and actual is None:
        print("提示  看看有没有漏写 return，print 只负责显示。")
    print("检查结果  通过" if ok else "检查结果  未通过")
    return ok, actual


# 用途：用本机网页检查请求、标题和链接提取，打印每个样例的结果。
def check(base: str) -> None:
    print("练习地址", base + "/board")
    sources = []
    for path, expected in [("/board", PAGE), ("/other", OTHER)]:
        ok, source = report(1, path, fetch_page, (base + path,), expected)
        if not ok:
            print("检查是否使用了传入的 url，并返回 response.text。")
            return
        sources.append(source)
    ok, _ = report(1, "页面不存在", fetch_page, (base + "/missing",), None, missing=True)
    if not ok:
        print("请检查 raise_for_status()。")
        return
    sources.append('<a href="/home">返回首页</a>')
    for step, fn, cases in [
        (2, titles, [["夜间阅览室开放", "图书归还提醒"], ["失物招领"], []]),
        (3, links, [["/notice/12", "/notice/13"], ["/notice/42"], []]),
    ]:
        for label, source, expected in zip(["公告栏", "失物招领", "只有导航"], sources, cases):
            ok, _ = report(step, label, fn, (source,), expected)
            if not ok:
                return
        print(f"动手 {step} 通过。")


# 笔记：同一个 a 标签，/text() 和 /@href 分别拿到了什么？
# 我的解释：拿到了 a 标签中间的文字和 href 属性的值。前者是可点的文字，后者是点击后要去的地址。


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 0), Board) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            check(f"http://127.0.0.1:{server.server_port}")
        finally:
            server.shutdown()
