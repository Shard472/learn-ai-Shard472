"""第 24 课 | 一条回答一行，写出并读回 CSV

在 Foundation2 的 .venv 中按 F5。保留同目录的第 20～23 课，只改三个 pass。
全程离线。单项测试各自使用临时目录，不依赖前一个动手的答案。
三组通过后自动跑两项联测。默认只用临时文件，不改正式作业。
想保留虚构样例，在 02_playwright 目录运行 ../../.venv/Scripts/python.exe 24_export_answers.py --demo
联测通过后会在旁边的“示例输出”新建一份带随机后缀的 CSV，不覆盖旧文件。
"""
import csv
from copy import deepcopy
from importlib import import_module
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import traceback
from uuid import uuid4

FIELDS = ["问题名", "问题具体内容", "回答信息"]

# 第 23 课 split_results(logs)["ready"] 的结构如下。只传 ready，不把 issues 写进 CSV。
SAMPLE = [
    {"title": "哪天开放？", "description": "周末呢？", "answers": ["周六", "周日"]},
    {"title": "能借吗？", "description": "", "answers": ["可以"]},
]

# 动手 1 | 外层逐题，内层逐条回答。每次内层循环都新建一个三列字典并追加。
# SAMPLE 第一行：{"问题名": "哪天开放？", "问题具体内容": "周末呢？", "回答信息": "周六"}
# SAMPLE 共有 3 行。保留原顺序、空描述、相同文字和正文换行。空回答列表产生 0 行。
# 用途：把合格问题列表展开为一条回答一行的字典列表。
def make_rows(ready: list[dict]) -> list[dict]:
    rows = []
    for record in ready:
        for answer in record["answers"]:
            row = {
                "问题名": record["title"],
                "问题具体内容": record["description"],
                "回答信息": answer
            }
            rows.append(row)
    return rows


