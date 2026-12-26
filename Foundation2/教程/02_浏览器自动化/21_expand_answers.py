"""第 21 课 | 展开描述、加载一批、拿够就停

打开本文件按 F5。使用 Foundation2 的 .venv 和本地 Chromium。
全程离线，不登录，不写文件。只改三个 pass，第 20 课文件留在旁边。
模拟网页用按钮演示异步加载，按钮名称和结构不代表真实网站。
动手 3 直接调用动手 2。运行时先看第一处失败，底部有总分。
"""

from importlib import import_module
import traceback

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

lesson20 = import_module("20_zhihu_fields")
read_answers = lesson20.read_answers
read_description = lesson20.read_description

# 本课模拟页的结构。侧栏有同名按钮，查找时先限定区域。
# <div class="QuestionRichText">
#   <span class="RichText">简略版</span><button>显示全部</button>
# </div>
# <div id="QuestionAnswers-answers">
#   <div class="AnswerItem"> ... </div>
#   <button>加载更多</button>
# </div>
AREA = "#QuestionAnswers-answers"

# 类比：打开书籍目录。假设每个区域最多有一个同名按钮。
# shelf = page.locator(".Shelf")
# button = shelf.get_by_role("button", name="查看目录", exact=True)
# if button.is_visible():  # 可见为 True，隐藏或不存在为 False
#     button.click()       # 模拟单击，返回 None


# 动手 1 | 只处理 .QuestionRichText 内的“显示全部”。本题点击后文字立即改变。
# 可见才点击并返回 True，否则返回 False。不要点“收起”或侧栏。
# 输入：简略版 + 显示全部。预期：返回 True，页面文字变为“周末能借几本书？”。
# 用途：按需展开问题描述，返回本次是否点击了展开按钮。
def expand_description(page) -> bool:
    card = page.locator(".QuestionRichText")
    button = card.get_by_role("button", name="显示全部", exact=True)

    if button.is_visible():
        button.click()
        return True

    return False


# 动手 2 | 在 page.locator(AREA) 内找“加载更多”。不可见时直接返回 False。
# 点击前用 count_cards(page) 记录卡片数。点击一次，再调用 wait_for_growth(page, before)。
# 等待工具已写好，直接使用它返回的 bool。别把 click() 的返回值当作加载结果。
# 输入：5 张卡片，下一批 3 张。预期：只点击一次，变成 8 张，返回 True。
# 用途：尝试加载一批回答，返回卡片数是否实际增加。
def load_once(page) -> bool:
    area = page.locator(AREA)
    button = area.get_by_role("button", name="加载更多", exact=True)
    if button.is_visible():
        before = count_cards(page)
        button.click()
        return wait_for_growth(page, before)
    return False


# 动手 3 | read_answers(page) 是你上节课的函数，返回 list[str]，每次都是整页快照。
# 先读一次。用 for ... in range(max_rounds) 限制尝试次数，每轮先判断是否够 target 条。
# 够了就 break。否则调用一次 load_once(page)，没增长就 break，增长后重新读整页。
# 循环外返回列表前 target 项。不要用 extend 累加整页，也不要删除文字相同的回答。
# 输入：已有 5 条，每次多 3 条，目标 10。预期：5 → 8 → 11，点击 2 次，返回前 10 条。
# 用途：在轮数上限内收集有效回答，按页面顺序最多返回 target 条，不够就返回已有的。
def collect_answers(page, target: int = 10, max_rounds: int = 5) -> list[str]:
    answers = read_answers(page)
    for i in range (max_rounds):
        if len(answers) >= target:
            break
        if not load_once(page):
            break
        answers = read_answers(page)
    return answers[:target]


# 以下是教学工具和自测，无需修改。
# 用途：统计回答区域中的卡片数量，包括还没有有效正文的卡片。
def count_cards(page) -> int:
    return page.locator(AREA + " .AnswerItem").count()


# 用途：等待第一个新增卡片出现，模拟页一次插入整批，超时返回 False。
def wait_for_growth(page, before: int) -> bool:
    cards = page.locator(AREA + " .AnswerItem")
    try:
        cards.nth(before).wait_for(state="attached", timeout=800)
    except PlaywrightTimeoutError:
        return False
    return True


