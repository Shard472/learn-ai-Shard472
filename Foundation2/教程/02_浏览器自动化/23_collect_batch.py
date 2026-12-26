"""第 23 课 | 从一道题到一批题

打开本文件按 F5，使用 Foundation2 的 .venv。第 20～22 课留在同目录。
仅用本地 Chromium 和虚构数据，不联网、不登录、不写文件。只改三个 pass。
先做 1，再做 2。动手 3 可以独立测试。底部显示各组成绩和失败编号。
本课的日志是中间结果，保留未达标题。CSV 留给下一课。
"""
from importlib import import_module
import traceback

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

lesson21 = import_module("21_expand_answers")
lesson22 = import_module("22_collect_question")
collect_question = lesson22.collect_question
collection_status = lesson22.collection_status

# 试题卡：每个 ID 都是字符串，以下为同一个模拟话题中的不同问题。
# A：3 条有效回答，B：1 条，C：模拟超时，D：2 条，E：标题为空，
# F：2 条但文字相同，G：10 条。没有列出的 ID 会报 KeyError，便于发现拼写错误。
#
# 一次尝试对应一条日志，固定三个键：
# {"id": "B", "status": "还差 1 条",
#  "record": {"title": "有地图吗？", "description": "", "answers": ["有。"]}}
# {"id": "C", "status": "超时", "record": None}


# 动手 1 | 先用 open_question(page, qid) 准备页面，无需接收返回值。
# 在同一个 try 内调用 collect_question(page, target) 获得字典。
# 只捕获 PlaywrightTimeoutError。超时就返回上面 C 那样的日志，ID 用参数。
# 成功读到记录后，用 collection_status(record, target) 判定状态，再返回日志。
# 输入 B、目标 2 → 上面第一条日志。回答不足时保留已有记录。
# 用途：尝试采集一个问题，返回含问题 ID、状态、原始记录的字典。
def try_question(page, qid: str, target: int = 10) -> dict:
    try:
        open_question(page,qid)
        record = collect_question(page,target)

    except PlaywrightTimeoutError:
        return {
            "id": qid,
            "status": "超时",
            "record": None
        }
    status = collection_status(record,target)
    return {
        "id": qid,
        "status": status,
        "record": record
    }

# 动手 2 | ids 已经是问题 ID，按第一次出现的顺序处理。用 set 记住尝试过的 ID。
# 每次尝试前检查是否已达 limit 道合格题，达标就 break。重复 ID 用 continue 跳过。
# 每个新 ID 调用一次 try_question(page, qid, target)，不论结果都追加到日志列表。
# 另设一个计数器，只在状态为“达标”时加 1。返回整个日志列表，候选用尽就停。
# 输入 B,C,B,A,D,G，limit=2，target=2 → 日志顺序 B,C,A,D，G 不再打开。
# 用途：按顺序尝试不同问题，达到合格题数上限或候选用尽后返回全部尝试日志。
def collect_batch(page, ids: list[str], limit: int = 20, target: int = 10) -> list[dict]:
    logs = []
    seen = set()
    success_count = 0
    for qid in ids:

        if success_count >= limit:
            break

        if qid in seen:
            continue

        seen.add(qid)
        log = try_question(page,qid,target)
        logs.append(log)

        if log["status"] == "达标":
            success_count += 1

    return logs

# 动手 3 | 遍历日志。达标时把原始 record 放入 ready 列表；其余情况把 ID 和
# 状态存入 issues 字典。输入来自批量采集，每个 ID 只出现一次。不要修改原日志。
# 输入 B,C,A,D 的日志 → {"ready": [A 的记录, D 的记录], "issues": {"B": "还差 1 条", "C": "超时"}}
# 用途：分出可供下一课导出的记录和需要检查的问题，返回含 ready 和 issues 的字典。
def split_results(logs: list[dict]) -> dict:
    ready = []
    issues = {}
    for log in logs:
        if log["status"] == "达标":
            ready.append(log["record"])
        else:
            issues[log["id"]] = log["status"]
    return {
        "ready": ready,
        "issues": issues
    }

