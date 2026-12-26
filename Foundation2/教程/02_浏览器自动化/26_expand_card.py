"""第 26 课 | 一张回答卡片里的预览和全文

F5 离线运行，只改三个 pass。测试使用虚构页面，不访问知乎，不写 CSV。
模拟约定：有可见的“阅读全文”按钮表示折叠；更新全文后按钮才消失。
真实网站是否遵循这个顺序还需观察。侧栏有同名按钮。

输入示意
<div class="AnswerItem">
    <div class="RichContent-inner"><span class="RichText">北馆…</span></div>
    <button>阅读全文</button>
</div>
点击后预期正文为 '北馆周六开放。'，按钮消失，卡片数量保持不变。
"""
import traceback

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

CARDS = "#QuestionAnswers-answers .AnswerItem"


# 动手 1 | 用 card.get_by_role("button", name=..., exact=True)。
# 返回定位器本身。没有按钮时，定位器仍能调用 count() 得到 0。
# 用途：定位当前卡片内名为“阅读全文”的可见按钮，返回 Locator。
def find_expand(card):
    pass


# 动手 2 | 调用 find_expand(card)。0 个返回 True，多个返回 False。
# 恰好 1 个时，在 try 里 click(timeout=800)，再 wait_for(state="hidden", timeout=800)。
# 等完返回 True。用 except PlaywrightTimeoutError 捕获超时，返回 False。
# 用途：按需展开一张卡片，返回模拟页的正文是否已可读取。
def ensure_open(card) -> bool:
    pass


# 动手 3 | 用 page.locator(CARDS)、count()、nth(i) 逐张处理。
# 先检查是否拿够 target 条，再检查 ensure_open(card)，失败就 continue。
# 调用下方 read_body(card)，非空才 append。按原顺序保留相同文字。
# 输入 [折叠, 卡住, 已展开]，target=2 → ['北馆周六开放。', '南馆闭馆。']
# 用途：返回当前页面最多 target 条已展开的有效回答，不加载下一批。
def collect_open(page, target: int = 10) -> list[str]:
    pass


# 用途：沿用第 20 课的正文检查逻辑，返回一张卡片的正文或空字符串。
def read_body(card) -> str:
    body = card.locator(".RichContent-inner .RichText")
    if body.count() != 1:
        return ""
    return body.inner_text().strip()


# 以下为自测，无需修改。
# 用途：生成一张模拟回答卡片，普通展开会延迟 80 毫秒，卡住时只保留预览。
def sample_card(mode):
    text = {"已展开": " 南馆闭馆。 ", "空白": "   "}.get(mode, "北馆…")
    body = f'<span class="RichText">{text}</span>'
    button = '<button>阅读全文</button>'
    controls = {"折叠": button, "卡住": button, "重复": button * 2,
                "相似": "<button>阅读全文说明</button>"}.get(mode, "")
    if mode == "缺失":
        body = ""
    return f'<div class="AnswerItem" data-mode="{mode}"><div class="RichContent-inner">{body}</div>{controls}</div>'


# 用途：装入模拟页面，单独记录回答区和侧栏的点击次数。
def prepare(page, modes):
    cards = "".join(sample_card(mode) for mode in modes)
    page.set_content('<aside><button>阅读全文</button></aside>'
                     f'<div id="QuestionAnswers-answers">{cards}</div>' + """
    <script>
    window.hits = [0, 0];
    document.onclick = e => {
        if (e.target.tagName !== 'BUTTON') return;
        const card = e.target.closest('.AnswerItem');
        if (!card) { window.hits[1]++; return; }
        window.hits[0]++;
        if (card.dataset.mode === '折叠') {
            setTimeout(() => {
                card.querySelector('.RichText').textContent = '北馆周六开放。';
                e.target.remove();
            }, 80);
        }
    };
    </script>""")


# 用途：列出每组输入、预期结果和预期点击次数，供逐项对照。
def cases():
    return [
        [(["折叠", "折叠"], None, 1, 0), (["已展开"], None, 0, 0),
         (["相似"], None, 0, 0), (["重复"], None, 2, 0)],
        [(["折叠"], None, (True, "北馆周六开放。"), 1),
         (["已展开"], None, (True, "南馆闭馆。"), 0),
         (["重复"], None, (False, "北馆…"), 0),
         (["卡住"], None, (False, "北馆…"), 1)],
        [(["折叠", "卡住", "已展开"], 2, ["北馆周六开放。", "南馆闭馆。"], 2),
         (["空白", "缺失", "折叠", "折叠"], 10, ["北馆周六开放。"] * 2, 2),
         (["已展开", "折叠"], 1, ["南馆闭馆。"], 0),
         (["折叠"], 0, [], 0), ([], 10, [], 0)],
    ]


# 用途：运行一个测试，返回实际结果，保留用户自己的 print 输出。
def run_case(page, group, target):
    card = page.locator(CARDS).first
    if group == 1:
        button = find_expand(card)
        if button is None:
            return None
        return button.count()
    if group == 2:
        return ensure_open(card), read_body(card)
    return collect_open(page, target)


# 用途：显示各组实际输出和得分，最后汇总，未全过时返回非零退出码。
def check(browser):
    scores = []
    for group, tests in enumerate(cases(), 1):
        passed = 0
        for modes, target, expected, clicks in tests:
            page = browser.new_page()
            page.set_default_timeout(1500)
            print(f"\n动手 {group} 输入 {modes}，目标 {target}，预期 {expected!r}，点击 [回答, 侧栏] = {[clicks, 0]}")
            try:
                prepare(page, modes)
                actual = run_case(page, group, target)
                hits = page.evaluate("window.hits")
                ok = actual == expected and hits == [clicks, 0]
                print(f"实际 {actual!r}，点击 {hits}", "通过" if ok else "未通过")
                passed += ok
            except Exception:
                traceback.print_exc()
            finally:
                page.close()
        print(f"动手 {group} 测试已通过 {passed}/{len(tests)}")
        scores.append((passed, len(tests)))
    print("\n汇总", "  ".join(f"动手 {i} {a}/{b}" for i, (a, b) in enumerate(scores, 1)))
    print(f"测试已通过 {sum(a for a, b in scores)}/{sum(b for a, b in scores)}")
    return int(any(a != b for a, b in scores))


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            raise SystemExit(check(browser))
        finally:
            browser.close()