# 用途：搭建离线页面。每批是一个文字列表，空批模拟没有进展，侧栏按钮用于检查误点。
def prepare(page, mode, initial, batches, hidden):
    page.set_content("""
    <aside><button>显示全部</button><button>加载更多</button></aside>
    <div class="QuestionRichText"><span class="RichText">简略版</span></div>
    <div id="QuestionAnswers-answers"><section></section><button>加载更多</button></div>
    """)
    page.evaluate("""([mode, initial, batches, hidden]) => {
      window.stats = [0, 0, 0];
      document.querySelectorAll('aside button').forEach(b => b.onclick = () => stats[2]++);
      const q = document.querySelector('.QuestionRichText');
      if (mode === '无描述') q.remove();
      else {
        const b = document.createElement('button');
        q.append(b);
        b.textContent = mode === '已展开' ? '收起' : '显示全部';
        b.hidden = mode === '隐藏';
        if (mode === '已展开') q.firstElementChild.textContent = '周末能借几本书？';
        b.onclick = () => {
          stats[0]++;
          q.firstElementChild.textContent = '周末能借几本书？';
          b.textContent = '收起';
        };
      }
      const list = document.querySelector('section');
      const more = list.nextElementSibling;
      const add = texts => texts.forEach(text => {
        const el = document.createElement('div');
        el.className = 'AnswerItem';
        el.innerHTML = '<div class="RichContent-inner"><span class="RichText"></span></div>';
        el.querySelector('span').textContent = text;
        list.append(el);
      });
      add(initial);
      if (!batches.length) more.remove();
      more.hidden = hidden;
      more.onclick = () => {
        stats[1]++;
        more.disabled = true;
        const batch = batches.shift();
        setTimeout(() => {
          add(batch);
          more.disabled = false;
          if (!batches.length) more.remove();
        }, 80);
      };
    }""", [mode, initial, batches, hidden])


# 用途：给出输入、预期返回值、预期描述或卡片数、预期点击次数。
def cases():
    rows = [f"回答{i}" for i in range(1, 12)]
    return [
        (expand_description, [
            ({"mode": "折叠"}, True, "周末能借几本书？", 1),
            ({"mode": "已展开"}, False, "周末能借几本书？", 0),
            ({"mode": "无描述"}, False, "", 0),
            ({"mode": "隐藏"}, False, "简略版", 0),
        ]),
        (load_once, [
            ({"initial": rows[:5], "batches": [rows[5:8], rows[8:]]}, True, 8, 1),
            ({}, False, 0, 0),
            ({"batches": [["甲"]], "hidden": True}, False, 0, 0),
            ({"initial": ["甲"], "batches": [[]]}, False, 1, 1),
        ]),
        (collect_answers, [
            ({"initial": rows[:5], "batches": [rows[5:8], rows[8:]]}, rows[:10], 11, 2),
            ({"initial": rows, "batches": [["多余"]]}, rows[:10], 11, 0),
            ({"initial": ["甲"], "batches": [[] , ["乙"]]}, ["甲"], 1, 1),
            ({"batches": [["甲"], ["乙"]], "max_rounds": 1}, ["甲"], 1, 1),
            ({"initial": ["甲"], "batches": [[" "], ["甲"]], "target": 2}, ["甲", "甲"], 3, 2),
            ({"initial": ["甲"], "batches": [["乙"]], "max_rounds": 0}, ["甲"], 1, 0),
            ({"initial": ["甲"]}, ["甲"], 1, 0),
        ]),
    ]


# 用途：逐项展示输入、预期、实际值、类型与点击次数，保留 print 和报错行号，汇总成绩。
def check(browser):
    scores, failures = [], []
    for group, (fn, tests) in enumerate(cases(), 1):
        passed = 0
        for index, (changes, expected, state, clicks) in enumerate(tests, 1):
            key = f"{group}-{index}"
            data = dict(mode="折叠", initial=[], batches=[], hidden=False)
            if group == 3:
                data.update(target=10, max_rounds=5)
            data.update(changes)
            print(f"\n动手 {key} · {fn.__name__} 输入", data)
            label = "描述" if group == 1 else "卡片数"
            print("预期", repr(expected), type(expected).__name__, label, repr(state), "点击", clicks)
            page = browser.new_page(offline=True)
            page.set_default_timeout(1200)
            try:
                prepare(page, data["mode"], data["initial"], data["batches"], data["hidden"])
                print("你的 print ↓")
                actual = fn(page, data["target"], data["max_rounds"]) if group == 3 else fn(page)
                observed = read_description(page) if group == 1 else count_cards(page)
                stats = page.evaluate("window.stats")
                wanted = [clicks, 0, 0] if group == 1 else [0, clicks, 0]
                print("实际", repr(actual), type(actual).__name__, label, repr(observed),
                      "点击 [展开, 加载, 侧栏]", stats)
                if (type(actual) is type(expected) and actual == expected
                        and observed == state and stats == wanted):
                    print("通过")
                    passed += 1
                    continue
                print("待完成或漏写 return" if actual is None else "未通过")
            except Exception:
                print(traceback.format_exc())
            finally:
                page.close()
            failures.append(key)
        scores.append(f"动手 {group} · 测试已通过 {passed}/{len(tests)}")
        print(scores[-1])
    total = sum(len(tests) for _, tests in cases())
    print("\n========== 测试汇总 ==========", *scores, sep="\n")
    print(f"总计通过 {total - len(failures)}/{total}")
    print("未通过项", "、".join(failures) or "无")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            check(browser)
        finally:
            browser.close()

# 我的观察：第一次读到 [甲, 乙]，加载后读到 [甲, 乙, 丙]。如果用 extend 会出现什么？
# 每次读取的是整个页面的回答，包含之前已经读取过的内容。
# 如果使用 extend，就会得到 [甲, 乙, 甲, 乙, 丙]，造成重复采集。
