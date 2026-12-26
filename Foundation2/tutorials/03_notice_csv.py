"""第三课 | 把第二课的公告保存成 CSV，再读回来

继续用 Foundation2 的 .venv，三个练习文件放在一起。自测会同时展示返回值和文件内容。
先点运行，看清自测的输入和预期。四题通过后在本文件旁生成一份示例 CSV。
练习字段沿用第二课，正式考核的日期、发布人和附件等字段以后再加。
"""

import csv
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from uuid import uuid4

lesson = import_module("02_notice_details")
report = lesson.report  # 沿用前两课的自测显示工具
FIELDS = ["title", "url", "content"]


# 动手 1 | 让标题只占一行
# 网页复制来的标题经常混着空格、换行 \n 和制表符 \t。
# 自己看中间结果时可以 print(repr(text))，这样换行也能看见。
#
# s = "  北门\t  开放\n"
# s.strip()     得到 "北门\t  开放"，只去掉两端空白
# s.split()     得到 ["北门", "开放"]，不传参数时按连续空白切分
# 注意 split(" ") 只认普通空格，连续空格还会生成空字符串。
# 复习："-".join(["红", "蓝"]) 得到 "红-蓝"，分隔符可自己选。
#
# 要求：去掉两端空白，把中间每一串空白变成一个普通空格，返回字符串。
# 例如 "  图书馆\n  通知 " → "图书馆 通知"。全是空白时返回 ""。
# 提示：先拆成单词列表，再拼回去。字符串方法会返回新值。
#
# 输入示例  text = "  图书馆\n  通知 "
# 中间结果  拆开后得到 ["图书馆", "通知"]。
# 预期输出  "图书馆 通知"（str）
# 自查提示  用 repr 看看中间还剩几个空格。
# 用途：把标题里的连续空白压成一个空格，去掉两端空白，返回单行标题。
def clean_title(text: str) -> str:
    return ' '.join(text.split())


# 动手 2 | 正文要保留段落
# 第二课用 "\n" 连接了段落。如果把整篇正文直接交给 clean_title，段落会合并。
# "甲|乙".replace("|", "\n") 把竖线换成换行符。
# "甲\r\n乙\n丙".splitlines() 得到 ["甲", "乙", "丙"]，能识别不同系统的换行。
# "  ".strip() 得到 ""。if line: 在 line 是空字符串时不会进入分支。
#
# 要求：把字面文字 "&nbsp;" 换成普通空格，再逐行去掉首尾空白，丢弃空行。
# 段内原有的空格保留，段落间只放一个 \n。返回字符串。
# 提示：先 replace，再 splitlines，用循环把整理好的非空段落 append 到列表。
# 真实 HTML 解析后 &nbsp; 也可能已变成不换行空格 \xa0，strip 能清理两端的它。
#
# 输入示例  text = "  甲  乙 \r\n \n丙&nbsp;丁  "
# 中间结果  替换、分行后为 ["  甲  乙 ", " ", "丙 丁  "]，整理后剩 ["甲  乙", "丙 丁"]。
# 预期输出  "甲  乙\n丙 丁"（str）
# 自查提示  甲和乙之间的两个空格要保留。
# 用途：清理正文中的 &nbsp;、行首行尾空白和空行，返回保留段落的正文。
def clean_content(text: str) -> str:
    cleaned_lines = []
    for line in text.replace("&nbsp;", " ").splitlines():
        line = line.strip()
        if line:
            cleaned_lines.append(line)
    return "\n".join(cleaned_lines)


