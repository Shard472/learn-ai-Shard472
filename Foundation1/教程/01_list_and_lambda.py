"""第一课 | 从图书馆的借阅记录学列表推导式和 lambda

直接点右上角运行，先看例子。按 Ctrl+F 搜索「动手 1」。
每次只替换一处 pass，保留四格缩进，保存后再运行。底部自测不用改。
这里用虚构数据，不会改动你的图书馆。
"""

# 先看一个老朋友。每轮 loan_id 拿到外层的键，record 拿到内层字典。
borrowed = {
    "L001": {"book_id": "003", "returned": True},
    "L002": {"book_id": "001", "returned": False},
    "L003": {"book_id": "002", "returned": False},
}

# 例子：取出所有借阅编号。append 表示往列表末尾放一个元素。
all_ids = []
for loan_id, record in borrowed.items():
    all_ids.append(loan_id)

# 把 append 括号里的东西放到最前面，接着写 for，外面用 [] 包起来。
short_ids = [loan_id for loan_id, record in borrowed.items()]
print("普通循环：", all_ids)
print("列表推导式：", short_ids)

# 动手 1 | 换掉最前面的表达式
# 还记得 record["book_id"] 吗？它能拿到本次借出的书目编号。
# 用一行列表推导式，按原顺序返回所有书目编号。保留重复项和前导零。
# 预期 ["003", "001", "002"]。这里只要 return，不需要 print。
# 语法：return [要放进列表的值 for 键, 值 in 字典.items()]
def book_ids(loans: dict) -> list[str]:
    # 函数里用参数 loans，调用时自测会把上面的 borrowed 传给它。
    return [record["book_id"] for loan_id, record in loans.items()]


# 动手 2 | 加一个筛选条件
# 例子：从 [0, 3, 1] 中保留大于 0 的数。
# stocks = [0, 3, 1]
# available = [n for n in stocks if n > 0]  # 得到 [3, 1]
# 读法：逐个取 n，检查 n > 0，满足才把 n 放进去。
# 尾部的 if 只做筛选，不写 else。not False 的结果是 True。
# 任务：返回所有未归还的「借阅编号」，预期 ["L002", "L003"]。
# 先想清楚要放进去的是 loan_id 还是书目编号，再看 record["returned"]。
def pending_ids(loans: dict) -> list[str]:
    return [loan_id for loan_id, record in loans.items() if not record["returned"]]


# 动手 3 | lambda 是写在一行里的小函数
# 假设有几本书，想按书名长度从短到长排。
# titles = ["森林来信", "海", "星图"]
#
# def length(title: str) -> int:
#     return len(title)
#
# sorted(titles, key=length)                    # ["海", "星图", "森林来信"]
# sorted(titles, key=lambda title: len(title))  # 同样的结果
#
# 拆开读：lambda title: len(title)
#              参数  ↑  冒号右边是自动返回的表达式，不写 return
# sorted 会依次把每本书的名字交给这个函数，得到 4、1、2。
# 它拿这些数字比较大小，最终返回排好序的书名列表。原列表不变。
#
# 现在换成字典。每次传给 lambda 的 book 是下面的一整条字典。
# 例如第一条的 book["stock"] 是 3。
books = [
    {"name": "云图", "stock": 3},
    {"name": "潮汐", "stock": 0},
    {"name": "雪原", "stock": 1},
]


# 任务：用 sorted 和 lambda 按库存从少到多排序，返回完整的字典列表。
# 预期顺序为潮汐、雪原、云图。不要只返回库存数字，也别改原列表。
def sort_by_stock(rows: list[dict]) -> list[dict]:
    return sorted(rows, key = lambda book: book["stock"])



# ---------- 以下是自测，暂时可以折叠 ----------
def check() -> None:
    other = {
        "L009": {"book_id": "008", "returned": False},
        "L010": {"book_id": "008", "returned": True},
    }
    cases = [
        (book_ids, borrowed, ["003", "001", "002"], other, ["008", "008"]),
        (pending_ids, borrowed, ["L002", "L003"], other, ["L009"]),
        (sort_by_stock, books, [books[1], books[2], books[0]],
         [{"name": "甲", "stock": 2}, {"name": "乙", "stock": 1}],
         [{"name": "乙", "stock": 1}, {"name": "甲", "stock": 2}]),
    ]
    for i, (fn, data, expected, extra, answer) in enumerate(cases, 1):
        for sample, target in [(data, expected), (extra, answer), (type(data)(), [])]:
            original = sample.copy()
            actual = fn(sample)
            if actual is None:
                print(f"轮到动手 {i}。函数还没有返回列表，请检查 pass 或 return。")
                return
            if sample != original:
                print(f"动手 {i} 改动了原数据，请返回一个新列表。")
                return
            if actual != target:
                print(f"动手 {i} 再看看。输入 {sample}\n预期 {target}\n实际 {actual}")
                return
        print(f"动手 {i} 通过了 3 组测试。")
    print("全部通过！笔记素材：用自己的话写一句，推导式最前面和最后面的部分各决定什么？")
# 前面是我要什么，中间是从哪里拿，后面是筛选条件

if __name__ == "__main__":
    check()
