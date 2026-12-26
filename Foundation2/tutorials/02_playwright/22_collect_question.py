"""第 22 课 | 把一个问题整理成一条记录

在 VS Code 里用 Foundation2 的 .venv 按 F5。第 20、21 课放在同目录。
只用离线模拟页，不登录、不联网、不写 CSV。改下面三个 pass 即可。
动手 2 依赖动手 1；动手 3 用独立字典测试。程序最后汇总各组成绩。
"""
from importlib import import_module
import traceback

from playwright.sync_api import sync_playwright

lesson20 = import_module("20_zhihu_fields")
lesson21 = import_module("21_expand_answers")
read_title = lesson20.read_title
read_description = lesson20.read_description
expand_description = lesson21.expand_description
collect_answers = lesson21.collect_answers

# 例子：一个字典既能装字符串，也能装列表。
# book = {"name": "星图", "intro": ""}
# book["chapters"] = ["月亮", "星座"]
# print(len(book["chapters"]))  # 2


# 动手 1 | 用 read_title、expand_description、read_description。
# 先展开，再读取描述。即使展开返回 False，也要尝试读，可能早已展开。
# 输入：有标题“借书规则”、折叠描述“简略版”的模拟页。
# 预期：{"title": "借书规则", "description": "周末能借几本书？"}
# 没有描述时保留 description 键，值为 ""。本组页面均有标题。
# 用途：返回包含问题标题和展开后描述的字典。
def read_header(page) -> dict:
    title = read_title(page)
    expand_description(page)
    description = read_description(page)
    return {
        "title": title,
        "description": description
    }


# 动手 2 | 把动手 1 的结果存入变量，再给它新增 answers 键。
# 调用 collect_answers 时把 page、target、max_rounds 都传下去。
# 输入：标题“开放日”、无描述、已有 ["甲"]、下一批 ["乙", "丙"]，目标 2。
# 预期：{"title": "开放日", "description": "", "answers": ["甲", "乙"]}
# 如果没有足够的回答，保留实际结果。这里只整理一题，暂不考虑 CSV 怎么分行。
# 用途：把当前问题及其回答整合为一个字典，不足目标也保留已有回答。
def collect_question(page, target: int = 10, max_rounds: int = 5) -> dict:
    record = read_header(page)
    answers = collect_answers(page,target,max_rounds)
    record["answers"] = answers
    return record

# 动手 3 | 输入字典的三个键都存在，answers 是第 21 课已经过滤好的列表。
# 先判断 title.strip() 是否为空，空则返回 "标题缺失"。允许没有描述。
# 数量达到或超过 target 返回 "达标"，否则用 f 字符串返回 "还差 N 条"。
# 输入：{"title": "开放日", "description": "", "answers": ["甲", "乙"]}，目标 5。
# 预期："还差 3 条"。不要修改输入字典。
# 用途：根据标题和有效回答数返回本题的检查结果，方便批量检查时定位缺口。
def collection_status(record: dict, target: int = 10) -> str:
    if not record["title"].strip():
        return "标题缺失"

    count = len(record["answers"])

    if count >= target:
        return "达标"

    return f"还差 {target-count} 条"


# 以下为离线自测。点击次数的顺序为 [展开, 加载更多, 侧栏误点]。
FULL = "周末能借几本书？"


