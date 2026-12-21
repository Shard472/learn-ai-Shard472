"""回炉小课 | 是谁调用了函数？

先运行文件，观察「读库存」出现在哪两行之间。每次只替换一个 pass。
不用写整道题。第一关只填一行，保存后直接点运行。
"""

books = [
    {"name": "云图", "stock": 3},
    {"name": "星图", "stock": 0},
]


events = []  # 自测用，记录实际执行到了哪一步。


def stock(book):
    events.append("读库存")
    print(f"    读库存：{book['name']} → {book['stock']}")
    return book["stock"]


def demo():
    print("① 准备给 stock 起个别名")
    alias = stock
    print("② 别名已经起好。两个名字指向同一个函数吗？", alias is stock)
    number = alias(books[0])
    print("③ 拿到返回值", number)
    # 把上面两次赋值分开看。alias 还能接收一本书，number 已经是整数。
    # 对照 C++：auto alias = stock; 和 auto number = stock(book); 的区别。


# 第一关 | 只传递，先别调用
# 想象你在交接班，下一位管理员要自己决定查哪本书。
# 请返回上面定义的 stock 函数本身。自测会接收它，再分别传入两本书。
# 只需写 return 加一个名字。想想 demo 里 alias 那一行。
def hand_over():
    return stock


# 第二关 | 谁给函数传参数？
# 下面是 sorted 在本题里取排序依据的过程示意：
#     key = 你交给它的函数
#     第一次取值：key(books[0]) 得到 3
#     第二次取值：key(books[1]) 得到 0
# 它拿 3 和 0 比大小，输出的仍是两本书，库存少的在前。
# 类似例子：sorted(["长篇小说", "诗"], key=len) 得到 ["诗", "长篇小说"]。
# 任务：写 return sorted(rows, key=这里填函数名)，复用 stock。先别写 lambda。
# 通过后再看：lambda book: book["stock"] 也接收一整本书并给出数字，只是没打印。
def order_books(rows):
    return sorted(rows, key=stock)


# 第三关 | 装饰器的两个 return
# 上次的 bell() 不需要参数。这次 stock(book) 需要一本书，wrapper 也要接收并转交它。
# 下面的函数已经写好了。只观察两个 print 出现的先后，先别改。
def with_log(func):
    def wrapper(book):
        events.append("内层")
        print("    内层：收到一本书，准备调用原函数")
        return func(book)

    events.append("外层")
    print("    外层：已经定义 wrapper，准备把它交出去")
    return wrapper


# 任务：把 pass 换成两行。每行只做一步。
# 1. 调用 with_log，把 stock 本身交给它，把得到的新函数赋给 read。
# 2. 调用 read，传入参数 book，把得到的库存数字 return 给自测。
# 可以对照 demo 里的 alias 和 number。这里别写死 books[0]。
def read_one(book):
    read = with_log(stock)
    return read(book)


def check():
    step = 1
    try:
        print("\n第一关：交接班")
        events.clear()
        reader = hand_over()
        if reader is not stock or events:
            print("请返回 stock 函数本身。交接时还不知道要查哪本书。")
            return
        print("交接完成。现在自测才开始调用 reader。")
        if [reader(b) for b in books] != [3, 0]:
            print("检查 stock 的返回值。")
            return
        print("第一关通过。")

        step = 2
        print("\n第二关：把函数交给 sorted")
        rows = books.copy()
        events.clear()
        result = order_books(rows)
        if result != books[::-1] or rows != books:
            print("请返回排序后的完整列表，原列表保持不变。")
            return
        if events != ["读库存", "读库存"]:
            print("这次先让 sorted 使用 stock，观察它调用了几次。")
            return
        print("第二关通过。排序结果：", result)

        step = 3
        print("\n第三关：装饰器")
        for book in [books[1], {"name": "雪原", "stock": 7}]:
            events.clear()
            value = read_one(book)
            if value != book["stock"]:
                print(f"预期返回库存数字 {book['stock']}，实际得到 {value!r}。")
                return
            if events != ["外层", "内层", "读库存"]:
                print("数字正确，但请通过 with_log 返回的新函数读取库存。")
                return
        print("第三关通过。再看一眼终端，外层和内层谁先打印？")
    except TypeError as error:
        print(f"第 {step} 关：{error}")
        print("缺少 book 参数？可能提前加了括号。整数不能调用？检查是否把返回值当成函数。")


# 笔记：用自己的话给 stock、stock(book)、with_log(stock) 分别贴上「函数」或「数字」标签。
# 我的解释：
# 外层先打印，内层再打印
# stock 是函数本身，stock(book) 是数字，with_log(stock) 是新函数。stock(book) 先调用 stock，得到数字；with_log(stock) 先调用 with_log，得到新函数 wrapper。
if __name__ == "__main__":
    demo()
    check()
