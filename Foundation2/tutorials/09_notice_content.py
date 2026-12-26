"""第 9 课 | 从嵌套标签中读出一篇通知

按 F5 先看查询对照。只改三个 pass，写完一道再运行一次。
默认离线。三组都通过后，把 LIVE 改成 True，再按 F5 读取一篇公开通知。
不写文件，不访问附件。你自己加的 print 会显示在调试区。
"""

import traceback
from lxml import html
import requests

LIVE = False
URL = "https://jwch.fzu.edu.cn/info/1036/14858.htm"
SAMPLE = """<main>
<p>导航栏</p>
<div class="v_news_content">
  <p><span>各位读者：</span></p>
  <p><span>请于<span>周五</span>前归还<strong>3</strong>本书。</span></p>
  <p>   </p>
  <p>  逾期请<a href="/desk">联系前台</a>。  </p>
</div>
<footer><p>页脚</p></footer>
</main>"""


# 动手 1 | 先找到段落，暂时别取文字
# 复习第 4 课：tree.xpath('//ul[@class="list-gl"]/li') 返回公告区的 li 节点列表。
# 对照上面的 SAMPLE，把 ul、list-gl、li 换成这次的父标签、class 和子标签。
# 输入  tree 已经是解析好的整页。整页有 6 个 p，正文容器直接包含 4 个 p。
# 要求  只选 class 恰好为 v_news_content 的 div 直接包含的 p。没有正文就返回 []。
# 预期  返回 4 个元素组成的 list，包括空白段。这里不要加 /text() 或 [0]。
# 自查  先把查询结果存进变量，用 print(len(变量名)) 看数量，再返回变量本身。
# 用途：从详情页中选出正文段落，按页面顺序返回 p 节点列表。
def paragraph_nodes(tree) -> list:
    return tree.xpath('//div[@class="v_news_content"]/p')


# 动手 2 | 把一个 p 里的文字按原顺序拼起来
# 独立示例  tag = html.fromstring("<div>北门<strong>8</strong>点开</div>")
# tag.xpath("./text()")     → ["北门", "点开"]，只看直接文字。
# tag.xpath(".//text()")    → ["北门", "8", "点开"]，包含嵌套标签里的文字。
# tag.text_content()        → "北门8点开"，直接得到 str。
# 复习  "".join(["A", "3"]) 得到 "A3"。段内不需要额外加空格或换行。
# 输入  SAMPLE 第二个正文 p，里面有两层 span 和一个 strong。
# 中间结果  ["请于", "周五", "前归还", "3", "本书。"]
# 要求  用 .//text() 配合 join，或者用 text_content()。最后只清理整段首尾空白。
# 预期  "请于周五前归还3本书。"（str）。段内原有空格要保留。
# 用途：提取单个段落及嵌套标签内的文字，返回去掉首尾空白的字符串。
def paragraph_text(node) -> str:
    #return "".join(node.xpath(".//text()")).strip()
    return node.text_content().strip()


# 动手 3 | 从一段到整篇，复习第 3 课的正文清洗和第 7 课的循环
# 独立示例  "\n".join(["第一行", "第二行"]) 得到 "第一行\n第二行"。
# 输入  SAMPLE 解析后的 tree。依次调用前两题的函数，不要重新请求网页。
# 中间结果  ["各位读者：", "请于周五前归还3本书。", "", "逾期请联系前台。"]
# 要求  只保留非空段落，按原顺序以一个换行符连接。没有有效段落时返回 ""。
# 预期  "各位读者：\n请于周五前归还3本书。\n逾期请联系前台。"
# 提示  在循环外创建列表。想想 append 和 return 分别该放在哪一层。
# 用途：把整页中的有效正文段落合成一个字符串，每段占一行。
def extract_content(tree) -> str:
    paragraphs = []
    for node in paragraph_nodes(tree):
        text = paragraph_text(node)
        if text:
            paragraphs.append(text)
    return "\n".join(paragraphs)


