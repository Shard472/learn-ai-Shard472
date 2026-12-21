"""第三课 | 白龙图书馆的广播

先运行一次看示范，然后搜索「动手 1」。每做一题，保存并运行一次。
前两题替换 pass，第三题只加一行。底部的自测不用改。
"""

from collections.abc import Callable

# 第一课的 sorted(titles, key=length) 里，你把 length 这个函数交给了 sorted。
# 现在换你来接收一个函数。先看带不带括号的区别。
def bell() -> str:
    return "叮咚"


def demo() -> None:
    sound = bell            # 没有括号，sound 和 bell 指向同一个函数
    print(sound is bell)    # True
    text = sound()          # 有括号，现在才调用，text 拿到字符串
    print(text)             # 叮咚


# Callable 表示可以调用。[] 表示调用时不用传参数，str 表示调用后返回字符串。
# 给这个类型起个短名字。看到 Message 就读作「不收参数、返回字符串的函数」。
Message = Callable[[], str]


# 动手 1 | 替别人按一次铃
# 当我们写 play(bell) 时，参数 func 接到的是 bell 本身。
# 要求：调用 func 一次，把得到的字符串返回给调用者。只需写一行。
# 别写死 bell 或 "叮咚"，别人也可以传进来另一个函数。
def play(func: Message) -> str:
    return func()


# 先读例子 | 怎样给原来的消息加上书名号？
# def 也能写在另一个函数里。读到内层 def 时，只定义它，暂时不执行它的函数体。
def as_title(func: Message) -> Message:
    def wrapper() -> str:
        text = func()
        return f"《{text}》"

    return wrapper  # 和内层 def 对齐。交出新函数，等别人决定何时调用。


def book_name() -> str:
    return "云朵图鉴"


def demo_title() -> None:
    show_title = as_title(book_name)  # 得到 wrapper。它还记得 func 指向 book_name。
    print(book_name())                # 云朵图鉴
    print(show_title())               # 《云朵图鉴》


# 动手 2 | 写自己的装饰器
# 要求：把任意一条消息加上前缀「[广播] 」。方括号用英文，后面有一个空格。
# 比如 announce(bell) 得到一个新函数，调用这个新函数才得到 "[广播] 叮咚"。
# 第一步，在下面定义一个没有参数的内层函数，名字可以叫 wrapper。
# 第二步，在内层调用 func，把加上前缀的字符串返回去。可以复用动手 1 的 play。
# 第三步，回到外层缩进，把内层函数本身返回去。想想此处该不该写括号。
# 只加前缀，不要 print。拿不准缩进时，往上看 as_title 的两个 return。
def announce(func: Message) -> Message:
    def wrapper() -> str:
        return f"[广播] {play(func)}"
    return wrapper


# 动手 3 | 认识 @
# 下面两种写法效果相同，选一种就够了。
#
# 写法 A                         写法 B
# def name():                    @as_title
#     return "星图"              def name():
# name = as_title(name)              return "星图"
#
# @ 后跟装饰器名字，紧挨着下一行的 def，和 def 左对齐。
# 要求：只在 closing 的 def 正上方加一行，用你刚写的 announce 装饰它。
# 保持函数体原样。完成后 closing() 应得到 "[广播] 还有十分钟闭馆"。
# 先做完动手 2 再加这一行，因为 Python 读到函数定义时就会应用装饰器。
@announce
def closing() -> str:
    return "还有十分钟闭馆"


# -------- 自测区 | 先折叠也没关系 --------
def check() -> None:
    calls = []

    def ticket() -> str:
        calls.append(1)
        return f"L{len(calls):03d}"

    step = 1
    try:
        result = play(ticket)
        if result != "L001" or len(calls) != 1:
            print(f"动手 1：原函数调用了 {len(calls)} 次，预期 1 次。")
            print("要返回调用结果。检查 pass、return 和括号。")
            return
        print("动手 1 通过。")

        step = 2
        calls.clear()
        wrapped = announce(ticket)
        if calls:
            print("动手 2：还没按播放键就响了。检查 func() 的缩进和外层 return 的括号。")
            return
        if not callable(wrapped):
            print("动手 2：外层还没交出一个能调用的函数。看看 as_title 最后一行。")
            return
        for number in (1, 2):
            actual = wrapped()
            expected = f"[广播] L{number:03d}"
            if len(calls) != number or actual != expected:
                print(f"动手 2：预期 {expected!r}，实际 {actual!r}。每次播放只调用一次原函数。")
                return
        if announce(bell)() != "[广播] 叮咚":
            print("动手 2：换一种消息也要能用。检查有没有写死内容。")
            return
        print("动手 2 通过。")

        step = 3
        actual = closing()
        if actual != "[广播] 还有十分钟闭馆":
            print(f"动手 3：目前得到 {actual!r}。检查 closing 上方的装饰器。")
            return
        print("动手 3 通过。笔记素材：两个 return 分别交出了什么？哪个先执行？")
        # 一个交出函数，一个交出字符串。先执行内层的 return，外层 return 只是交出内层函数本身。
    except TypeError as error:
        print(f"动手 {step}：{error}")
        print("检查括号。函数可以调用，字符串不能再当作函数调用。")


if __name__ == "__main__":
    demo()
    demo_title()
    check()
