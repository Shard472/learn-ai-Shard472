"""第 7 课实战 | 把 fzu_notice.py 从“一条”改成“一页”

改代码时打开 fzu_notice.py，离线检查时切回本文件按 F5。
本文件用模拟响应替换你作业中的 requests.get，打印照常显示。
不用改本文件。通过后再切回 fzu_notice.py 按 F5，访问一次真实列表页。
"""

# 复盘 | 假如每轮都重新给 rows 赋值，最后会剩什么？
# 第 1 轮  [] → append("甲") → ["甲"]
# 第 2 轮  [] → append("乙") → ["乙"]
# 第 3 轮  [] → append("丙") → ["丙"]
# 最后一次 append 仍会执行。如果输入为空，循环一次也不执行，
# 又只在循环内定义了 rows，那么 return rows 时变量还没赋值。
# 动手 1 | 在 fzu_notice.py 里接入第 7 课
# 先保留原来的请求、解码、解析和 nodes 查询。列表页只需请求一次。
# 回顾第 6 课  fields = import_module("05_notice_fields")
# 仿照这行，给 07_collect_page 起一个模块名。文件名不带 .py。
# 在打印通知数量后调用该模块的 collect_rows，把结果保存到 rows。
# 两个参数依次是整份节点列表 nodes 和当前列表页网址 url。
# 可以暂时 print(rows)，确认三条都在，再换成动手 2 的输出。
# 输入  三个 li，标题按顺序是 星图展览、夜间开放、还书提醒。
# 预期  rows 是包含 3 个字典的列表。列表为空时应得到 []。
# 自查  print(len(nodes), len(rows)) 在这个样例中应显示 3 3。
# 检查器会记录你是否调用了第 7 课函数，以及它收到了什么、返回了几条。

# 动手 2 | 替换原来 if nodes: 内只处理 nodes[0] 的代码
# 已经有了 rows，每轮取到的 row 是字典。这里不需要再对 row 调用 xpath。
# 独立示例
# books = [{"name": "星图", "shelf": "A3"}, {"name": "海图", "shelf": "B1"}]
# for book in books:
#     print(f"书名：{book['name']}")
#     print(f"位置：{book['shelf']}")
# 外层字符串用双引号，字典键用单引号。
# 要求  按顺序打印每条记录的 title、url、date、publisher。每个字段单独一行。
# 标签沿用下面的写法，中文冒号和英文冒号均可，空行随意。无部门时保留空值。
# 预期第一条（后面还有两条）
# 标题：星图展览
# 完整网址：https://jwch.fzu.edu.cn/info/21.htm
# 发布日期：2030-02-03
# 发布部门：资料室
# 保留原有的空列表提示。打印完不需要访问任何详情页。
# 旧的 urljoin 和 fields 如果已经没有用到，可以自行整理。

# 以下为离线检查工具。检查你保存到磁盘的脚本，调试输出原样显示。
import io
from contextlib import redirect_stdout
from importlib import import_module
from pathlib import Path
import runpy
import traceback
from unittest.mock import patch

import requests

lesson = import_module("07_collect_page")
URL = "https://jwch.fzu.edu.cn/jxtz.htm"
SAMPLE = """<ul class="nav"><li><a href="/">首页</a></li></ul>
<ul class="list-gl">
<li><span> 2030-02-03 </span>【资料室】<a href="info/21.htm">星图展览</a></li>
<li><span>2030-02-02</span>【阅览室】<a href="/info/22.htm">夜间开放</a></li>
<li><span>2030-02-01</span><a href="info/23.htm">还书提醒</a></li>
</ul>"""
EXPECTED = [
    ("星图展览", URL.replace("jxtz.htm", "info/21.htm"), "2030-02-03", "资料室"),
    ("夜间开放", URL.replace("jxtz.htm", "info/22.htm"), "2030-02-02", "阅览室"),
    ("还书提醒", URL.replace("jxtz.htm", "info/23.htm"), "2030-02-01", ""),
]
# 用途：用模拟列表页运行同目录的作业，返回请求次数、收集过程、屏幕输出和异常信息。
def run_case(source):
    response = requests.Response()
    response.status_code = 200
    response.url = URL
    response._content = source.encode("utf-8-sig")
    output = io.StringIO()
    calls = []
    original = lesson.collect_rows

    # 用途：记录作业传入的节点数量、网址和返回值，实际采集仍交给你的第 7 课函数。
    def observe(nodes, page_url):
        rows = original(nodes, page_url)
        calls.append((len(nodes), page_url, rows))
        return rows

    error = ""
    with patch.object(requests, "get", return_value=response) as get, \
            patch.object(lesson, "collect_rows", observe), redirect_stdout(output):
        try:
            runpy.run_path(str(Path(__file__).with_name("fzu_notice.py")), run_name="__main__")
        except Exception:
            error = traceback.format_exc()
    print("┌ 作业原始输出")
    print(output.getvalue(), end="")
    print("└ 输出结束")
    if error:
        print(error)
    return get.call_count, calls, output.getvalue(), error


# 用途：按字段核对非空页的收集和打印结果，再检查空页处理，分组显示通过数。
def check():
    print("输入：3 条通知，另有一个导航链接")
    count, calls, output, error = run_case(SAMPLE)
    expected_rows = [dict(zip(("title", "url", "date", "publisher"), row)) for row in EXPECTED]
    print("预期：调用一次 collect_rows，传入 3 个节点和列表页网址，返回 3 条记录。")
    print("实际调用记录（输入数量，网址，返回值）", calls)
    scores = [
        ("列表页只请求一次", count == 1),
        ("整页传给第 7 课函数，四个字段都正确", calls == [(3, URL, expected_rows)]),
    ]
    print(f"动手 1 · 测试已通过 {sum(ok for _, ok in scores)}/{len(scores)}")
    labels = ("标题", "完整网址", "发布日期", "发布部门")
    for label in labels:
        values = []
        for line in output.splitlines():
            key, sep, value = line.replace("：", ":", 1).partition(":")
            if sep and key.strip() == label:
                values.append(value.strip())
        want = [row[labels.index(label)] for row in EXPECTED]
        print(label, "预期", want, "实际", values)
        scores.append((label + "按顺序出现三次", values == want))
    scores.append(("整页运行无异常", not error))
    print("\n输入：空公告栏，预期有未匹配提示")
    _, _, empty, err = run_case('<ul class="list-gl"></ul>')
    scores.append(("空页正常提示", not err and ("没有匹配" in empty or "没有通知" in empty)))
    print(f"动手 2 · 测试已通过 {sum(ok for _, ok in scores[2:])}/{len(scores[2:])}")
    print("\n========== 测试汇总 ==========")
    for step, tests in [(1, scores[:2]), (2, scores[2:])]:
        print(f"动手 {step} · 测试已通过 {sum(ok for _, ok in tests)}/{len(tests)}")
        for name, ok in tests:
            if not ok:
                print("待检查", name)
    print(f"总计通过 {sum(ok for _, ok in scores)}/{len(scores)}")


# 笔记 | nodes[0] 和 rows[0] 分别是什么类型？哪个可以用 ["title"]？
if __name__ == "__main__":
    if Path(__file__).with_name("fzu_notice.py").is_file():
        check()
    else:
        print("尚未测试。请先按第 06 课在同目录新建 fzu_notice.py，再按本课要求完成整页采集。")
