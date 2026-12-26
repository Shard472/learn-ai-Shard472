# Foundation 1 · Python 学习笔记

> 个人练习稿。先写第一节即可。每节用自己的话解释一个例子，能说清输入、结果和原因就好。
> 在 VS Code 里直接编辑这份 Markdown。反引号围住的是代码，把「我的解释」后面的空白补上。
> 示例供回忆和推演，整理提交版时换成自己选的例子，去掉练习提示。

## 1. 列表、字典和列表推导式

两次借的是同一本书，借阅编号不同。第一次已还，第二次未还。

```python
loans = {
    "L001": {"book_id": "008", "returned": True},
    "L002": {"book_id": "008", "returned": False},
}
books = [record["book_id"] for loan_id, record in loans.items()]
pending = [loan_id for loan_id, record in loans.items() if not record["returned"]]
```

先不运行，按两轮循环读。你之前的速记是「前面是我要什么，中间是从哪里拿，后面是筛选条件」。

1. 写出 `books` 和 `pending` 的结果。为什么其中一个列表有重复值？
2. 用第二轮举例，`.items()` 给了 `loan_id` 和 `record` 各什么值？怎样用键直接查到第二次借阅的归还状态？
3. 如果外层字典两次都用书目编号 `"008"` 当键，第二次赋值后还剩几条记录？你会选哪个编号作键？

我的解释：
["008","008"] 和 ["L002"]，因为 L001 和 L002 借的书编码都是 008
"L002" 和 {"book_id": "008", "returned": False}
loans["L002"]["returned"]
一条，借阅编号

## 2. 函数和 lambda

```python
books = [{"name": "云图", "stock": 3}, {"name": "星图", "stock": 0}]
ordered = sorted(books, key=lambda book: book["stock"])
```

- 把 lambda 改写成普通的 `def` 函数。传给 `key` 时要不要加括号？为什么？
- 第一次调用时，参数 `book` 拿到什么，函数返回什么？`ordered` 中保存的是数字还是整条记录？

我的解释：
``` python
def sort_by_stock(book: dict) -> int:
    return book["stock"]
```
不用，把函数交给key，如果加了括号时立刻调用
完整的字典，返回3 。ordered保存的是整条记录
## 3. 类、魔法方法和面向对象

回看图书馆中的 `Book` 和 `Library`。假设馆里只有一种书，共 3 册，刚借出 1 册。

- `len(library)` 和这本书的 `quantity` 各是多少？分别由哪个对象管理？
- 从创建一本书到打印它，`__init__`、`self` 和 `__str__` 各起什么作用？
- `Library.__len__` 里为什么用 `len(self.books)`？改成 `len(self)` 会怎样？
- 举一个修改需求，说明把单本书的信息和全馆的借还操作分开有什么好处。

我的解释：
1和2，分别由library和Book管理
初始化当前实例，指向当前实例,返回描述该对象的字符串
因为 len(self) 会调用当前对象的 __len__()，而该方法内部又调用 len(self)，最终触发 RecursionError。
借阅条件在library里修改，显示方式在Book里修改

## 4. 类型注解

```python
def pending_ids(loans: dict[str, bool]) -> list[str]:
    return [key for key, returned in loans.items() if not returned]
```

这里用的是简化版数据，例子为 `{"L001": True, "L002": False}`。

- 分别解释参数和返回值的类型。第一节的嵌套字典能直接套用这个参数注解吗？
- 如果把函数体改成 `return 123`，编辑器可能提示什么？直接运行 Python 会自动把它转换成列表吗？

我的解释：
参数是键为字符串值为布尔类型的字典，返回值是元素为字符串的列表。不能直接套用，因为第一节的嵌套字典应该如下注解dict[str,dict[str,str|bool]]
类型不匹配。不能自动转换
## 5. 生成器与 yield

```python
def positives(numbers):
    for n in numbers:
        if n > 0:
            yield n

reader = positives([-3, 0, 5, 8])
print(next(reader))
print(next(reader))
print(next(reader, "结束"))
```

- 三行分别打印什么？第一次取值时，循环检查了几个数？
- 如果把唯一的 `yield n` 换成 `return n`，直接调用 `positives(...)` 会得到什么？为何这时不能照旧调用 `next(reader)`？

我的解释：
5,8，结束，3个数
会报错，整数不是迭代器，reader实际得到的是整数5
## 6. 装饰器

```python
def announce(func):
    def wrapper():
        return f"[广播] {func()}"
    return wrapper

def bell():
    return "叮咚"

new_func = announce(bell)
message = new_func()
```

- 分别写出最后两行执行后，变量里存的是函数还是字符串。对应的是哪个 `return`？
- 如果去掉最后一行，铃声函数会被调用吗？结合 `func` 和 `func()` 解释。
- 用 `@announce` 改写这个例子，让调用 `bell()` 就能得到带前缀的消息。

我的解释：
new_func存的是函数，对应的是return wrapper。message存的是字符串，对应的是 return f"[广播] {func()}"
不会。new_func只是指向bell被announce修饰，还没有执行。func()才是真执行了
```python
def announce(func):
    def wrapper():
        return f"[广播] {func()}"
    return wrapper
@announce
def bell():
    return "叮咚"
message = bell()

```
先执行外层再执行内层

## 7. 正则表达式 re

```python
import re

pattern = r"L[0-9]{3}"
text = "L0012"
print(re.fullmatch(pattern, text))
print(re.findall(pattern, text))
print(re.sub(pattern, "[编号]", text))
```

- 解释规则里的 `[0-9]` 和 `{3}`。写出三行的结果，尤其留意最后的数字 2。
- 你在第四课已经解释过整串匹配与局部匹配。把那段笔记整理到这里，补上「不加边界时」这个条件。
- 如果只允许替换独立的借阅编号，第四课里的左右边界能避免什么误替换？

我的解释：
[0-9]指的是匹配数字0-9.{3}指的是连续三个都满足.
三行分别是: None
           ["L001"]
           [编号]2
fullmatch 要求整串符合规则，L0012 多了一个数字，所以不符合。
findall 在不加边界时，只要找到局部符合的就行，L0012 的开头 L001 符合规则，所以它会被找出来。
避免从长借阅编号中误取一部分
