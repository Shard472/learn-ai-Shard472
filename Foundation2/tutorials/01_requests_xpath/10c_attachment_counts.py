r"""第 10 课 C | 给通知里的附件补上下载次数

F5 离线自测。先做动手 1，再做动手 2。只需要改两处 pass。
全部通过后，在仓库根目录的 PowerShell 中执行
& .\Foundation2\.venv\Scripts\python.exe .\Foundation2\tutorials\01_requests_xpath\10c_attachment_counts.py --live
实战只读一篇公开通知，最多查第一个附件的次数，不需要下载文件。
"""

import json
import sys
import traceback
from importlib import import_module
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import requests
from lxml import html

links = import_module("10_attachment_links")
counts = import_module("10b_download_counts")
COUNT_URL = "https://jwch.fzu.edu.cn/system/resource/code/news/click/clicktimes.jsp"
PAGE = "https://example.org/info/10/42.htm"
ADDRESS = "https://example.org/system/_content/download.jsp?owner=7&wbfileid=42"
SAMPLE = """<ul>
<li><a href="/system/_content/download.jsp?owner=7&amp;wbfileid=42">星图.pdf</a></li>
<li><a href="/home">首页</a></li>
<li><a href="/system/_content/download.jsp?wbfileid=86&amp;owner=7">目录.xlsx</a></li>
</ul>"""


