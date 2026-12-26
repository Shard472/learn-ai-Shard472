"""第 12 课 | 把列表、详情、附件、翻页接在一起

按 F5，先看一条通知的输入和预期，再完成两个 pass。默认全程离线。
两页共四条列表记录，其中一条跨页重复。目标是三条不同的完整通知。
通过后自动演示 CSV 写入、读回和预览，使用内存文件，不覆盖磁盘上的文件。
"""
import csv
import io
import json
import traceback
from importlib import import_module
from pprint import pformat
from unittest.mock import patch

from lxml import html
import requests

clean = import_module("03_notice_csv")
listing = import_module("04_notice_list")
fields = import_module("08_missing_fields")
body = import_module("09_notice_content")
files = import_module("10c_attachment_counts")
pages = import_module("11_pagination")

BASE = "https://example.org"
HOME = BASE + "/board.htm"
SECOND = BASE + "/board/2.htm"
A, B, C = [BASE + "/info/" + n + ".htm" for n in ("1", "2", "3")]
PAGES = {
    HOME: """<div><ul class="list-gl">
        <li><span>2030-01-03</span>【书库】<a href="info/1.htm">星图   上架</a></li>
        <li><span>2030-01-02</span>【借阅处】<a href="info/2.htm">还书提醒</a></li>
        </ul><a href="board/2.htm">下页</a></div>""",
    SECOND: """<div><ul class="list-gl">
        <li><span>2030-01-02</span>【借阅处】<a href="../info/2.htm">还书提醒</a></li>
        <li><span>2030-01-01</span>【书库】<a href="../info/3.htm">新年开放</a></li>
        </ul><span>下页</span></div>""",
    A: """<main><div class="v_news_content"><p>新增<span>星图</span>。</p><p> 欢迎借阅。 </p></div>
        <ul><li><a href="/system/_content/download.jsp?owner=7&amp;wbfileid=42">目录.pdf</a></li></ul></main>""",
    B: '<div class="v_news_content"><p>请按时还书。</p></div>',
    C: """<main><div class="v_news_content"><p>上午开放。</p></div><ul>
        <li><a href="/system/_content/download.jsp?owner=7&amp;wbfileid=86">地图.pdf</a></li>
        <li><a href="/system/_content/download.jsp?owner=7&amp;wbfileid=99">日程.csv</a></li></ul></main>""",
}


# 动手 1 | 补全一条通知。只处理传进来的详情树，不用自己请求网页。
# 输入  row 是第 8 课返回的字典，含 title、url、date、publisher。tree 是详情页的树。
# 输出  返回一个新字典，保留原来的四个字段，清理标题，再加 content 和 attachments。
# 例子  book = {"name": "星图"}；copy = book.copy()；copy["stock"] = 0
#       book 仍是 {"name": "星图"}，copy 是 {"name": "星图", "stock": 0}。
# 工具  clean.clean_title(text) 合并多余空白；body.extract_content(tree) 返回多段正文。
#       files.collect_attachments(tree, 详情网址) 返回附件列表，练习里已模拟计数。
# 第一条中间结果  正文为 "新增星图。\n欢迎借阅。"，再用 clean.clean_title 压成一行。
# 第一条预期  title 为 "星图 上架"，content 为 "新增星图。 欢迎借阅。"，附件次数为 0。
# 无附件时保留 []，次数未知时保留 None。不要把列表提前转成字符串。
# 用途：补全一条通知的正文和附件，返回新字典，保持原列表记录不变。
def complete_notice(row: dict, tree) -> dict:
    row_copy = row.copy()
    row_copy["title"] = clean.clean_title(row_copy["title"])
    row_copy["content"] = clean.clean_title(body.extract_content(tree))
    row_copy["attachments"] = files.collect_attachments(tree, row_copy["url"])
    return row_copy


# 动手 2 | 跨页收集。limit 限制的是通知条数，包括起点的页数限制留在第 11 课。
# 输入  HOME, 3。列表顺序是 A、B / B、C，预期按顺序返回 A、B、C 三个完整字典。
# 工具  load_tree(url) 读取离线页面；read_list(tree, 当前页网址) 返回本页的列表记录。
#       pages.next_page_url(tree, 当前页网址) 得到下页网址或 None。
# 规则  ① 用 while 翻页，记住访问过的列表页。limit 为 0 时不能读取任何页面。
#       ② 每页用 for 遍历记录，用详情网址去重，重复时不要再加载详情。
#       ③ 详情树和列表树用不同变量名。每条详情交给动手 1，结果追加到列表。
#       ④ 达到 limit 立即停止，不能多读下一条或下一页。到了末页就返回已有结果。
# 提示  记录已见网址可用集合。seen = set()；seen.add("A")；"A" in seen 得到 True。
#       集合只负责查重。最终结果用列表保存，保留通知顺序。
# 用途：返回不超过 limit 条的完整通知列表，避免重复访问列表页和详情页。
def collect_notices(start_url: str, limit: int) -> list[dict]:
    rows = []
    visited_pages = set()
    seen_urls = set()
    now_url = start_url
    while now_url and now_url not in visited_pages and len(rows) < limit:
        visited_pages.add(now_url)
        list_tree = load_tree(now_url)
        page_rows = read_list(list_tree, now_url)
        for row in page_rows:
            url = row["url"]
            if url in seen_urls:
                continue
            else:
                seen_urls.add(url)
                detail_tree = load_tree(url)
                rows.append(complete_notice(row, detail_tree))
            if len(rows) >= limit:
                return rows
        now_url = pages.next_page_url(list_tree, now_url)
    return rows