# 动手 2 | 复习第 03 课的 save_csv。用 "x" 新建文件，encoding="utf-8-sig"，newline=""。
# 用 csv.DictWriter 和 FIELDS，写一次表头，再写 rows。空列表也要写表头。
# 已有文件让 FileExistsError 传给测试，避免误覆盖。函数不需要返回任何数据。
# 用途：将三列字典列表保存为 CSV，保留中文、引号和换行。
def save_csv(path: Path, rows: list[dict]) -> None:
    with open(path, "x", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


# 动手 3 | 复习第 03 课的 load_csv。用 "r"、相同编码与 newline=""，创建 csv.DictReader。
# 在 with 内用 list(reader) 读完。只有表头时返回 []，表头不算数据。
# 用途：从磁盘读回 CSV，返回与动手 1 格式相同的列表。
def load_csv(path: Path) -> list[dict]:
    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


# 以下是独立测试工具。写入题用标准库读回检查，读取题用标准库准备文件。
# 用途：构造一行预期数据，方便观察三列的对应关系。
def row(title, detail, answer):
    return dict(zip(FIELDS, (title, detail, answer)))


# 用途：提供测试用例，含空描述、重复回答、空行、逗号、引号及多段正文。
def cases():
    normal = [row("哪天开放？", "周末呢？", "周六"), row("哪天开放？", "周末呢？", "周日"),
              row("能借吗？", "", "可以")]
    text = '先看 "A,B"。\n\n再读第二段。'
    special = [row("借阅,归还", "", text)]
    twice = [row("有吗？", "", "有。")] * 2
    return [
        (make_rows, [
            (SAMPLE, normal),
            ([], []),
            ([{"title": "暂无", "description": "", "answers": []}], []),
            ([{"title": "有吗？", "description": "", "answers": ["有。", "有。"]}], twice),
            ([{"title": "借阅,归还", "description": "", "answers": [text]}], special),
        ]),
        (save_csv, [
            (normal, normal),
            ([], []),
            (special, special),
            ("已有文件", "FileExistsError，原内容保留"),
        ]),
        (load_csv, [(normal, normal), ([], []), (special, special), (twice, twice)]),
    ]


# 用途：用独立的 CSV 读取器检查表头和内容，避免写入和读取同时出错却互相抵消。
def inspect_csv(path):
    with path.open("rb") as file:
        if file.read(3) != b"\xef\xbb\xbf":
            raise ValueError("本课要求 encoding='utf-8-sig'，请检查文件开头的编码标记。")
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != FIELDS:
            raise ValueError(f"表头应为 {FIELDS}，实际为 {reader.fieldnames}")
        return list(reader)


# 用途：独立执行一个动手，写入题显示原始 CSV 与读回值，读取题展示输入文件。
def run_case(group, fn, data, path):
    if group == 1:
        return fn(data)
    if group == 2:
        if data == "已有文件":
            path.write_text("保留原文", encoding="utf-8")
            try:
                fn(path, [])
            except FileExistsError:
                if path.read_text(encoding="utf-8") == "保留原文":
                    return "FileExistsError，原内容保留"
            return "未正确拒绝覆盖"
        value = fn(path, data)
        print("函数返回", repr(value), type(value).__name__)
        if not path.exists():
            return "未生成文件"
        print("写出的 CSV ↓\n" + path.read_text(encoding="utf-8-sig"))
        if value is not None:
            return "保存函数应返回 None"
        return inspect_csv(path)
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(FIELDS)
        writer.writerows([[item[name] for name in FIELDS] for item in data])
    print("输入 CSV ↓\n" + path.read_text(encoding="utf-8-sig"))
    return fn(path)


# 用途：逐项显示输入、预期与实际值，保留自己的 print 和异常行号，末尾汇总。
def check() -> bool:
    failed, scores = [], []
    groups = cases()
    for group, (fn, tests) in enumerate(groups, 1):
        passed = 0
        for index, (data, expected) in enumerate(tests, 1):
            key = f"{group}-{index}"
            print(f"\n动手 {key} · {fn.__name__} 输入", repr(data))
            print("预期", repr(expected), type(expected).__name__)
            print("你的 print ↓")
            try:
                with TemporaryDirectory() as folder:
                    path = Path(folder) / "练习.csv"
                    actual = run_case(group, fn, deepcopy(data), path)
                print("实际", repr(actual), type(actual).__name__)
                if type(actual) is type(expected) and actual == expected:
                    print("通过")
                    passed += 1
                    continue
                print("待完成或未通过")
            except Exception:
                print(traceback.format_exc())
            failed.append(key)
        scores.append(f"动手 {group} · 测试已通过 {passed}/{len(tests)}")
        print(scores[-1])
    total = sum(len(tests) for _, tests in groups)
    print("\n========== 测试汇总 ==========", *scores, sep="\n")
    print(f"总计通过 {total - len(failed)}/{total}")
    print("未通过项", "、".join(failed) or "无")
    return not failed


# 用途：逐个 ID 检查条数，并将原始记录逐行与拆分、落盘及读回结果比较。
def verify(logs, limit, target, path):
    lesson = import_module("23_collect_batch")
    good = [item for item in logs if item["status"] == "达标"]
    ids = {item["id"] for item in good}
    if len(good) != limit or len(ids) != limit:
        raise ValueError(f"要求 {limit} 个不同问题，实际 {len(ids)} 个")
    expected = []
    for item in good:
        record = item["record"]
        if len(record["answers"]) != target:
            raise ValueError(f"{item['id']} 回答数不对")
        for answer in record["answers"]:
            expected.append(row(record["title"], record["description"], answer))
    result = lesson.split_results(logs)
    rows = make_rows(result["ready"])
    if rows != expected:
        raise ValueError("展开结果与原始问题的回答顺序或内容不一致")
    save_csv(path, rows)
    if inspect_csv(path) != expected or load_csv(path) != expected:
        raise ValueError("读回数据与原始记录不一致")
    print(f"通过：{len(ids)} 个不同问题 × {target} 条回答 = {len(rows)} 行。首行", rows[0])
    print("未导出的问题", result["issues"])


# 用途：先串起第 20～23 课模拟网页，再用 20 个虚构 ID 做全量 CSV 往返检查。
def integration(folder):
    from playwright.sync_api import sync_playwright
    lesson = import_module("23_collect_batch")
    print("\n联测 1 输入 B,C,B,A,D,G，预期 A、D 共 4 行，B 不足，C 超时。")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        try:
            page = browser.new_page(offline=True)
            logs = lesson.collect_batch(page, ["B", "C", "B", "A", "D", "G"], 2, 2)
        finally:
            browser.close()
    if [item["id"] for item in logs] != ["B", "C", "A", "D"]:
        raise ValueError("请复查第 23 课的去重和停止条件")
    verify(logs, 2, 2, folder / "小样.csv")
    print("\n联测 2 输入 20 个虚构问题，每题 10 条，预期 200 行。前两题同名但 ID 不同。")
    logs = []
    for n in range(1, 21):
        answers = [f"第{n}题回答{j}" for j in range(1, 11)]
        answers[-1] += '\n附注："甲,乙"'
        record = {"title": "开放日" if n <= 2 else f"练习题{n}",
                  "description": "" if n % 2 else "补充说明", "answers": answers}
        logs.append({"id": f"Q{n:02}", "status": "达标", "record": record})
    path = folder / "完整样例.csv"
    verify(logs, 20, 10, path)
    if "--demo" in sys.argv:
        dest = Path(__file__).parent / "示例输出"
        dest.mkdir(exist_ok=True)
        output = dest / f"虚构回答_{uuid4().hex[:8]}.csv"
        with output.open("xb") as file:
            file.write(path.read_bytes())
        print("保留的虚构样例", output)


if __name__ == "__main__":
    if check():
        with TemporaryDirectory() as folder:
            integration(Path(folder))
        print("最终成绩：单项 13/13，离线联测 2/2。未请求真实网站。")

# 我的观察：如果一个问题有 9 条，另一个有 11 条，为什么只检查 CSV 总行数会漏掉问题？
# 因为不同问题多出来和缺少的回答数量可能互相抵消，
# 导致总数正确，但每个问题的回答数量不一定符合要求。
# 所以还需要逐个检查问题的回答数量。
