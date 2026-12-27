# Foundation2 语法笔记

此文件是 AI 写的，仅供个人学习时看的小抄

第 1～26 课 · 通知采集与浏览器自动化

在 VS Code 打开本文件，按 **Ctrl+K**，松开后按 **V**，在侧边打开预览。左边切回练习文件，右边留着笔记。用 Ctrl+F 搜方法名或下表里的关键词。

| 想做什么 | 看哪里 |
|---|---|
| 从当前这一条里取文字、链接 | [1 · XPath](#xpath) |
| 用浏览器读取页面元素 | [15 · 浏览器](#browser) |
| 登录知乎、观察真实页面 | [16 · 真实话题页](#zhihu-observe) |
| 从回答链接里认出问题 | [17 · 问题 ID](#question-id) |
| 看页面滚动有没有新问题 | [18 · 加载更多](#load-more) |
| 读问题页的标题、内容和回答 | [19 · 问题页](#question-page) |
| 请求网页、解析 HTML | [2 · 请求](#http) |
| 补全网址、配对两个列表 | [3 · 网址与配对](#pairs) |
| 去空白、保留段落 | [4 · 字符串](#strings) |
| 看懂函数类型、保存多条记录 | [5 · 数据结构](#types) |
| 读写 CSV、理解文件关闭 | [6 · 文件](#csv) |
| 报错、结果不对 | [7 · 排查](#debug) |

<a id="xpath"></a>

## 1 · XPath 从哪里找，要取什么

对应 [第一课](./01_网页解析/01_first_page.py) 和 [第四课](./01_网页解析/04_notice_list.py)。先看手里的是整棵树 tree，还是某一条记录 node。

| 写法 | 从哪里找 |
|---|---|
| //a | 从文档根部开始找整页的 a |
| . | 当前节点 |
| ./a | 当前节点的直接子元素 a |
| .//a | 当前节点内部任意深度的后代 a |
| //ul[@class="books"]/li | 找 class 恰好等于 books 的 ul，再找它的直接子元素 li |

| 结尾 | 取到什么 |
|---|---|
| ./a | 元素节点，保留标签和属性，可继续查询 |
| ./a/text() | a 直接包含的文字，不含嵌套标签里的文字 |
| ./a/@href | a 的 href 属性值 |
| ./a/@title | a 的 title 属性值，可能没有，也可能与显示文字不同 |

**同一条记录，换个起点，结果就不同。** 下面整段可在练习环境中运行。

~~~python
from lxml import html

source = """
<div>
  <a href="/">首页</a>
  <ul class="books">
    <li><a href="map">地图</a></li>
    <li><a href="star"> 星图 </a><span><a href="more">附录</a></span></li>
  </ul>
</div>
"""
tree = html.fromstring(source)
nodes = tree.xpath('//ul[@class="books"]/li')
node = nodes[1]                        # Python 下标从 0 开始，取第二条
print(node.xpath("//a/text()"))         # ['首页', '地图', ' 星图 ', '附录']
print(node.xpath(".//a/text()"))        # [' 星图 ', '附录']
print(node.xpath("./a/text()"))         # [' 星图 ']
print(node.xpath("./a/@href"))          # ['star']
print(node.xpath("./a/text()")[0].strip())  # 星图
~~~

把最后一行拆开读：先得到列表，再取第一项，最后清理字符串。这里的 [0] 写在 Python 括号外。XPath 条件里的 = 是相等比较，Python 判断相等用 ==。

上面这些节点查询即使只匹配一项，也返回列表。查不到会得到 []，直接取 [0] 会报 IndexError。网页结构不确定时先 print 看结果，再决定如何处理缺失项。

注意 class="books featured" 不会被 @class="books" 精确匹配。遇到漏项，先观察原标签。

<a id="http"></a>

### 第五课 · 标签之间的文字

[练习 05](./01_网页解析/05_notice_fields.py) 中，日期、部门、标题在三个不同的位置。先找文字直接属于哪个标签。

```python
from lxml import html

node = html.fromstring('<li>  <span>2030-01-02</span>【阅览室】<a href="/42">夜间开放</a></li>')
print(node.xpath("./span/text()"))  # ['2030-01-02']
print(node.xpath("./text()"))       # ['  ', '【阅览室】']
print(node.xpath("./a/text()"))     # ['夜间开放']
```

`./text()` 只取当前节点直接包含的文字。空格和换行也算，所以对这个结果取 `[0]` 会拿到两个空格。可以像第三课清洗正文一样，逐段调用 `strip()`，跳过空白段。列表为空时直接取下标会报错。

## 2 · 请求网页，再解析 HTML

对应 [第一课](./01_网页解析/01_first_page.py)。以下函数只定义步骤，调用时才会访问传入的网址。

~~~python
import requests
from lxml import html

def read_page(url: str) -> str:
    response = requests.get(url, timeout=5)
    response.raise_for_status()
    return response.text
~~~

| 表达式 | 含义 |
|---|---|
| requests.get(url, timeout=5) | 发出 GET 请求，返回响应对象。5 秒用于连接和读取等待，并非整个下载的总时限 |
| response.status_code | 整数状态码。200 成功，403 拒绝，404 未找到，500 服务端出错 |
| response.raise_for_status() | 遇到 4xx、5xx 抛出 HTTPError。检查通过时返回 None |
| response.text | 已解码的字符串，属性不用加括号 |
| html.fromstring(source) | 把 HTML 字符串解析成可查询的元素树 |
| tree.xpath(...) | 对树运行 XPath 查询 |

记法：网址交给 requests，网页字符串交给 html.fromstring，解析出的节点才能调用 xpath。print 让人看到结果，return 把结果交给下一段代码。

<a id="pairs"></a>

## 3 · 补全网址，配对两个列表

对应 [第二课](./01_网页解析/02_notice_details.py)。第一个参数传当前页面的完整网址，第二个参数传从网页拿到的 href。

~~~python
from urllib.parse import urljoin

page = "https://example.org/books/list.html"
print(urljoin(page, "/map"))                   # https://example.org/map
print(urljoin(page, "map"))                    # https://example.org/books/map
print(urljoin(page, "https://other.example/a"))  # https://other.example/a
~~~

/map 从网站根目录找，map 从当前目录找。完整网址已经指定了目标网站。只传域名会丢失 books 这一层。

~~~python
names = ["地图", "星图"]
shelves = ["A1", "B2"]
pairs = []
for name, shelf in zip(names, shelves):
    pairs.append((name, shelf))
print(pairs)  # [('地图', 'A1'), ('星图', 'B2')]
~~~

- zip 按位置配对，遍历时才逐个产生元组。默认到较短的列表结束就停止。
- for name, shelf 是解包，每轮把元组中的两个值分别交给两个变量。
- append((name, shelf)) 内层括号组成元组，外层调用 append。它修改原列表，返回 None。
- 真实网页中如果某一条缺链接，分开提取再 zip 可能错配。第四课先选每条 li，再在各自内部查询，可以避免把下一条的网址配给上一条。

<a id="strings"></a>

## 4 · 清洗字符串

对应 [第三课](./01_网页解析/03_notice_csv.py)。下面每行使用同一个原始字符串。字符串方法返回新值，原字符串不变。

~~~python
s = "  甲  乙\n丙  "
print(repr(s.strip()))            # '甲  乙\n丙'
print(s.split())                  # ['甲', '乙', '丙']
print(s.splitlines())             # ['  甲  乙', '丙  ']
print(" ".join(s.split()))        # 甲 乙 丙
print("甲&nbsp;乙".replace("&nbsp;", " "))  # 甲 乙
print(repr("\n".join(["甲", "乙"])))       # '甲\n乙'
~~~

| 需求 | 用法 |
|---|---|
| 看清隐藏的换行、制表符 | print(repr(s))。反斜杠 n 表示换行，反斜杠 t 表示制表符 |
| 去首尾空白 | strip()，保留中间空格 |
| 把标题压成一行 | split() 按连续空白拆分，再用一个空格 join。split(" ") 只按普通空格拆 |
| 保留正文段落 | splitlines() 识别多种换行，逐行 strip 后过滤空行，再用换行符 join |
| 替换字面文字 | replace(旧内容, 新内容)。HTML 实体 &amp;nbsp; 解析后也可能已变成不换行空格 \xa0 |

~~~python
lines = []
for line in ["  甲  乙 ", "   ", " 丙 "]:
    line = line.strip()
    if line:
        lines.append(line)
print(repr("\n".join(lines)))  # '甲  乙\n丙'
~~~

**先 strip 再判断。** 空字符串为假，只有空格的字符串为真。join 只在元素之间添加分隔符，空列表拼接得到空字符串。

方法链从左往右读。s.strip().split() 可以执行，因为 strip 返回字符串。s.split().strip() 会报错，因为 split 返回列表。

<a id="types"></a>

## 5 · 数据类型与函数调用

| 类型注解 | 一个例子 | 取值 |
|---|---|---|
| str | "星图" | 字符串可以调用 strip() |
| list[str] | ["地图", "星图"] | names[0] 取第一个字符串 |
| tuple[str, str] | ("星图", "B2") | name, shelf = pair |
| list[tuple[str, str]] | [("星图", "B2")] | pairs[0][1] 取 "B2" |
| list[dict[str, str]] | [{"书名": "星图"}] | rows[0]["书名"] 取 "星图" |
| Path | Path("books.csv") | 表示文件位置，可传给 open |

~~~python
def book_pair() -> tuple[str, str]:
    return "星图", "B2"

name, shelf = book_pair()
rows = []
rows.append({"书名": name, "位置": shelf})
print(rows[0]["位置"])  # B2
~~~

箭头标明预期返回类型，Python 默认不会据此强制检查。-> None 表示不需要返回数据。函数执行到末尾没有显式 return 时也会返回 None。

嵌套调用先算里面。body_text(fetch_page(url)) 等价于先保存 source = fetch_page(url)，再调用 body_text(source)。收集多条记录时，把 return rows 放在循环外。

<a id="csv"></a>

## 6 · 写入 CSV，再读回

对应 [第三课](./01_网页解析/03_notice_csv.py)。下面是独立示例，只定义函数。调用 write_books 会新建文件，已存在时拒绝覆盖。

~~~python
import csv
from pathlib import Path

def write_books(path: Path, rows: list[dict[str, str]]) -> None:
    with open(path, "x", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["书名", "位置"])
        writer.writeheader()
        writer.writerows(rows)

def read_books(path: Path) -> list[dict[str, str]]:
    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)
    return rows
~~~

| 语法 | 用途 |
|---|---|
| "r" / "x" | 读取已有文件 / 仅新建文件 |
| "w" / "a" | 写入并清空已有内容 / 末尾追加。练习优先用 "x" |
| with open(...) as file | 在缩进内使用文件，退出时自动关闭 |
| encoding="utf-8-sig" | 方便 Excel 识别中文 |
| newline="" | 让 csv 模块处理换行 |
| fieldnames | 指定字典键名及输出列顺序 |
| writeheader() | 写表头，空列表也可以写表头 |
| writerow(row) / writerows(rows) | 写一个字典 / 写多条记录 |
| csv.DictReader(file) | 默认用第一条记录作表头，迭代时逐条读成字典 |
| next(reader) / list(reader) | 取下一条 / 读完剩下的记录 |

**为什么 list(reader) 放到 with 外面会报错？** 创建 reader 时没有把数据全部读进内存。离开 with 后文件关闭，reader 变量仍然存在，却不能再从文件读取。可以在 with 内直接 return list(reader)，也可以像上面那样先读完再到外面返回列表。

**为什么不能用文件行数减一？** CSV 允许一个带引号的字段包含换行，一条公告可能占多行。空正文仍是一条记录。小文件可以读成列表后用 len(rows) 统计条数。

<a id="debug"></a>

## 7 · 常见报错与自查

| 看到什么 | 先查什么 |
|---|---|
| No module named 'requests' | VS Code 选择 Foundation2 下的 .venv/Scripts/python.exe |
| IndentationError | 检查缩进，未写的函数保留缩进后的 pass |
| 实际 None | 是否只 print 没 return，或把 append 的返回值赋给了列表 |
| IndexError | 在取 [0] 前打印 XPath 返回的列表，看是否为空 |
| list 没有 strip 属性 | 先确认要取一个字符串，还是循环处理每个字符串 |
| 每条都取到首页 | 检查是否在单个节点上用了开头的 // |
| 只保存第一条 | 检查 return 是否提前结束了循环 |
| I/O operation on closed file | 把实际读取步骤移回 with 内 |
| FileExistsError | "x" 遇到同名文件。换新文件名，保留旧数据 |

## 8 · 缺字段时怎样继续处理

[第 8 课练习](./01_网页解析/08_missing_fields.py) · [整页实战](./01_网页解析/07b_page_practice.py)

`try` 中只放可能出错的步骤。`except IndexError` 处理下标越界，其他异常仍会显示，方便发现拼写错误。

```python
books = []
try:
    name = books[0]
except IndexError:
    name = "未登记"
print(name)  # 未登记
```

取 XPath 列表的第一个元素时，也可以先用 `if` 判断是否为空。空列表和只含空白字符串的列表不同，后者还要对字符串调用 `strip()`。

```python
kept = []
for name in ["星图", "", "海图"]:
    if not name:
        continue
    kept.append(name)
print(kept)  # ["星图", "海图"]
```

- `continue` 跳过本轮剩余代码，继续下一轮。
- `break` 结束当前循环，接着执行循环后面的代码。
- `return` 结束当前函数。
- `if not title or not href:` 表示标题或原始链接至少有一个为空。先检查原始链接，避免把空链接拼成列表页地址。

## 9 · [正文中的嵌套文字](./01_网页解析/09_notice_content.py)

```python
from lxml import html

p = html.fromstring("<p>北门<strong>8</strong>点开</p>")
print(p.xpath("./text()"))    # ['北门', '点开']
print(p.xpath(".//text()"))   # ['北门', '8', '点开']
print(p.text_content())       # 北门8点开
```

段内用 `"".join(p.xpath(".//text()"))` 或 `p.text_content()`，最后用 `.strip()` 清理整段首尾。段落之间用 `"\n".join(paragraphs)`，先跳过空段。直接把整页文字合并可能混入导航并丢失段落边界。

## 10 · [筛选附件与读取网址参数](./01_网页解析/10_attachment_links.py)

附件列表可能和正文容器并列。从整棵树定位，先取链接节点，再从每个节点取文字和属性，避免名称与网址错位。

```python
from urllib.parse import urlsplit, parse_qs
from lxml import html

tree = html.fromstring('<nav><a href="/books/view?room=2&amp;book=17">星图</a></nav>')
a = tree.xpath('//a[contains(@href, "/books/")]')[0]
href = a.xpath("./@href")[0]        # /books/view?room=2&book=17
query = urlsplit(href).query        # room=2&book=17
params = parse_qs(query)            # {'room': ['2'], 'book': ['17']}
print(params.get("book", [""])[0])  # 17，字符串
print(params.get("page", [""])[0])  # 空字符串
```

- XPath 的 `contains(@href, "片段")` 检查 href 中是否含指定文字。上例已知有一个匹配，真实数据取下标前要考虑缺失。
- `parse_qs` 的值是列表，因为同一个参数名可以出现多次。按键取值，不依赖参数顺序。
- 文件编号用于识别附件。浏览器可在收到 HTML 后另发请求填入下载次数。用 F12 的网络面板看请求参数和响应，没查到次数时保留未知，不能直接写 0。

## 第 10 课 B · 请求参数和 JSON 响应

从下载链接读取参数用 `parse_qs`，向计数接口发送参数用 `params=`。下载链接的 `wbfileid` 对应查询时的 `wbnewsid`，响应里的 `wbshowtimes` 表示下载次数。

```python
# 假设接口提供库存查询，以下为示意
params = {"book_id": "17", "room": "2"}
# response = requests.get(address, params=params, timeout=10)
# 拼出的查询部分为 ?book_id=17&room=2
# response.raise_for_status()
# data = response.json()  # 这里假设响应是 JSON 对象，解析后为 dict
data = {"book_id": 17, "stock": 0}
print(data.get("stock"))  # 0
print(data.get("price"))  # None
```

- `response.text` 是字符串。只有响应内容是有效 JSON 时才能用 `response.json()` 解析。JSON 数组会解析成列表。
- `int | None` 表示返回值可以是整数或 None。判断未知用 `count is None`，因为 `if not count` 也会匹配 0。

## 第 10 课 C · 查询失败时保留记录

同一个附件涉及两个网址。从下载链接读取编号和 owner，向计数接口发送查询。先检查 HTTP 状态，再把返回的 JSON 解析为 Python 对象。

```python
# 示例输入为虚构的库存查询，假设已 import requests 并给 stock_url 赋值
params = {"book_id": "17"}
try:
    response = requests.get(stock_url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()  # 假设得到 {"stock": 0}
    stock = data.get("stock")
except requests.RequestException as error:
    print("库存查询失败", error)
    stock = None
book = {"name": "星图"}
book["stock"] = stock
print(book)  # 成功时 {'name': '星图', 'stock': 0}，超时时 stock 为 None
```

- `raise_for_status()` 检查 HTTP 错误状态，成功时返回 None。单独写一行，保留原来的 response。
- `requests.RequestException` 可以捕获请求超时、HTTPError 和 requests 的 JSON 解码错误。字段拼写或变量名错误仍需单独排查。
- 处理多条记录时，单次查询失败就把该字段设为 None，继续处理下一条。把返回整个列表的 return 放在循环结束后。

## 第 11 课 · 从当前页找下页

```python
from lxml import html
from urllib.parse import urljoin

tree = html.fromstring('<div><a href="7.htm"> 下页 </a></div>')
hrefs = tree.xpath('//a[normalize-space(.)="下页"]/@href')
print(hrefs)  # ['7.htm']
if hrefs:
    print(urljoin("https://example.org/board/8.htm", hrefs[0]))
    # https://example.org/board/7.htm
```

- XPath 方括号里的 `.` 表示正在判断的节点。`normalize-space(.)` 去掉文字两端空白，把内部连续空白合成一个空格。
- 每次用当前页的完整网址作为基准。末页可能只显示文字，拿不到链接时先判断空列表。
- `url not in visited` 判断网址尚未出现在列表中。连续翻页时同时检查是否有下页、是否重复和页数上限。

## 第 12 课 · 补字段、去重和 CSV

### 用 copy() 保留原记录

```python
book = {"name": "星图"}
new_book = book.copy()
new_book["stock"] = 0
print(book)      # {'name': '星图'}
print(new_book)  # {'name': '星图', 'stock': 0}
```

`new_book = book` 会让两个名字指向同一本字典。用 `copy()` 得到浅拷贝，新增和替换顶层字段互不影响。如果原字典里有列表，两份字典仍共享那份列表。

### 用 set 记录访问过的网址

```python
seen = set()
rows = []
for code in ["A", "B", "B", "C"]:
    if code in seen:
        continue
    seen.add(code)
    rows.append(code)
print(rows)  # ['A', 'B', 'C']
```

空集合写作 `set()`，空字典写作 `{}`。列表页和详情页分别查重，在请求前先判断。条数上限看结果列表长度。

### 一个 CSV 单元格保存多个附件

```python
import json
items = [{"name": "地图.pdf", "count": 0}, {"name": "日程.csv", "count": None}]
text = json.dumps(items, ensure_ascii=False)
print(text)  # [{"name": "地图.pdf", "count": 0}, {"name": "日程.csv", "count": null}]
print(json.loads(text) == items)  # True
```

`dumps` 把列表转为 JSON 字符串，`ensure_ascii=False` 让中文直接显示。`loads` 把字符串解析回来。用 csv.DictWriter 处理引号和逗号。练习用 `io.StringIO` 在内存中模拟文本文件，写完用 `seek(0)` 回到开头再读。

## 第 13 课 · 让离线循环读取真实网页

同一个循环可以复用，只要读取函数仍然接收网址，返回能调用 XPath 的 HTML 树。列表页和详情页都经过这个函数。

```python
import time
from lxml import html

time.sleep(1)  # 暂停一秒，没有返回数据
tree = html.fromstring("<p>新书上架</p>")
print(tree.xpath("//p/text()"))  # ['新书上架']
```

- 请求间隔控制访问频率。请求的 timeout 限制等待连接或接收数据的时间，两者作用不同。
- 服务器响应已传入时无需再请求。先检查 HTTP 状态，再按网页实际编码读取文本。UTF-8 页面开头可能有 BOM，指定 utf-8-sig 可去掉它。
- 练习用 with patch.object 临时替换读取函数，离开 with 后恢复。预览在内存中写入 CSV 再读回，核对网址去重、非空正文和附件字段，未在磁盘生成 CSV。

## 第 14 课 · 逐条写入和断点续爬

第 12 课把结果放在内存列表里。本课用 CSV 保存每条成功记录，重启时从 CSV 还原已保存的网址集合。重新扫描列表页，跳过这些详情。未保存的记录可以重试。

```python
# 用列表模拟登记簿。实际程序的 append_notice 会把一条记录写入 CSV。
book = ["甲"]
seen = set(book)
limit = 2
for name in ["甲", "乙", "丙"]:
    if len(seen) >= limit:
        break
    if name in seen:
        continue
    book.append(name)
    seen.add(name)
print(book)  # ['甲', '乙']
```

- `open("a", ...)` 追加写入，保留原有内容。仅新文件或空文件需要写表头。每条写完退出 with，关闭文件。
- `seen.add(url)` 会改变调用方传来的同一个集合。先写入成功，再更新进度。上限看集合大小，含之前已经保存的记录。
- `break` 退出当前循环，`continue` 跳到下一轮。主程序在网络中断时可能退出，重新运行同一输出路径才能续爬。末行损坏需先核对，不能盲目追加。

<a id="browser"></a>

## 第 15 课 · 浏览器、标签页和定位器

对应 [第十五课](./02_浏览器自动化/15_browser_basics.py)。先用本地假页面，不访问知乎。

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)  # 浏览器进程；False 显示窗口
    page = browser.new_page()                    # 一张标签页
    page.set_content('<a href="/question/101">图书馆几点开门？</a>')
    links = page.locator("a")                    # 定位页面上所有 a
    print(links.count())                         # 1，匹配到几个
    print(links.first.inner_text())              # 图书馆几点开门？
    print(links.first.get_attribute("href"))     # /question/101
    browser.close()
```

- `browser` 是浏览器，`page` 是浏览器里的一张标签页，`locator("a")` 不是元素本身，而是“去哪里找、找哪些元素”的描述。它默认能找到嵌套在 div、span 里的所有 `a`，顺序按页面出现顺序。
- `links.count()` 返回 int；`links.nth(i)` 返回第 i 个匹配项，下标从 0 开始；`links.first` 等价于 `links.nth(0)`。循环用 `range(links.count())`，越界会抛 IndexError。
- `inner_text()` 返回元素里可见文字的 str；`get_attribute("href")` 返回属性值的 str，没有这个属性时返回 None。它和 XPath 的 `//a/@href` 取的是同一种信息。
- `set_content(...)` 把字符串设为当前页面，不请求网址。`sync_playwright()` 和 `with open(...)` 一样，离开 with 会关闭 Playwright。`headless=False` 显示窗口，适合观察；`headless=True` 不显示窗口，离线自测时用。
- 先判断再收集：`get_attribute("href")` 可能得到 None，不能直接调用字符串方法，也不能把 None 放进网址列表。
- 去重时不能只写 `list(set(links))`：set 不保留首次出现的顺序。用 seen 集合记录见过的地址，再按原顺序 append，和第 14 课的续爬去重一样。
- 安装只需一次：在仓库根目录运行 `Foundation2/.venv/Scripts/python.exe -m pip install playwright`，再运行 `Foundation2/.venv/Scripts/python.exe -m playwright install chromium`。VS Code 报找不到模块时，先检查选中的解释器是否还是 `Foundation2/.venv/Scripts/python.exe`。

<a id="zhihu-observe"></a>

## 第 16 课 · 登录并观察真实话题页

对应 [第十六课](./02_浏览器自动化/16_zhihu_observe.py)。这一课只观察链接，不写 CSV；真实页面结构要以登录后实际看到的为准。

```python
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

profile = Path(os.environ["LOCALAPPDATA"]) / "xier-zhihu-profile"

with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
        user_data_dir=str(profile),  # 登录状态存在项目外，不提交、不发人
        headless=False,              # 显示窗口，方便本人扫码
    )
    page = context.pages[0]
    page.goto("https://www.zhihu.com/topic/19554298/top-answers")
    page.wait_for_timeout(5000)      # 等页面渲染；不是新请求
    print(page.title())
    print(page.url)
    context.close()
```

- `launch_persistent_context` 会把登录状态保存在 `user_data_dir`，并返回浏览器资料 context；`context.pages[0]` 取第一张标签页，`context.close()` 关闭整个 context。普通 `launch()` + `new_page()` 每次都是没有登录状态的新浏览器。
- 这个资料目录放在项目外，不能提交到仓库或发给别人；登录时在打开的窗口里自己扫码，不要把二维码、验证码、cookie 或浏览器资料发到聊天。
- 默认不带 `--live` 时只跑本地假页面，不联网；`"--live" in sys.argv` 判断是否进入真实页面入口。`input(...)` 会暂停程序，等你在终端按 Enter 后继续。
- `import_module("15_browser_basics")` 复用上一课的 `collect_hrefs` 和 `unique_in_order`；数字开头的文件名不能用普通 `import` 语句。
- `page.wait_for_timeout(5000)` 是暂停 5 秒让页面渲染，返回 None；它不能保证异步内容一定加载完，也不是访问次数。`page.title()` 返回标题的 str，`page.url` 返回当前网址的 str。
- 先看 href 的形状：`/question/{id}` 和 `/question/{id}/answer/{id}` 只是观察假设，必须用真实输出确认；同一问题的不同回答可能共用一个 `/question/{id}` 前缀。真实页面还没核对前，不要直接写采集规则。

<a id="question-id"></a>

## 第 17 课 · 从回答链接里认出问题

对应 [第十七课](./02_浏览器自动化/17_zhihu_question_ids.py)。真实话题页第一次观察：105 条 href、去重 85 条；直接问题链接 2 条，回答链接 17 条。17 条回答链接不等于 17 个问题。

```python
from urllib.parse import urlsplit

href = "//www.zhihu.com/question/70001/answer/70002"
path = urlsplit(href).path
print(path)                    # /question/70001/answer/70002
print(path.split("/"))         # ['', 'question', '70001', 'answer', '70002']
```

- `urlsplit(href)` 把网址拆成 scheme、netloc、path、query 等部分；`.path` 只取路径，`https://...` 和协议相对的 `//www.zhihu.com/...` 都能处理。
- `path.split("/")` 返回路径各段的 `list[str]`。真实问题链接的路径第一段是 `"question"`，下一段就是问题 ID；`/question/{id}/answer/{id}` 也一样。
- 先看段的位置，不要只用 `"/question/" in href`：`/people/question/abc` 也包含那段文字，但不是问题链接。
- 同一个问题 ID 可能对应多条回答链接，去重要按问题 ID，不按整个 href。5 条模拟回答链接只对应 4 个问题 ID；加上 2 条问题链接后是 6 个。
- `unique_question_ids` 先收集 `question_id` 的非 None 结果，再复用第十五课的 `unique_in_order` 保留首次出现顺序。

<a id="load-more"></a>

## 第 18 课 · 滚到底部，看会不会加载更多

对应 [第十八课](./02_浏览器自动化/18_zhihu_load_more.py)。第一屏实测 111 条 href、11 个不同问题 ID；17 条回答链接和 2 条问题链接合并后也只有 11 个问题，少于考核要求的 20 个。

```python
page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
page.wait_for_timeout(2500)
print(page.evaluate("window.scrollY"), page.evaluate("document.body.scrollHeight"))
```

- `page.evaluate("...")` 在页面里执行一小段 JavaScript，然后返回结果；这里只用来滚动和读取滚动位置、页面高度，不修改页面数据。
- `window.scrollTo(0, document.body.scrollHeight)` 把页面滚到当前最底部；`window.scrollY` 是当前滚动位置，`document.body.scrollHeight` 是页面高度，两者都是数字。打印这两个数是为了确认滚动真的发生；如果 `scrollY` 一直是 0，说明滚动没生效，要检查页面容器。
- `page.wait_for_timeout(2500)` 是暂停 2.5 秒，让懒加载有时间把新内容放进页面；它不是访问次数。
- 每轮滚动后重新 `collect_hrefs(page)`，再用 `unique_question_ids` 数问题 ID；不要只看 href 总数，导航和重复回答会让 href 增加，但不一定增加不同问题。
- `new_qids(previous, current)` 比较前后两轮的问题 ID：新增为空说明这一轮没有加载到新问题。连续两轮没有新增就先停，不无限滚动，避免反复触发请求。
- 第一屏 11 个，达不到 20 个；下一步先用滚动确认这个页面能不能加载更多。如果滚动两轮都没有新增，下一步检查“加载更多/查看更多”按钮或其它入口；如果达到 20 个，下一步才读 1 个问题和 1 条回答的纯文本。不能用重复问题凑 20 个。

<a id="question-page"></a>

## 第 19 课 · 打开一个问题页，读字段

对应 [第十九课](./02_浏览器自动化/19_zhihu_question_probe.py)。已经有 21 个问题 ID，够 20 个；这一课先读 1 个问题页，确认问题名、问题具体内容和 1 条回答纯文本的取法，不写 CSV。

```python
title = page.locator("h1").first.inner_text()
first = page.locator(".RichContent-inner").first.inner_text()
body = page.locator("body").inner_text()
print(" ".join(body.split())[:600])
```

- `.RichContent-inner` 是 CSS 类选择器：前面加 `.`，表示 class 属性里有这个值的元素；`h1` 是标签选择器。它们只是“去哪里找”的描述，不是已经确认的字段；数量为 0 可能是 class 名变了，也可能是这个字段本来就没有。
- `locator.first.inner_text()` 返回第一个匹配元素渲染后的可见文字 `str`；`page.locator("body").inner_text()` 返回整个页面的可见文字。取到的是文字，不是 HTML 标签。
- `" ".join(text.split())` 把换行和多余空白压成一行，方便在终端看。真正写入 CSV 前要确认是否保留段落换行；先不要用压平后的文字当最终数据。
- 问题页上的 `/answer/` 链接数量用来判断回答是否都在当前 DOM；考核要每题 10 条回答，下一课还要确认是直接数链接，还是需要滚动/点“更多”。这一课只读 1 个问题 + 1 条回答。
- 有的问题没有“问题具体内容”；空字符串不是错误，后面 CSV 要能存空字符串，并和“没取到/选择器错了”区分。先用样本确认没有内容时页面是什么表现。

## 续写记录

- 2026-12-21 · 收录第一至第四课已讲语法。下次讲到新语法时，按用途补进同一份笔记，加入短例子、返回类型或易错点，并更新顶部进度。仅用于本地学习，和正式提交材料分开。
- 2026-12-25 · 收录第 15 课：Playwright 的 browser/page/locator、count、nth、inner_text、get_attribute，以及保序去重。
- 2026-12-25 · 收录第 16 课：持久化登录 context、离线/--live 入口、页面标题和网址、链接形状观察。
- 2026-12-25 · 收录第 17 课：urlsplit 取 path、按路径段取问题 ID、按问题 ID 去重。
- 2026-12-25 · 收录第 18 课：page.evaluate 滚动、scrollY/scrollHeight、每轮新增问题 ID 的比较与停止条件。
- 2026-12-25 · 收录第 19 课：问题页候选选择器、inner_text 可见文本、clean_text 压平空白、/answer/ 链接计数。

## 20～26 · 从页面到 CSV

| 课程 | 关键操作 | 自查 |
| --- | --- | --- |
| 20 | 在回答卡片内定位正文 | 没有描述时返回空字符串，空白回答跳过 |
| 21 | 点击前记录卡片数 | 已有 5 张时，等待 nth(5) 出现 |
| 22 | 用字典组合标题、描述、回答 | 目标 10 条，只有 8 条时返回“还差 2 条” |
| 23 | 按问题编号去重并分类 | 达标记录进入 ready，其余进入 issues |
| 24 | 每条回答写一行 | 20 题各 10 条，读回 200 条记录，表头另计 |
| 25 | 先检查 HTTP 状态与页面内容 | 访问受限时停止，不能当作零回答 |
| 26 | 在单张卡片内等候展开 | 模拟页先更新正文再移除按钮，等待时使用 hidden |

和 [知乎作业](../作业/网页采集/02_知乎/) 对照时，先看 questions.py 的题号去重，再看 answers.py 的回答编号去重。两条回答即使文字相同，也可以有不同的编号。

## 异步采集与接口分页

[第 27 课](03_接口请求/27_async_notices.py) 中每批任务共用一个 Semaphore。把真正的网络等待放进 async with，使用 await asyncio.gather(*tasks) 按输入顺序收集结果。asyncio.sleep 等待时会让出执行机会。用 time.perf_counter() 计算耗时，再用串行秒数除以并发秒数。

在[开源之夏](../作业/网页采集/03_开源之夏/)中，params 用于网址查询参数，json 用于发送 JSON 请求体。列表的 rows 存放项目摘要，按 programCode 去重后再请求详情。