# 以下是自测。三组输入独立准备，动手 2 不依赖动手 1，动手 3 要用前两题。
# 用途：把节点或节点列表展开为 HTML，给字符串保留引号和换行标记。
def show(value):
    if isinstance(value, html.HtmlElement):
        return html.tostring(value, encoding="unicode", with_tail=False)
    if isinstance(value, list):
        return "[" + ", ".join(show(item) for item in value) + "]"
    return repr(value)


# 用途：显示一个测试点的输入、调试输出、预期值和实际值，返回是否通过。
def run_case(fn, label, arg, expected):
    print(f"\n── {label} ──\n输入 ({type(arg).__name__})", show(arg))
    print("┌ 你的调试输出")
    try:
        actual = fn(arg)
    except Exception:
        print("└ 函数抛出异常")
        print(traceback.format_exc().rstrip())
        print("预期", show(expected))
        return False
    print("└ 调试结束")
    print(f"预期 ({type(expected).__name__})", show(expected))
    print(f"实际 ({type(actual).__name__})", show(actual))
    ok = actual == expected
    print("通过" if ok else "未通过")
    return ok


# 用途：请求一次指定的公开通知，打印匹配数量和你提取的正文，供你与浏览器核对。
def read_live():
    try:
        response = requests.get(URL, timeout=10)
        response.raise_for_status()
    except requests.RequestException as error:
        print("离线练习已通过，联网请求失败", error)
        return
    tree = html.fromstring(response.content, parser=html.HTMLParser(encoding="utf-8"))
    content = extract_content(tree)
    print("匹配的 p 数量", len(paragraph_nodes(tree)))
    print("正文字符数", len(content))
    print(content or "未提取到正文，请检查页面结构。")


# 用途：对照直接文字与嵌套文字，运行三组测试，在各组末尾和最底部汇总成绩。
def check():
    tree = html.fromstring(SAMPLE)
    parts = tree.find("div").findall("p")
    missing = html.fromstring("<main><p>只有导航</p></main>")
    single = html.fromstring('<div class="v_news_content"><p> 请看<strong>附件</strong>。 </p></div>')
    example = parts[1]
    print("对照第二段", show(example))
    print("./text()       →", example.xpath("./text()"))
    print(".//text()      →", example.xpath(".//text()"))
    print("text_content() →", example.text_content())
    tests = [
        (paragraph_nodes, [
            ("排除导航和页脚", tree, parts),
            ("只有一段", single, single.findall("p")),
            ("没有正文容器", missing, []),
        ]),
        (paragraph_text, [
            ("嵌套文字", example, "请于周五前归还3本书。"),
            ("链接前后的文字", parts[3], "逾期请联系前台。"),
            ("保留段内空格", html.fromstring("<p>  A <b>3</b> 区  </p>"), "A 3 区"),
            ("空白段", parts[2], ""),
        ]),
        (extract_content, [
            ("完整正文", tree, "各位读者：\n请于周五前归还3本书。\n逾期请联系前台。"),
            ("末尾不多加换行", single, "请看附件。"),
            ("没有正文", missing, ""),
        ]),
    ]
    summaries, failed = [], []
    total = 0
    for step, (fn, cases) in enumerate(tests, 1):
        print(f"\n========== 动手 {step} · {fn.__name__} ==========")
        passed = 0
        for label, arg, expected in cases:
            if run_case(fn, label, arg, expected):
                passed += 1
            else:
                failed.append(f"动手 {step} · {label}")
        total += len(cases)
        summaries.append(f"动手 {step} · 测试已通过 {passed}/{len(cases)}")
        print(summaries[-1])
    print("\n========== 测试汇总 ==========")
    print(*summaries, sep="\n")
    print(f"总计通过 {total-len(failed)}/{total}")
    if failed:
        print("待检查", "、".join(failed))
    elif LIVE:
        read_live()
    else:
        print("把文件顶部的 LIVE 改成 True，再按 F5 查看真实正文。")


# 笔记 | 为什么段内拼接用 ""，段落之间却要用 "\n"？
# 我的解释：

if __name__ == "__main__":
    check()