# 动手 1 | 查一个附件的次数
# 先看这个独立例子。假设库存接口返回 {"stock": 0}。
# params = {"book_id": "17"}
# response = requests.get(STOCK_URL, params=params, timeout=10)
# response.raise_for_status()   # HTTP 出错会抛异常，这一步不要赋值给 response
# data = response.json()        # dict，得到 {"stock": 0}
# print(data.get("stock"))      # int，得到 0
#
# 输入  address 是附件下载链接 ADDRESS。只从它取参数，不能向它发请求。
# ① 用 counts.count_params(address) 得到字典，空字典就直接返回 None。
# ② 用 requests.get 向 COUNT_URL 发送一次请求，传入上一步的 params 和 timeout=10。
# ③ 检查 HTTP 状态，解析 JSON，交给 counts.read_count(data)，返回它的结果。
# ④ 用 try/except requests.RequestException 捕获网络、HTTP 和 requests 的 JSON 解码异常。
#    出错时可打印错误原因，返回 None。不要把合法的 0 改成 None。
# 样例响应 {"wbnewsid": 42, "wbshowtimes": 15}，预期返回整数 15。
# 用途：根据一个下载链接查询下载次数，无法获得次数时返回 None。
def fetch_count(address: str) -> int | None:
    params = counts.count_params(address)
    if not params:
        return None
    try:
        response = requests.get(COUNT_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        return counts.read_count(data)
    except requests.RequestException as error:
        print("下载次数查询失败", error)
        return None



# 动手 2 | 把第 10 课的四个函数串起来
# 输入  tree 是整篇通知的 HTML 树，page_url 是通知详情页网址。
# ① 建空列表，遍历 links.attachment_nodes(tree)。
# ② 每次用 links.read_attachment(node, page_url) 得到一个字典 row。
# ③ 取 row["url"] 调用 fetch_count，把结果存到 row["count"]，再追加整条 row。
# ④ 循环结束后返回列表。没有附件就返回 []，查不到次数也保留该附件。
# 复习  book = {"name": "星图"}，执行 book["stock"] = 0 后多了一个键值对。
# 预期  第一条为 {"name": "星图.pdf", "url": ADDRESS, "file_id": "42", "count": 15}
# 用途：按页面顺序返回附件字典列表，每个字典增加 count 字段。
def collect_attachments(tree, page_url: str) -> list[dict]:
    rows = []
    nodes = links.attachment_nodes(tree)
    for node in nodes:
        row = links.read_attachment(node,page_url)
        row["count"]=fetch_count(row["url"])
        rows.append(row)
    return rows
# 笔记 | 为什么要保留两个网址？address 和 COUNT_URL 各自用在哪一步？
# address 是附件的下载地址，用于提取文件编号和 owner，
# 根据这些信息构造查询参数 params。
# COUNT_URL 是查询附件下载次数的接口地址，
# 将 params 发送到该地址，就可以获得包含下载次数的响应。


# 以下为测试工具，先不用学。离线时在请求真正发出前，替换成虚构响应。
# 用途：展示从附件链接到响应字典再到整数的变化，不访问网络。
def demo():
    print("下载链接", ADDRESS)
    print("查询接口", COUNT_URL)
    print("10B 组装的参数", counts.count_params(ADDRESS))
    data = {"wbnewsid": 42, "wbshowtimes": 15}
    print("模拟响应", data)
    print("10B 读出的次数", counts.read_count(data))


# 用途：记录查询目标并模拟服务器响应，核对返回值和实际请求，返回是否通过。
def run_case(fn, label, source, replies, expected):
    calls = []
    errors = []

    # 用途：检查实际请求的网址、参数和超时，返回离线响应或抛出模拟超时。
    def offline_send(session, request, **kwargs):
        url = urlsplit(request.url)
        query = parse_qs(url.query)
        number = query.get("wbnewsid", [""])[0]
        calls.append(number)
        print("实际请求（已拦截）", request.url)
        want = {"owner": ["7"], "wbnewsid": [number], "type": ["wbnewsfile"], "randomid": ["nattach"]}
        if request.method != "GET" or request.url.split("?")[0] != COUNT_URL:
            errors.append("请用 GET 请求 COUNT_URL，检查是否误用了下载链接")
        if query != want or number not in replies:
            errors.append("请检查 params 是否来自 10B")
        if kwargs.get("timeout") != 10:
            errors.append("请设置 timeout=10")
        status, body = replies.get(number, (400, {}))
        if status == "timeout":
            raise requests.Timeout("模拟超时")
        response = requests.Response()
        response.status_code = status
        response.url = request.url
        response._content = body if isinstance(body, bytes) else json.dumps(body).encode()
        return response

    print(f"\n── {label} ──")
    print("输入", source)
    print("模拟响应（按编号）", replies)
    print("预期", type(expected).__name__, repr(expected))
    print("┌ 你的调试输出")
    try:
        args = (source,) if fn is fetch_count else (html.fromstring(source), PAGE)
        with patch.object(requests.Session, "send", offline_send):
            actual = fn(*args)
    except Exception:
        print("└ 函数抛出异常", traceback.format_exc())
        return False
    print("└ 调试结束")
    print("实际", type(actual).__name__, repr(actual))
    if sorted(calls) != sorted(replies):
        errors.append(f"预期查询编号 {list(replies)}，实际 {calls}")
    for error in errors:
        print(error)
    ok = not errors and actual == expected and type(actual) is type(expected)
    if ok and isinstance(actual, list):
        ok = all(type(row["count"]) is type(want["count"]) for row, want in zip(actual, expected))
    print("通过" if ok else "未通过")
    return ok


# 用途：分组运行离线样例，显示成绩和失败项，全部通过时返回 True。
def check():
    demo()
    normal = (200, {"wbnewsid": 42, "wbshowtimes": 15})
    zero = (200, {"wbnewsid": 86, "wbshowtimes": 0})
    first = {"name": "星图.pdf", "url": ADDRESS, "file_id": "42", "count": 15}
    second = {"name": "目录.xlsx", "url": PAGE.split("/info")[0] + "/system/_content/download.jsp?wbfileid=86&owner=7",
              "file_id": "86", "count": 0}
    groups = [
        (fetch_count, [
            ("正常查询", ADDRESS, {"42": normal}, 15),
            ("零次下载", second["url"], {"86": zero}, 0),
            ("缺编号，不发请求", ADDRESS.split("&")[0], {}, None),
            ("HTTP 错误，即使正文有数字也不能用", ADDRESS, {"42": (503, {"wbshowtimes": 99})}, None),
            ("响应并非 JSON", ADDRESS, {"42": (200, b"<html>error</html>")}, None),
            ("请求超时", ADDRESS, {"42": ("timeout", None)}, None),
        ]),
        (collect_attachments, [
            ("两个附件和一条导航", SAMPLE, {"42": normal, "86": zero}, [first, second]),
            ("第一条失败，仍要查第二条", SAMPLE, {"42": ("timeout", None), "86": zero},
             [dict(first, count=None), second]),
            ("无附件", "<ul><li>普通文字</li></ul>", {}, []),
        ]),
    ]
    scores, failed = [], []
    total = 0
    for step, (fn, cases) in enumerate(groups, 1):
        passed = 0
        for label, source, replies, expected in cases:
            if run_case(fn, label, source, replies, expected):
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
    return not failed


# 用途：读取一篇真实通知，只用第一个附件演示查询，打印文件名和次数。
def live():
    url = "https://jwch.fzu.edu.cn/info/1036/14970.htm"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    tree = html.fromstring(response.content.decode("utf-8-sig"))
    nodes = links.attachment_nodes(tree)
    if not nodes:
        print("这份通知未找到附件。")
        return
    row = links.read_attachment(nodes[0], response.url)
    count = fetch_count(row["url"])
    print(row["name"], "下载次数", count if count is not None else "未知")


if __name__ == "__main__":
    if check() and "--live" in sys.argv:
        live()