# 动手 3 | 写 CSV。先看这个与公告无关的小例子，不必复制运行。
# 假设 path 是保存位置，一行记录就是一个字典。
# books = [{"书名": "星图", "位置": "A,1"}]
# with open(path, "x", encoding="utf-8-sig", newline="") as file:
#     writer = csv.DictWriter(file, fieldnames=["书名", "位置"])
#     writer.writeheader()
#     writer.writerows(books)
#
# with 缩进内使用文件，退出时自动关闭。"x" 表示只新建，已存在就报错。
# utf-8-sig 方便 Excel 识别中文。newline="" 让 csv 模块处理换行。
# fieldnames 决定列的顺序，writeheader 写列名，writerows 写入多行。
# 逗号、双引号、段落换行都交给 csv 处理，不用自己拼逗号。
#
# 要求：用参数 path 新建文件，表头用顶部的 FIELDS，再写入已经清洗过的 rows。
# 即使 rows 是 [] 也要有表头。不要写死文件名。不需要返回数据。
#
# 输入示例  path 指向新文件，rows = [{"title": "开放", "url": "/b", "content": ""}]
# 中间结果  先写表头 title,url,content，再写一行 开放,/b,（最后一列为空）。
# 预期输出  返回 None（NoneType），文件里有表头和一条记录。
# 自查提示  看自测里的文件原文。字段内有换行时，csv 会给它加上双引号。
# 用途：在指定路径新建 CSV，写入表头和所有记录，返回 None。
def save_csv(path: Path, rows: list[dict[str, str]]) -> None:
    with open(path, "x", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


# 动手 4 | 从 CSV 读回列表
# with open(path, "r", encoding="utf-8-sig", newline="") as file:
#     reader = csv.DictReader(file)
#     for book in reader:
#         print(book)
# "r" 表示只读。DictReader 把表头作为字典的键，之后每条记录产生一个字典。
# 要求：把所有记录作为一个列表返回。只有表头时返回 []。
# 提示：可以循环 append，也可以 list(reader)。在 with 内把数据读完。
#
# 输入示例  path 指向内容为 'title,url,content\n开放,/b,\n' 的文件。
# 中间结果  读取第一条记录时，表头作为键，末尾空字段对应空字符串。
# 预期输出  [{"title": "开放", "url": "/b", "content": ""}]（list）
# 自查提示  在 with 内完成读取。只有表头时返回 []。
# 用途：读取指定的 CSV，把每条记录转成字典，返回字典列表。
def load_csv(path: Path) -> list[dict[str, str]]:
    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)



# 以下是检查器。每次使用新的临时目录，通过后才在练习目录另存示例。
# 用途：检查文本清洗和 CSV 读写，通过后另存一份示例 CSV 并核对读回结果。
def check() -> None:
    for step, fn, cases in [
        (1, clean_title, [("  图书馆\n  通知 ", "图书馆 通知"),
                          ("\t夜间\t  开放　提醒", "夜间 开放 提醒"), ("  \n", "")]),
        (2, clean_content, [("  甲  乙 \r\n \n丙&nbsp;丁  ", "甲  乙\n丙 丁"),
                            ("\xa0北门\n\n南门\t", "北门\n南门"), (" &nbsp;\n", "")]),
    ]:
        for raw, expected in cases:
            ok, _ = report(step, "清洗文本", fn, (raw,), expected)
            if not ok:
                return
        print(f"动手 {step} 通过。")

    sample = [{"title": '借阅,"提醒"', "url": "/a", "content": "甲\n乙"},
              {"title": "开放", "url": "/b", "content": ""}]
    with TemporaryDirectory() as folder:
        files = []
        for name, rows in [("two.csv", sample), ("empty.csv", [])]:
            path = Path(folder) / name
            print(f"\n预期文件表头 {FIELDS!r}\n预期文件记录 {rows!r}")
            ok, _ = report(3, name + " · 返回值", save_csv, (path, rows), None)
            if not path.is_file():
                print("文件检查  未通过，指定位置没有生成文件。")
                return
            with path.open(encoding="utf-8-sig", newline="") as file:
                raw = file.read()
                print("实际文件原文\n" + raw)
                file.seek(0)
                reader = csv.DictReader(file)
                fields, records = reader.fieldnames, list(reader)
            print(f"实际表头 ({type(fields).__name__}) {fields!r}\n实际记录 (list) {records!r}")
            if not ok or fields != FIELDS or records != rows:
                print("动手 3 未通过，请对照表头和记录。")
                return
            print("文件检查  通过")
            files.append((path, rows, raw))
        print("动手 3 通过。")
        for path, rows, raw in files:
            print("\n输入文件原文\n" + raw)
            ok, _ = report(4, path.name, load_csv, (path,), rows)
            if not ok:
                return
        print("动手 4 通过。")

    with lesson.HTTPServer(("127.0.0.1", 0), lesson.Board) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            notices = lesson.collect(f"http://127.0.0.1:{server.server_port}/news/list.html")
        finally:
            server.shutdown()
    for row in notices:
        row["title"] = clean_title(row["title"])
        row["content"] = clean_content(row["content"])
    output = Path(__file__).with_name(f"公告示例_{uuid4().hex[:8]}.csv")
    save_csv(output, notices)
    restored = load_csv(output)
    if restored != notices:
        print("读回结果和原数据不一致，请检查读写函数。")
        return
    print(f"保存并读回 {len(restored)} 条公告。文件位置：{output}")
    print("链接指向刚才的临时网页，程序结束后网页已关闭。")


# 笔记：一条正文有两段，为什么不能用“文件行数减一”计算公告数量？
# 我的解释：我觉得有多重可能，第一，一个公告可能有多行，第二，正文里的\n也会被当作行，第三，正文可能为空


if __name__ == "__main__":
    check()
