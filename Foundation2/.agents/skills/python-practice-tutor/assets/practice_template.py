"""离线练习 | 整理借阅记录

用 Python 3.10 或更高版本运行 python practice_template.py。
先看实际输入和预期输出，再完成两处 pass。只使用标准库和虚构数据。
"""

import traceback


# 动手 1 | 取出一本书的库存
# 例子：{"room": 2}.get("room") 得到整数 2，{}.get("room") 得到 None。
# 输入 {"stock": 0}，预期 0（int）。缺少 stock 时返回 None。
# 用途：读取库存，返回整数或 None，保留有效的零库存。
def read_stock(book: dict) -> int | None:
    pass


# 动手 2 | 找出已经借完的书
# 输入 [{"name": "甲", "stock": 0}, {"name": "乙"}]
# 调用动手 1 后依次得到 0 和 None。预期 ["甲"]，保持原顺序。
# 提示：可以在循环内 print(book, stock)，观察两个值的区别。
# 用途：按顺序返回库存为零的书名列表，跳过库存未知的书。
def sold_out_titles(books: list[dict]) -> list[str]:
    pass


# 笔记 | 为什么 if not stock 会把未知库存也算进去？
# 我的解释：


# 用途：展示单个测试的输入、预期、调试输出和实际结果，返回是否通过。
def run_case(fn, label, value, expected):
    print(f"\n── {label} ──")
    print("输入", type(value).__name__, repr(value))
    print("预期", type(expected).__name__, repr(expected))
    print("┌ 你的调试输出")
    try:
        actual = fn(value)
    except Exception:
        print("└ 函数抛出异常")
        print(traceback.format_exc().rstrip())
        return False
    print("└ 调试结束")
    print("实际", type(actual).__name__, repr(actual))
    ok = type(actual) is type(expected) and actual == expected
    print("通过" if ok else "未通过")
    return ok


# 用途：逐组运行离线测试，显示每组成绩、总成绩和未通过的样例名。
def check():
    print("提示：pass 默认返回 None，可能碰巧通过库存未知的测试。")
    groups = [
        (read_stock, [
            ("还有库存", {"stock": 3}, 3),
            ("库存为零", {"stock": 0}, 0),
            ("库存未知", {}, None),
        ]),
        (sold_out_titles, [
            ("没有记录", [], []),
            ("未知和零", [{"name": "甲", "stock": 0}, {"name": "乙"}], ["甲"]),
            ("保持顺序", [{"name": "丙", "stock": 0}, {"name": "乙", "stock": 1},
                      {"name": "甲", "stock": 0}], ["丙", "甲"]),
        ]),
    ]
    scores, failed = [], []
    total = 0
    for step, (fn, cases) in enumerate(groups, 1):
        passed = 0
        for label, value, expected in cases:
            if run_case(fn, label, value, expected):
                passed += 1
            else:
                failed.append(f"动手 {step} · {label}")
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