# 笔记 | 为什么不能把列表页的 tree 覆盖成详情页的 tree 后再找“下页”？
# 我的解释：这两个不是同一个 tree，前者是外面那层通知列表，后者是通知详情


# 用途：模拟读取页面，打印访问顺序并返回 HTML 树，避免测试时重复请求网站。
def load_tree(url):
    print("读取", url)
    if url in VISITS:
        raise AssertionError("重复读取，请在 load_tree 之前检查网址")
    VISITS.append(url)
    return html.fromstring(PAGES[url])


# 用途：复用第 4 和第 8 课的函数，返回当前页所有有效的列表记录。
def read_list(tree, page_url):
    return fields.collect_valid(listing.notice_nodes(tree), page_url)


VISITS = []
COLUMNS = ["title", "publisher", "date", "url", "content", "attachments"]


# 用途：将每条通知写成一行 CSV，读回并检查内容，返回 CSV 文本供预览。
def csv_preview(rows):
    with io.StringIO(newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNS)
        writer.writeheader()
        for row in rows:
            record = row.copy()
            record["attachments"] = json.dumps(row["attachments"], ensure_ascii=False)
            writer.writerow(record)
        stream.seek(0)
        restored = list(csv.DictReader(stream))
        for record in restored:
            record["attachments"] = json.loads(record["attachments"])
        if restored != rows:
            raise AssertionError("CSV 读回结果与写入前不一致")
        return stream.getvalue()


# 用途：根据虚构编号返回模拟次数，分别覆盖零次、非零和未知。
def offline_count(address):
    return {"42": 0, "86": 15, "99": None}[files.counts.count_params(address)["wbnewsid"]]


# 用途：构造独立的附件预期值，供自测对比名称、编号、链接和次数。
def expected_file(name, number, count):
    return {"name": name, "file_id": number, "count": count,
            "url": BASE + "/system/_content/download.jsp?owner=7&wbfileid=" + number}


EXPECTED = [
    dict(title="星图 上架", publisher="书库", date="2030-01-03", url=A,
         content="新增星图。 欢迎借阅。", attachments=[expected_file("目录.pdf", "42", 0)]),
    dict(title="还书提醒", publisher="借阅处", date="2030-01-02", url=B,
         content="请按时还书。", attachments=[]),
    dict(title="新年开放", publisher="书库", date="2030-01-01", url=C,
         content="上午开放。", attachments=[expected_file("地图.pdf", "86", 15), expected_file("日程.csv", "99", None)]),
]


# 用途：显示输入、预期与实际结果，核对读取顺序及原字典是否变化，返回是否通过。
def run_case(step, label, arg, expected, visits):
    VISITS.clear()
    print(f"\n── {label} ──")
    if step == 1:
        row = read_list(html.fromstring(PAGES[HOME if arg < 2 else SECOND]), HOME if arg < 2 else SECOND)[0 if arg == 0 else 1]
        before = row.copy()
        source = PAGES[row["url"]]
        print("输入 dict", row, "\n详情 HTML", source)
    else:
        print("输入", HOME, "limit =", arg, "\n预期读取", visits)
    print("预期", type(expected).__name__, pformat(expected, sort_dicts=False))
    print("┌ 你的调试输出")
    try:
        if step == 1:
            actual = complete_notice(row, html.fromstring(source))
        else:
            actual = collect_notices(HOME, arg)
    except Exception:
        print("└ 函数抛出异常\n", traceback.format_exc().rstrip())
        return False
    print("└ 调试结束")
    print("实际", type(actual).__name__, pformat(actual, sort_dicts=False))
    ok = actual == expected and type(actual) is type(expected)
    if step == 1 and row != before:
        print("原字典被修改了，请先复制再补字段。")
        ok = False
    if VISITS != visits:
        print("实际读取", VISITS, "请检查去重和停止条件。")
        ok = False
    if ok and step == 2 and arg == 10:
        try:
            print("CSV 预览（含表头）\n" + csv_preview(actual))
        except Exception:
            print(traceback.format_exc())
            ok = False
    print("通过" if ok else "未通过")
    return ok


# 用途：在离线环境运行两组练习，显示各组成绩、总成绩和待检查项。
def check():
    groups = [
        [("零次下载", 0, EXPECTED[0], []), ("无附件", 1, EXPECTED[1], []),
         ("多附件含未知次数", 2, EXPECTED[2], [])],
        [("零条", 0, [], []), ("第一页中途停止", 1, EXPECTED[:1], [HOME, A]),
         ("页尾刚好够数", 2, EXPECTED[:2], [HOME, A, B]),
         ("跨页去重并读回 CSV", 10, EXPECTED, [HOME, A, B, SECOND, C])],
    ]
    scores, failed = [], []
    total = 0
    with patch.object(files, "fetch_count", offline_count), patch.object(
        requests.Session, "send", side_effect=AssertionError("本课离线，请用 load_tree")
    ):
        for step, cases in enumerate(groups, 1):
            passed = 0
            for case in cases:
                if run_case(step, *case):
                    passed += 1
                else:
                    failed.append(case[0])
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
