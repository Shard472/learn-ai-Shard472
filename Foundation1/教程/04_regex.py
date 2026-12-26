"""第四课 | 用正则表达式整理图书馆值班记录

直接运行看示例，再搜索「动手 1」。每次只替换一处 pass，保存后运行。
本课练习约定：编号是大写 L 后跟恰好 3 位半角数字。只检查格式，不查是否存在。
三题分别练判断、提取和替换。底部的自测不用改。
"""

import re  # Python 自带的正则表达式模块


# 先看另一种编号：书架号 B07。
# r"..." 是原始字符串，让反斜杠留给正则表达式处理。r 写在引号外。
# B        原样匹配大写 B
# [0-9]    匹配一位数字，从 0 到 9。不用 \d，因为它也能匹配全角数字。
# {2}      紧挨在谁后面，就让谁恰好重复两次
# 合起来，r"B[0-9]{2}" 可以匹配 B07、B12。
def demo() -> None:
    pattern = r"B[0-9]{2}"
    for text in ["B07", "B7", "B071", "书架B07"]:
        match = re.fullmatch(pattern, text)
        print(text, "整串符合吗？", match is not None)


# 动手 1 | 判断单个编号
# re.fullmatch(规则, 文字) 要求整个字符串都符合规则。
# 匹配成功时得到一个匹配对象，失败时得到 None。用「is not None」转成布尔值。
# 示例：return re.fullmatch(r"B[0-9]{2}", text) is not None
# 任务：改成借阅编号的规则。L001、L000 合格，l001、L01、L0012、前后带空格都不合格。
def valid_id(text: str) -> bool:
    return re.fullmatch(r"L[0-9]{3}", text) is not None


# 动手 2 | 从整段文字中找出所有独立编号
# re.findall(规则, 文字) 会从左到右找。本课规则不含捕获组，得到匹配字符串的列表。
# 例如 re.findall(r"B[0-9]{2}", "B07、B12") 得到 ["B07", "B12"]。
# 但用它查 "B071"，也会捡走开头的 "B07"。fullmatch 管整串，findall 会找局部。
#
# 这道题先用现成的左右边界，只需要在中间放入第一题的编号规则。
# 我们约定：编号左右都不能紧挨英文字母、半角数字或下划线。紧挨汉字和标点可以。
#   (?<![A-Za-z0-9_])   看左边一格，不能是括号中列出的字符
#   (?![A-Za-z0-9_])    看右边一格，同理。两边都只检查，不取走字符。
# 例子：r"(?<![A-Za-z0-9_])B[0-9]{2}(?![A-Za-z0-9_])"
# 为什么不用 \b？Python 默认把汉字和英文字母都当作单词字符，「借B07」中借和 B 之间没有 \b。
LEFT = r"(?<![A-Za-z0-9_])"
RIGHT = r"(?![A-Za-z0-9_])"


# 任务：用 + 拼接 LEFT、编号规则、RIGHT，再把拼好的规则交给 re.findall。
# 写法参考：pattern = LEFT + r"B[0-9]{2}" + RIGHT
# 输入 "借L002，XL004，L0012，还L002" 应得到 ["L002", "L002"]。
# 保留顺序和重复项。没有匹配时 findall 自己会返回 []。
def extract_ids(text: str) -> list[str]:
    pattern = LEFT + r"L[0-9]{3}" + RIGHT
    return re.findall(pattern,text)


# 动手 3 | 把独立编号替换为固定文字
# re.sub(规则, 替换成什么, 原文) 返回新字符串。注意三个参数的位置。
# re.sub(r"猫", "龙", "猫在看猫") 得到 "龙在看龙"。
# 任务：沿用第二题的完整规则，把每个独立借阅编号换成 "[编号]"，其余内容原样保留。
# 例如 "借L001，还L002，L0012" 变成 "借[编号]，还[编号]，L0012"。
# 如果不想把规则写两遍，可以在 RIGHT 下方定义一个常量，供两个函数共用。
def mask_ids(text: str) -> str:
    return re.sub(LEFT + r"L[0-9]{3}" + RIGHT, "[编号]", text)


# -------- 自测区 | 可折叠 --------
def check() -> None:
    groups = [
        (valid_id, [
            ("L001", True), ("L000", True), ("l001", False), ("L12", False),
            ("L0001", False), (" L012 ", False), ("L１２３", False), ("", False),
        ]),
        (extract_ids, [
            ("L008 L003 L008", ["L008", "L003", "L008"]),
            ("借L002，还L001。", ["L002", "L001"]),
            ("XL123 L1234 L123A _L444 L111_ 9L001", []),
            ("L0012，L012；l009", ["L012"]), ("", []),
        ]),
        (mask_ids, [
            ("L003，L003", "[编号]，[编号]"),
            ("已还L007。", "已还[编号]。"),
            ("L0030 XL009 L012_", "L0030 XL009 L012_"),
            ("L005\nL006", "[编号]\n[编号]"), ("", ""),
        ]),
    ]
    for step, (fn, cases) in enumerate(groups, 1):
        for text, expected in cases:
            try:
                actual = fn(text)
            except (re.error, TypeError, NameError) as error:
                print(f"动手 {step}，输入 {text!r} 时出错：{error}")
                return
            if actual is None:
                print(f"轮到动手 {step}。若已替换 pass，检查 return。第一题要返回 True 或 False。")
                return
            if type(actual) is not type(expected) or actual != expected:
                print(f"动手 {step}：输入 {text!r}\n预期 {expected!r}\n实际 {actual!r}")
                return
        print(f"动手 {step} 通过 {len(cases)} 组测试。")
    print("笔记素材：同样的规则，为什么 fullmatch 会拒绝 L0012，而不加边界的 findall 能找到 L001？")
    # fullmatch 要求整串符合规则，L0012 多了一个数字，所以不符合。
    # findall 只要找到局部符合的就行，L0012 的开头 L001 符合规则，所以它会被找出来。


if __name__ == "__main__":
    demo()
    check()
