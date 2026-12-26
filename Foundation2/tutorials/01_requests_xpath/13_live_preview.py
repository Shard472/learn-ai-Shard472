r"""实战 1 | 用第 12 课的循环读取三条真实通知

F5 只做离线测试。写完一个 pass，3/3 后可从工作区根目录运行
& .\Foundation2\.venv\Scripts\python.exe .\Foundation2\tutorials\01_requests_xpath\13_live_preview.py --live
联网只预览，不落盘，不下载附件。CSV 在内存里写入、读回，检查后释放。

列表页 → read_list → 每条摘要的 url → 详情页 → complete_notice
   └→ next_page_url                         └→ 附件计数
第 12 课的 load_tree 从字典读页面，这次用 load_live_tree 读取网页。
两者都要返回 HTML 树，所以你写的 collect_notices 不需要变。
"""

import sys
import time
import traceback
from importlib import import_module
from unittest.mock import patch

import requests
from lxml import html

pipeline = import_module("12_notice_pipeline")
START = "https://jwch.fzu.edu.cn/jxtz.htm"


# 动手 1 | 用之前写过的 fzu_notice.py 做参考。这里只处理给你的响应，不再发请求。
# 输入  response 是 requests.Response 对象，页面按 UTF-8 编码，开头可能带 BOM。
# ① 检查 HTTP 状态。错误交给调用方处理，别把错误页当成通知。
# ② 读取 response.text 之前，把 response.encoding 设为 "utf-8-sig"。
# ③ 用 html.fromstring(...) 把网页文本变成树并返回。
# 例子  输入正文 b'<p>hello</p>'，返回的树调用 .xpath('//p/text()') 得到 ['hello']。
# 用途：检查网页响应并解码，返回可用 XPath 查询的 HTML 树。
def parse_page(response: requests.Response) -> html.HtmlElement:
    response.raise_for_status()
    response.encoding = "utf-8-sig"
    return html.fromstring(response.text)


# 用途：模拟一个网页响应，展示输入、预期、实际输出并判断是否通过。
def run_case(label, status, source, query, expected):
    response = requests.Response()
    response.status_code = status
    response.url = "https://example.org/board.htm"
    response.encoding = "ISO-8859-1"
    response._content = source.encode("utf-8-sig")
    print(f"\n── {label} ──")
    print("输入", status, repr(source), "检查", query)
    print("预期", type(expected).__name__, repr(expected))
    print("┌ 你的调试输出")
    try:
        tree = parse_page(response)
        actual = tree.xpath(query) if isinstance(tree, html.HtmlElement) else tree
        ok = isinstance(tree, html.HtmlElement) and actual == expected
    except requests.HTTPError as error:
        actual = type(error).__name__
        ok = status == 404 and error.response is response
    except Exception:
        print("└ 函数异常\n", traceback.format_exc())
        return False
    print("└ 调试结束")
    print("实际", type(actual).__name__, repr(actual))
    print("通过" if ok else "未通过")
    return ok


# 用途：禁止离线测试发出 HTTP 请求，打印组末成绩、失败项和汇总。
def check():
    cases = [
        ("列表中文", 200, '<ul><li><a href="a.htm">新书上架</a></li></ul>', "//a/text()", ["新书上架"]),
        ("详情嵌套", 200, "<p>借阅<span>星图</span></p>", "//p//text()", ["借阅", "星图"]),
        ("页面不存在", 404, "<p>已移除</p>", "//p/text()", "HTTPError"),
    ]
    failed = []
    with patch.object(requests.Session, "send", side_effect=AssertionError("已有响应，无需再请求")):
        for case in cases:
            if not run_case(*case):
                failed.append(case[0])
    score = f"动手 1 · 测试已通过 {len(cases) - len(failed)}/{len(cases)}"
    print(score)
    print("\n========== 测试汇总 ==========")
    print(score)
    if failed:
        print("待检查", "、".join(failed))
    return not failed


# 用途：每次访问前暂停一秒，读取公开通知页面，交给动手 1 解析。
def load_live_tree(url):
    if not url.startswith("https://jwch.fzu.edu.cn/"):
        raise ValueError("预览仅处理本站页面")
    print("读取", url)
    time.sleep(1)
    return parse_page(requests.get(url, timeout=10))


# 用途：临时切换到真实页面读取函数，预览最多三条通知并核对内存 CSV。
def preview():
    original_count = pipeline.files.fetch_count

    # 用途：查询计数前也暂停一秒，返回次数或 None。
    def slow_count(address):
        time.sleep(1)
        return original_count(address)

    with patch.object(pipeline, "load_tree", load_live_tree), patch.object(
        pipeline.files, "fetch_count", slow_count
    ):
        rows = pipeline.collect_notices(START, 3)
    if not rows:
        print("没有匹配到通知，先检查列表页 HTML。")
        return
    pipeline.csv_preview(rows)
    for row in rows:
        print(row["date"], row["publisher"], row["title"])
        print(row["url"], "正文字数", len(row["content"]), "附件数", len(row["attachments"]))
        print("正文开头", row["content"][:60])
        for item in row["attachments"]:
            print(item["name"], "下载次数", item["count"] if item["count"] is not None else "未知")
    print("CSV 读回一致", len(rows), "条，独立网址", len({r["url"] for r in rows}),
          "非空正文", sum(bool(r["content"]) for r in rows))


if __name__ == "__main__":
    if check() and "--live" in sys.argv:
        preview()
