"""第 14 课 | 编辑 ../../homework/web_scraping/01_fzu_notices/notices.py 中的 collect_page，再回到本文件按 F5。
全程离线。每个测试使用独立的临时 CSV，不读写你的作业数据。

例子：签到表已有甲，名单依次出现甲、乙、丙。签到人数上限是 2。
已签到 {'甲'} → 跳过甲 → 写入乙 → 更新集合 {'甲', '乙'} → 不再读取丙。
修改同一个集合时，函数内的 seen.add(...) 在函数外也能看到。
"""
import csv
import json
import sys
import traceback
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from lxml import html

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "homework" / "web_scraping" / "01_fzu_notices"))
import notices as app

BASE = "https://example.org/"
HOME = BASE + "board.htm"
NEXT = BASE + "board/2.htm"
PAGES = {
    HOME: """<div><ul class="list-gl">
        <li><span>2030-01-01</span>【书库】<a href="/A">甲</a></li>
        <li><span>2030-01-02</span>【书库】<a href="/B">乙</a></li>
        <li><span>2030-01-03</span>【书库】<a href="/C">丙</a></li>
        </ul><a href="board/2.htm">下页</a></div>""",
    NEXT: """<ul class="list-gl">
        <li><span>2030-01-03</span>【书库】<a href="/C">丙</a></li>
        <li><span>2030-01-04</span>【书库】<a href="/D">丁</a></li></ul>""",
    BASE + "A": '<div class="v_news_content"><p>星图,上架</p></div>',
    BASE + "B": '<div class="v_news_content"><p> </p></div>',
    BASE + "C": """<main><div class="v_news_content"><p>开放</p></div>
        <ul><li><a href="/system/_content/download.jsp?owner=1&amp;wbfileid=2">地图.pdf</a></li></ul></main>""",
    BASE + "D": '<div class="v_news_content"><p>借阅</p></div>',
}


# 用途：模拟两页通知，检查详情访问顺序、实际 CSV 行和重启后的去重行为。
def run_case(name, limit, want_calls, want_saved, resume=False):
    calls = []
    interrupted = False

    # 用途：返回离线 HTML 树，断网测试时在访问第二篇详情时中断一次。
    def fake_tree(url):
        nonlocal interrupted
        if url not in (HOME, NEXT):
            calls.append(url.removeprefix(BASE))
        if resume and url == BASE + "B" and not interrupted:
            interrupted = True
            raise app.requests.Timeout("模拟断网")
        return html.fromstring(PAGES[url])

    print(f"\n── {name} ──")
    print("输入：第一页 A、B、C；第二页 C、D。B 无正文。总目标", limit)
    print("预期详情访问", want_calls, "预期保存", want_saved)
    print("┌ 你的调试输出")
    try:
        with TemporaryDirectory() as folder, patch.object(app, "load_tree", fake_tree), \
                patch.object(app, "fetch_count", return_value=0), \
                patch.object(app.requests.Session, "send", side_effect=AssertionError("测试不能联网")):
            path = Path(folder) / "demo.csv"
            if resume:
                try:
                    app.crawl(HOME, limit, path)
                except app.requests.Timeout:
                    print("断网时已保存", app.saved_urls(path))
                    if app.saved_urls(path) != {BASE + "A"}:
                        raise AssertionError("第一条必须及时写盘")
                else:
                    raise AssertionError("未观察到预期中断")
            count = app.crawl(HOME, limit, path)
            rows = []
            if path.exists():
                with path.open(encoding="utf-8-sig", newline="") as stream:
                    rows = list(csv.DictReader(stream))
            saved = [r["url"].removeprefix(BASE) for r in rows]
            ok = saved == want_saved and calls == want_calls and count == len(saved)
            for row in rows:
                if row["url"] == BASE + "C":
                    attachments = json.loads(row["attachments"])
                    ok = ok and attachments[0]["count"] == 0 and attachments[0]["name"] == "地图.pdf"
            print("└ 调试结束")
            print("实际详情访问", calls, "实际保存", saved, "CSV 行数", len(rows))
    except Exception:
        print("└ 函数异常\n", traceback.format_exc().rstrip())
        return False
    print("通过" if ok else "未通过")
    return ok


# 用途：执行离线测试，显示每组和总成绩，以及需要修改的测试点。
def check():
    cases = [
        ("达到目标就停", 1, ["A"], ["A"]),
        ("跳过空正文", 2, ["A", "B", "C"], ["A", "C"]),
        ("跨页去重", 3, ["A", "B", "C", "D"], ["A", "C", "D"]),
        ("断网后重新启动", 2, ["A", "B", "B", "C"], ["A", "C"], True),
    ]
    failed = [case[0] for case in cases if not run_case(*case)]
    score = f"动手 1 · 测试已通过 {len(cases) - len(failed)}/{len(cases)}"
    print(score)
    print("\n========== 测试汇总 ==========")
    print(score)
    if failed:
        print("待检查", "、".join(failed))


if __name__ == "__main__":
    check()