# 以下为离线教学工具，不用改。每个样例使用新页面，记录实际打开过的 ID。
DATA = {
    "A": ("哪天开放？", ["周一。", "周二。", "周三。"]),
    "B": ("有地图吗？", ["有。"]),
    "D": ("书在哪层？", ["二层。", "三层。"]),
    "E": ("  ", ["甲", "乙"]),
    "F": ("能借阅吗？", ["能。", "能。"]),
    "G": ("书单推荐？", [f"书{i}" for i in range(1, 11)]),
}
opened = []


# 用途：把当前离线页面换成指定问题，C 固定模拟超时，实际采集沿用上两课的函数。
def open_question(page, qid: str) -> None:
    opened.append(qid)
    if qid == "C":
        raise PlaywrightTimeoutError("模拟问题 C 加载超时")
    title, answers = DATA[qid]
    batches = [answers[1:]] if len(answers) > 1 else []
    lesson21.prepare(page, "无描述", answers[:1], batches, False)
    page.evaluate("""title => {
        const h = document.createElement('h1');
        h.className = 'QuestionHeader-title';
        h.textContent = title;
        document.body.prepend(h);
    }""", title)


# 用途：根据指定的预期状态和回答数构造测试记录，不调用学生函数。
def sample(qid, status="达标", size=2):
    record = None
    if qid != "C":
        title, answers = DATA[qid]
        record = {"title": title.strip(), "description": "", "answers": answers[:size]}
    return {"id": qid, "record": record, "status": status}


# 用途：提供三组测试的输入、预期返回值和预期打开顺序。
def cases():
    a, d, f = sample("A"), sample("D"), sample("F")
    b, c, e = sample("B", "还差 1 条"), sample("C", "超时"), sample("E", "标题缺失")
    g = sample("G", size=10)
    return [
        (try_question, [
            (("A", 2), a, ["A"]),
            (("B", 2), b, ["B"]),
            (("C", 2), c, ["C"]),
            (("E", 2), e, ["E"]),
            (("G",), g, ["G"]),
        ]),
        (collect_batch, [
            ((["B", "C", "B", "A", "D", "G"], 2, 2), [b, c, a, d], ["B", "C", "A", "D"]),
            ((["C", "C", "E", "A", "A"], 3, 2), [c, e, a], ["C", "E", "A"]),
            ((["A", "D"], 0, 2), [], []),
            (([], 2, 2), [], []),
            ((["F", "D"], 1, 2), [f], ["F"]),
            ((["G", "B"],), [g, sample("B", "还差 9 条")], ["G", "B"]),
        ]),
        (split_results, [
            (([b, c, a, d],), {"ready": [a["record"], d["record"]], "issues": {"B": "还差 1 条", "C": "超时"}}, []),
            (([e, c],), {"ready": [], "issues": {"E": "标题缺失", "C": "超时"}}, []),
            (([f],), {"ready": [f["record"]], "issues": {}}, []),
            (([],), {"ready": [], "issues": {}}, []),
        ]),
    ]


# 用途：在独立页面逐项比较结果和打开顺序，打印异常行号和每组得分。
def check(browser):
    from copy import deepcopy
    groups = cases()
    scores, failed = [], []
    for group, (fn, tests) in enumerate(groups, 1):
        passed = 0
        for index, (inputs, expected, order) in enumerate(tests, 1):
            key = f"{group}-{index}"
            args = deepcopy(inputs)
            opened.clear()
            print(f"\n动手 {key} · {fn.__name__} 输入", args)
            print("预期", repr(expected), type(expected).__name__, "打开顺序", order)
            print("你的 print ↓")
            try:
                if group == 3:
                    actual = fn(*args)
                else:
                    page = browser.new_page(offline=True)
                    try:
                        page.set_default_timeout(1200)
                        actual = fn(page, *args)
                    finally:
                        page.close()
                print("实际", repr(actual), type(actual).__name__, "打开顺序", opened)
                if args != inputs:
                    print("输入数据被修改了")
                elif type(actual) is type(expected) and actual == expected and opened == order:
                    print("通过")
                    passed += 1
                    continue
                else:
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

# 我的观察：如果日志里有 20 条，其中 1 条超时、2 条回答不足，还需要几道达标题？为什么？
# 还需要三条，因为这三个不达标，success_count不会计数，所以会继续寻找别的达标题