# 用途：准备每组的输入、预期返回值和预期点击次数。
def cases():
    rows = [f"回答{i}" for i in range(1, 12)]
    return [
        (read_header, [
            ({"title": "借书规则", "mode": "折叠"},
             {"title": "借书规则", "description": FULL}, [1, 0, 0]),
            ({"title": "借阅上限", "mode": "已展开"},
             {"title": "借阅上限", "description": FULL}, [0, 0, 0]),
            ({"title": "开放日", "mode": "无描述"},
             {"title": "开放日", "description": ""}, [0, 0, 0]),
        ]),
        (collect_question, [
            ({"title": "借书规则", "mode": "折叠", "initial": rows[:5], "batches": [rows[5:8], rows[8:]]},
             {"title": "借书规则", "description": FULL, "answers": rows[:10]}, [1, 2, 0]),
            ({"title": "开放日", "mode": "无描述", "initial": ["甲"], "batches": [["乙", "丙"]], "target": 2},
             {"title": "开放日", "description": "", "answers": ["甲", "乙"]}, [0, 1, 0]),
            ({"title": "新书", "mode": "无描述", "initial": ["甲"], "batches": [["乙"]], "max_rounds": 0},
             {"title": "新书", "description": "", "answers": ["甲"]}, [0, 0, 0]),
            ({"title": "借阅上限", "mode": "已展开", "initial": ["甲"], "batches": [["甲"], ["乙"]], "max_rounds": 1},
             {"title": "借阅上限", "description": FULL, "answers": ["甲", "甲"]}, [0, 1, 0]),
            ({"title": "闭馆", "mode": "无描述"},
             {"title": "闭馆", "description": "", "answers": []}, [0, 0, 0]),
        ]),
        (collection_status, [
            ({"title": "书展", "answers": rows[:10]}, "达标", None),
            ({"title": "开放日", "answers": ["甲", "乙"], "target": 5}, "还差 3 条", None),
            ({"title": "闭馆", "answers": []}, "还差 10 条", None),
            ({"title": "   ", "answers": []}, "标题缺失", None),
            ({"title": "续借", "answers": ["甲", "甲", "乙"], "target": 2}, "达标", None),
        ]),
    ]


# 用途：沿用第 21 课模拟页，补上标题，按测试参数调用动手 1 或 2。
def run_page(page, fn, data):
    lesson21.prepare(page, data["mode"], data.get("initial", []), data.get("batches", []), False)
    page.evaluate("""title => {
        const h = document.createElement('h1');
        h.className = 'QuestionHeader-title';
        h.textContent = title;
        document.body.prepend(h);
    }""", data["title"])
    options = {key: data[key] for key in ("target", "max_rounds") if key in data}
    return fn(page, **options), page.evaluate("window.stats")


# 用途：显示输入、预期、学生打印、实际值和类型，保留异常行号并汇总失败项。
def check(browser):
    scores, failed = [], []
    groups = cases()
    for group, (fn, tests) in enumerate(groups, 1):
        passed = 0
        for index, (data, expected, clicks) in enumerate(tests, 1):
            key = f"{group}-{index}"
            if group == 3:
                record = {"title": data["title"], "description": "", "answers": data["answers"].copy()}
                before = repr(record)
                print(f"\n动手 {key} 输入", record, "target", data.get("target", 10))
            else:
                print(f"\n动手 {key} 输入", data)
                print("预期点击 [展开, 加载, 侧栏]", clicks)
            print("预期", repr(expected), type(expected).__name__)
            print("你的 print ↓")
            try:
                if group == 3:
                    actual = fn(record, data["target"]) if "target" in data else fn(record)
                    ok = before == repr(record)
                    if not ok:
                        print("输入字典被修改了")
                else:
                    page = browser.new_page(offline=True)
                    try:
                        page.set_default_timeout(1200)
                        actual, observed = run_page(page, fn, data)
                        print("实际点击 [展开, 加载, 侧栏]", observed)
                        ok = observed == clicks
                    finally:
                        page.close()
                print("实际", repr(actual), type(actual).__name__)
                if ok and type(actual) is type(expected) and actual == expected:
                    print("通过")
                    passed += 1
                    continue
                print("待完成或漏写 return" if actual is None else "未通过")
            except Exception:
                print(traceback.format_exc())
            failed.append(key)
        scores.append(f"动手 {group} · 测试已通过 {passed}/{len(tests)}")
        print(scores[-1])
    total = sum(len(tests) for _, tests in groups)
    print("\n========== 测试汇总 ==========", *scores, sep="\n")
    print(f"总计通过 {total - len(failed)}/{total}")
    print("未通过项", "、".join(failed) or "无")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            check(browser)
        finally:
            browser.close()

# 我的观察：为什么 expand_description(page) 返回 False 时，仍然要读一次描述？
# 返回 False 可能是因为它已经展开了，这种情况是要再读一次描述的
