"""第二课 | 给借阅簿加上 len、str 和逐条读取功能

直接运行，看例子，再从「动手 1」开始。每次替换一处 pass，保存后运行。
不用改底部的 check()，也不用打开上一课的文件。
"""

from collections.abc import Iterator
from inspect import isgenerator


# 例子一 | 双下划线包起来的特殊方法，常被叫作魔法方法。
# 你在白龙图书馆的 Book 和 Library 里已经写过它们了。
class Shelf:
    def __init__(self, titles: list[str]) -> None:
        self.titles = titles

    def __len__(self) -> int:
        return len(self.titles)

    def __str__(self) -> str:
        return f"书架上有 {len(self)} 本书"


def demo_shelf() -> None:
    shelf = Shelf(["星图", "雪原"])
    print("len(shelf) 得到", len(shelf))  # 调用 Shelf 的 __len__
    print(shelf)  # print 要显示对象，会用到 __str__ 返回的文字


# 现在换成借阅簿。键是借阅编号，值是是否已归还。沿用上一课的 True 和 False。
# 为了专心练新语法，这次去掉了内层字典。
sample = {"L001": True, "L002": False, "L003": False}


class LoanLog:
    def __init__(self, records: dict[str, bool]) -> None:
        self.records = records

    # 动手 1 | 让 len(log) 得到借阅记录总数，已归还的也算。
    # 字典的 len() 会数键的个数。上面的 sample 有 3 个键。
    # self 是整本借阅簿，self.records 才是里面的字典。
    # 在 __len__ 里面写 len(self) 会再次调用自己，想想应该数哪个对象。
    def __len__(self) -> int:
        return len(self.records)

    # 动手 2 | 让 print(log) 显示「借阅记录共 3 条」（不含引号）。
    # 用 f-string，让数字跟着记录数变化。这里可以用 len(self) 调用上一题。
    # __str__ 负责 return 字符串，外面的 print 负责显示它。注意数字两边的空格。
    def __str__(self) -> str:
        return f"借阅记录共 {len(self.records)} 条"


# 例子二 | 先运行文件看终端输出。可以在例子里加 print 观察执行顺序。
# Iterator[str] 表示能逐个给出字符串的迭代器。生成器就是一种迭代器。
def read_titles() -> Iterator[str]:
    print("  开始读第一本")
    yield "星图"  # 第一次 next 取到它，函数暂停在这里
    print("  从上次暂停的地方继续")
    yield "雪原"


def demo_yield() -> None:
    reader = read_titles()  # 只创建生成器，此时函数体里的 print 还没执行
    print("生成器已创建")
    print("第一次取到", next(reader))
    print("第二次取到", next(reader))
    print("第三次取到", next(reader, "没有更多书了"))  # 第二个参数是取完后的默认值


# 动手 3 | 一次给出一个未归还的借阅编号，保持原顺序。
# 上一课你用列表推导式一次得到整个列表。这次用普通 for、if 和 yield。
# 例子：逐个给出正数，跳过 0 和负数。
# def positives(numbers: list[int]) -> Iterator[int]:
#     for n in numbers:
#         if n > 0:
#             yield n
#
# 这里用 for loan_id, returned in records.items() 拆出编号和布尔值。
# returned 已经是 True 或 False。未归还时，交出的是编号。
# 对 sample 连续取两次，应依次拿到 "L002"、"L003"。没有符合条件的记录就自然结束。
def pending_ids(records: dict[str, bool]) -> Iterator[str]:
    for loan_id, returned in records.items():
        if not returned:
            yield loan_id


# -------- 自测区 | 可以从这里折叠 --------
def check() -> None:
    cases = [
        (sample, 3, ["L002", "L003"]),
        ({"L009": False, "L004": True}, 2, ["L009"]),
        ({"L008": True}, 1, []),
        ({}, 0, []),
    ]
    for step in (1, 2, 3):
        for records, count, ids in cases:
            log = LoanLog(records.copy())
            try:
                if step == 1:
                    expected, actual = count, len(log)
                elif step == 2:
                    expected, actual = f"借阅记录共 {count} 条", str(log)
                else:
                    gen = pending_ids(records.copy())
                    if not isgenerator(gen):
                        print("动手 3：还没得到生成器。检查函数里是否用到了 yield。")
                        return
                    expected, actual = ids, list(gen)
            except RecursionError:
                print(f"动手 {step}：方法反复调用了自己。检查 len 或 str 的参数。")
                return
            except (TypeError, ValueError) as error:
                print(f"动手 {step}：{error}")
                print("如果还留着 pass，先替换它。__len__ 要返回非负整数，__str__ 要返回字符串。")
                return
            if actual != expected:
                print(f"动手 {step}：输入 {records}\n预期 {expected!r}\n实际 {actual!r}")
                return
        print(f"动手 {step} 通过 4 组测试。")
    print("全部通过！笔记素材：如果把例子 positives 里的 yield 换成 return，遇到第一个正数后会怎样？")
# 这个循环只会执行一次

if __name__ == "__main__":
    demo_shelf()
    demo_yield()
    check()
