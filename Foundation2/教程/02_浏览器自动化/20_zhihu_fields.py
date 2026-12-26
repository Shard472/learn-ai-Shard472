"""第 20 课 | 从一个问题页读出标题、描述和多条回答

用 Foundation2 的 .venv 打开本文件按 F5。只用内存中的虚构页面，
不联网、不登录、不写 CSV。只修改下方三个 pass，每写完一个就能运行。
先看动手 1 的 3 个样例。没写的函数会返回 None，自测会标为待完成。
"""

import traceback
from playwright.sync_api import sync_playwright


# 先看结构。问题描述和回答正文都用 RichText，右侧推荐也可能有同名元素。
# 从整页找 .RichText 会混进哪些文字？先试着顺着缩进看一遍。
SAMPLE = """
<header>
  <h1 class="QuestionHeader-title">周末能借书吗？</h1>
  <div class="QuestionRichText"><span class="RichText">想借一本算法书。</span></div>
</header>
<div id="QuestionAnswers-answers">
  <div class="AnswerItem">
    <b>读者甲</b>
    <div class="RichContent-inner"><span class="RichText">周六可以。</span></div>
    <button>赞同 8</button>
  </div>
  <div class="AnswerItem">
    <div class="RichContent-inner"><span class="RichText">周日也可以。</span></div>
  </div>
</div>
<aside class="RichText">相关推荐</aside>
"""

# 示例：从一本书的卡片里取书名。
# 输入：<div class="Book"><h2 class="Name">  星图  </h2></div>
# card = page.locator(".Book")     # Locator，限定到书籍卡片
# name = card.locator("h2.Name")   # Locator，继续在卡片内部查找
# text = name.inner_text()         # str，'  星图  ' 的可见文字，空白可能已折叠
# print(text.strip())              # 星图


# 动手 1 | 只取问题标题。每个测试页都有且只有一个 h1.QuestionHeader-title。
# 先定位，再读文字，去掉首尾空白，最后返回字符串。注意 h1 和点之间没有空格。
# 自查：可以 print(你的定位器.count())，三个样例都应显示 1。
# SAMPLE 预期：'周末能借书吗？'
# 用途：从问题页返回标题字符串，不带页面标签名或网站后缀。
def read_title(page) -> str:
    return(page.locator("h1.QuestionHeader-title").inner_text().strip())

# 动手 2 | 在 .QuestionRichText 里找 .RichText。两个选择器之间的空格表示向下找。
# 练习约定：正文节点不存在时返回 ""，存在时读取文字并 strip()。
# 先用 count() 判断，再决定是否调用 inner_text()，不要等一个不存在的节点。
# SAMPLE 预期：'想借一本算法书。'
# 用途：返回提问者补充的描述，模拟页没有描述时返回空字符串。
def read_description(page) -> str:
    node = page.locator(".QuestionRichText .RichText")
    if node.count() == 0:
        return ""
    return node.inner_text().strip()

# 动手 3 | 先在 #QuestionAnswers-answers 内找 .AnswerItem。
# 用 range(定位器.count()) 和 nth(i) 逐条取卡片，在当前卡片内找 .RichContent-inner .RichText。
# 一张卡片恰好有一个正文节点才尝试读取，跳过缺失、多个或纯空白的正文。
# 每条回答只去首尾空白，保留内部换行。按页面顺序 append，不要按文字去重。
# SAMPLE 预期：['周六可以。', '周日也可以。']
# 用途：返回当前已加载的有效回答正文列表，不包含作者、点赞数和推荐内容。
def read_answers(page) -> list[str]:
    answers = []
    cards = page.locator("#QuestionAnswers-answers .AnswerItem")
    for i in range (cards.count()):
        card = cards.nth(i)
        content = card.locator(".RichContent-inner .RichText")
        if content.count() != 1:
            continue
        text = content.inner_text().strip()
        if not text:
            continue
        answers.append(text)

    return answers

# 以下是离线测试。无需修改。
# 用途：生成带有干扰文字的虚构回答卡片，便于检查定位范围。
def card(body: str) -> str:
    return f'<div class="AnswerItem"><b>匿名</b><div class="RichContent-inner">{body}</div><button>赞同</button></div>'


# 用途：生成一个正文节点，允许文字中包含加粗、换行等 HTML。
def rich(text: str) -> str:
    return f'<span class="RichText">{text}</span>'


# 用途：把回答卡片放进列表，列表外另放一条推荐作为干扰。
def board(items: str) -> str:
    return f'<div id="QuestionAnswers-answers">{items}</div><aside>{card(rich("推荐内容"))}</aside>'


# 用途：提供三组输入和预期值，包括两条卡片和两个正文却无法一一对应的情况。
def cases():
    return [
        (read_title, [
            (SAMPLE, "周末能借书吗？"),
            ('<h1>站点</h1><h1 class="QuestionHeader-title extra">  如何续借？ </h1>', "如何续借？"),
            ('<h2 class="QuestionHeader-title">推荐</h2><h1 class="QuestionHeader-title">借书要<b>押金</b>吗？</h1>', "借书要押金吗？"),
        ]),
        (read_description, [
            (SAMPLE, "想借一本算法书。"),
            (board(card(rich("这是回答"))), ""),
            ('<div class="QuestionRichText extra"><div><span class="RichText">能带<b>几本</b>？</span></div><button>收起</button></div>', "能带几本？"),
        ]),
        (read_answers, [
            (SAMPLE, ["周六可以。", "周日也可以。"]),
            (board(""), []),
            (board(card(rich("先登记。<br>再取书。"))), ["先登记。\n再取书。"]),
            (board(card("") + card(rich("甲") + rich("乙"))), []),
            (board(card(rich("可以")) + card(rich("  ")) + card(rich("可以"))), ["可以", "可以"]),
        ]),
    ]


# 用途：逐项展示输入、预期、调试输出和实际值，遇到异常打印行号并继续，最后汇总成绩。
def check(page) -> None:
    scores = []
    failed = []
    page.set_default_timeout(1200)
    for group, (fn, tests) in enumerate(cases(), 1):
        passed = 0
        for index, (source, expected) in enumerate(tests, 1):
            key = f"{group}-{index}"
            print(f"\n动手 {key} · {fn.__name__}\n输入 HTML", source)
            print("预期", repr(expected), type(expected).__name__)
            page.set_content(source)
            print("你的 print ↓")
            try:
                actual = fn(page)
            except Exception:
                print("实际发生异常", traceback.format_exc())
            else:
                print("实际", repr(actual), type(actual).__name__)
                if type(actual) is type(expected) and actual == expected:
                    print("通过")
                    passed += 1
                    continue
                print("待完成或漏写 return" if actual is None else "未通过")
            failed.append(key)
        scores.append((passed, len(tests)))
        print(f"动手 {group} · 测试已通过 {passed}/{len(tests)}")
    print("\n========== 测试汇总 ==========")
    for group, (passed, total) in enumerate(scores, 1):
        print(f"动手 {group} · 测试已通过 {passed}/{total}")
    print(f"总计通过 {sum(x for x, _ in scores)}/{sum(y for _, y in scores)}")
    print("未通过项", "、".join(failed) or "无")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            check(browser.new_page(offline=True))
        finally:
            browser.close()

# 我的观察：为什么两张卡片、两个正文，仍然可能有一张卡片没有正文？
# 第一张卡片可能有两个正文
