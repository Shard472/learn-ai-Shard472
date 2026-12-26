"""第五课 | 从同一条通知中提取日期和发布部门

直接运行，先看查询对照。只改两个 pass，一次写一道。全部使用虚构网页，不联网。
在工作区根目录运行
./Foundation2/.venv/Scripts/python.exe ./Foundation2/tutorials/01_requests_xpath/05_notice_fields.py
"""

from importlib import import_module

from lxml import html

lesson = import_module("04_notice_list")

SAMPLE = """<ul class="list-gl">
<li>
  <span class="doclist_time"> 2030-01-02 </span>【阅览室】
  <a href="info/42.htm">夜间开放安排</a>
</li>
<li><span>2030-01-01</span> 【 借阅处 】 <a href="/info/41.htm">还书提醒</a></li>
<li><span>2030-01-03</span><a href="/info/43.htm">临时闭馆</a></li>
</ul>"""


# 动手 1 | 取日期，先做这一题
# 知识点  第四课用 ./a/text() 取标题。现在目标换到了另一个标签里面。
# 独立示例  假设 card 是 <div><b>  北门  </b></div> 对应的节点。
# card.xpath("./b/text()") 得到 ["  北门  "]，取 [0] 后得到 "  北门  "。
# 再对这个字符串调用 .strip()，得到 "北门"。
# 要求  每条都有一个直接子元素 span，返回其中的日期，去掉首尾空白。
# 输入示例  node 是 SAMPLE 中第一个 li，日期标签是 <span class="doclist_time"> 2030-01-02 </span>。
# 中间结果  [" 2030-01-02 "] → " 2030-01-02 "
# 预期输出  "2030-01-02"（str）
# 提示  把独立示例里的 b 换成目标标签。第二条的 span 没有 class，也要能取到。
# 用途：从一条通知的 span 里取出日期，去掉首尾空白后返回日期字符串。
def read_date(node) -> str:
    return node.xpath("./span/text()")[0].strip()


# 动手 2 | 夹在两个标签之间的部门
# 知识点  </span> 之后、<a> 之前的文字直接属于 li。用 ./text() 取当前节点的直接文字。
# 独立示例  假设 card 是 <div>  <b>地图</b>【北门】<i>二楼</i></div> 对应的节点。
# card.xpath("./text()") 得到 ["  ", "【北门】"]，不会包含“地图”和“二楼”。
# "【北门】".replace("【", "").replace("】", "") 得到 "北门"。
# 要求  本题 li 直接包含的文字里至多有一段部门名。去掉【】和首尾空白，缺失时返回 ""。
# 输入示例  node 是 SAMPLE 中第一个 li。
# 中间结果  ["\n  ", "【阅览室】\n  ", "\n"] → 跳过第一段空白 → "【阅览室】"。
# 预期输出  "阅览室"（str）。第二条得到 "借阅处"，第三条得到 ""。
# 提示  用 for 逐段看，先 strip() 再判断。去掉括号后里面也可能有空格。
# 想想看，第一段是空白时就 return ""，还会检查第二段吗？
# 用途：从一条通知的直接文字里找出发布部门，返回去掉括号和首尾空白的名称，缺失时返回空字符串。
def read_publisher(node) -> str:
    for text in node.xpath("./text()"):
        text = text.strip()
        if text.startswith("【") and text.endswith("】"):
            return text.replace("【", "").replace("】", "").strip()
    return ""


# 自测 | 默认精简显示。需要逐条查看 HTML 时，把下面的 False 改为 True。
SHOW_HTML = False


# 用途：逐条测试日期和部门提取，显示调试输出并汇总结果，全部通过后展示合并记录。
def check():
    import traceback

    nodes = lesson.notice_nodes(html.fromstring(SAMPLE))
    if len(nodes) != 3:
        print("预期 3 条通知，实际得到", len(nodes), "条。请检查第四课的 notice_nodes。")
        return
    print("第一条通知的查询对照")
    for query in ("./a/text()", "./span/text()", "./text()"):
        print(query, "得到", nodes[0].xpath(query))

    results = {}
    failed = []
    for step, fn, expected in [
        (1, read_date, ["2030-01-02", "2030-01-01", "2030-01-03"]),
        (2, read_publisher, ["阅览室", "借阅处", ""]),
    ]:
        print(f"\n========== 动手 {step} · {fn.__name__} ==========")
        passed = 0
        values = []
        for i, (node, want) in enumerate(zip(nodes, expected), 1):
            label = f"动手 {step} 第 {i} 条"
            source = html.tostring(node, encoding="unicode", with_tail=False).strip()
            query = "./span/text()" if step == 1 else "./text()"
            print(f"\n第 {i} 条 · 输入 li 的 {query} → {node.xpath(query)!r}")
            if SHOW_HTML:
                print(source)
            print("┌ 你的调试输出（函数内的 print）")
            try:
                got = fn(node)
            except Exception:
                print("└ 函数抛出异常")
                print(f"预期返回值 {want!r} (str)  |  未通过")
                print(traceback.format_exc().rstrip())
                failed.append(label)
                if not SHOW_HTML:
                    print(source)
                continue
            print("└ 调试结束")
            ok = got == want
            status = "通过" if ok else "未通过"
            print(f"预期 {want!r} (str)  |  实际返回 {got!r} ({type(got).__name__})  |  {status}")
            if ok:
                passed += 1
                values.append(got)
            else:
                failed.append(label)
                if not SHOW_HTML:
                    print(source)
                if got is None:
                    print("提示  函数返回了 None，检查循环结束后是否有 return。")
        results[step] = values
        print(f"动手 {step} 通过 {passed}/{len(expected)}")

    total = len(nodes) * len(results)
    if not failed:
        print("\n合并结果（沿用刚才的返回值）")
        for node, date, publisher in zip(nodes, results[1], results[2]):
            title, url = lesson.read_notice(node, "https://example.org/news/list.htm")
            print(date, publisher or "（未署名）", title, url)
    print(f"\n总计 {total} 条测试  |  通过 {total - len(failed)}  |  失败 {len(failed)}")
    if failed:
        print("请检查", "、".join(failed))


# 笔记 | 同一条 li，为什么 ./text() 的结果里没有日期和标题？
# 我的解释：

if __name__ == "__main__":
    check()
