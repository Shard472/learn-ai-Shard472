"""第 10 课 B | 附件编号怎么变成下载次数？

先按 F5 看演示。下面的两个 pass 由你完成。全程离线，数据虚构。
浏览器拿到通知后，还会发起一次查询，把返回的次数填进页面。
附件的 download.jsp 用于下载文件。查次数只需要 clicktimes.jsp。

浏览器实验
在带附件的通知页按 F12，打开“网络”，过滤 clicktimes.jsp，再刷新一次。
点开请求，在“标头”或“负载”里找查询参数 type 为 wbnewsfile 的那一条。
看“响应”，对照 wbnewsid 和 wbshowtimes。无需点击附件。
"""

from urllib.parse import parse_qs, urlsplit
import traceback

import requests


# 动手 1 | 把下载链接里的参数改成查询次数所需的参数
# 输入是 10A 返回的 row["url"]，即完整下载链接字符串。
# 复习：parse_qs(urlsplit(address).query) 会得到一个字典，每个值都是列表。
# 例子：把书架网址里的 book 改名为查询接口使用的 book_id。
# data = parse_qs(urlsplit("https://example.org/books?book=17").query)
# number = data.get("book", [""])[0]       # "17"
# print({"book_id": number})              # {'book_id': '17'}
#
# 输入  https://example.org/system/_content/download.jsp?owner=7&wbfileid=42
# 中间  {'owner': ['7'], 'wbfileid': ['42']}
# 预期  {'wbnewsid': '42', 'owner': '7', 'type': 'wbnewsfile', 'randomid': 'nattach'}
# 规则  wbfileid 的值放进 wbnewsid。owner 原样保留。后两项固定。
# 缺少文件编号或 owner 时返回空字典 {}，表示跳过本次查询。
# 用途：从一个下载链接生成查询参数字典，信息不足时返回空字典。
def count_params(address: str) -> dict[str, str]:
    params = parse_qs(urlsplit(address).query)
    owner = params.get("owner", [""])[0]
    wbfileid = params.get("wbfileid", [""])[0]
    if not owner or not wbfileid:
        return {}
    result = {
        "wbnewsid": wbfileid,
        "owner": owner,
        "type": 'wbnewsfile',
        "randomid": 'nattach'
    }
    return result
    # response = requests.get(address,params = params,tiemout = 10)
    # response.raise_for_status()
    # data = response.json()
    # print(data)


# 动手 2 | 从响应中读次数
# 先看 F5 演示。真实请求成功后，response.json() 能把这里的 JSON 对象转成字典。
# 传进来的 data 已经是字典了，不需要再调用 .json()。
# 例子：{"stock": 0}.get("stock") 得到 0，{}.get("stock") 得到 None。
# 输入  {"wbshowtimes": 15, "randomid": "nattach", "wbnewsid": 42}
# 预期  15（int）。如果次数是 0，返回 0。没有这个键时返回 None。
# 提示  不要用 if 次数 判断键是否存在。0 也会让 if 条件不成立。
# int | None 表示返回值可以是整数或 None。
# 用途：读出响应字典中的下载次数，缺少字段时返回 None。
def read_count(data: dict) -> int | None:
    return data.get("wbshowtimes")


# 笔记 | 同一份附件又被下载了一次，wbnewsid 和 wbshowtimes 哪个会变？
# 我的解释：webshowtimes会变，wbnewsid是附件的编号，wbshowtimes是附件的下载次数


# 用途：离线展示 params 如何组成网址，以及 JSON 文本如何变成字典。
def demo():
    address = "https://example.org/stock"
    params = {"book_id": "17", "room": "2"}
    # 联网时的写法（本课不执行）
    # response = requests.get(address, params=params, timeout=10)
    # response.raise_for_status()
    # data = response.json()
    print("查询参数", params)
    print("拼好的网址", requests.Request("GET", address, params=params).prepare().url)
    response = requests.Response()
    response._content = b'{"book_id": 17, "stock": 0}'
    print("响应文本", type(response.text).__name__, response.text)
    data = response.json()
    print("解析结果", type(data).__name__, data)
    print("库存为零", data.get("stock"), "缺少字段", data.get("price"))


# 用途：展示一组输入、预期和实际值，保留调试输出，返回是否通过。
def run_case(fn, label, value, expected):
    print(f"\n── {label} ──")
    print("输入", type(value).__name__, repr(value))
    print("预期", type(expected).__name__, repr(expected))
    print("┌ 你的调试输出")
    try:
        actual = fn(value)
    except Exception:
        print("└ 函数抛出异常\n", traceback.format_exc().rstrip())
        return False
    print("└ 调试结束")
    print("实际", type(actual).__name__, repr(actual))
    ok = type(actual) is type(expected) and actual == expected
    print("通过" if ok else "未通过")
    return ok


# 用途：分别检查请求参数与下载次数，打印每组成绩和总成绩。
def check():
    demo()
    base = "https://example.org/system/_content/download.jsp?"
    fixed = {"type": "wbnewsfile", "randomid": "nattach"}
    groups = [
        (count_params, [
            ("普通链接", base + "owner=7&wbfileid=42", {"wbnewsid": "42", "owner": "7", **fixed}),
            ("参数换序", base + "wbfileid=86&owner=9&extra=1", {"wbnewsid": "86", "owner": "9", **fixed}),
            ("缺编号", base + "owner=7", {}),
            ("缺 owner", base + "wbfileid=42", {}),
        ]),
        (read_count, [
            ("编号和次数不同", {"wbshowtimes": 15, "randomid": "nattach", "wbnewsid": 42}, 15),
            ("零次下载", {"wbshowtimes": 0, "wbnewsid": 86}, 0),
            ("次数未知", {"wbnewsid": 42}, None),
        ]),
    ]
    scores = []
    failed = []
    total = 0
    for step, (fn, cases) in enumerate(groups, 1):
        print(f"\n动手 {step} · {fn.__name__}")
        if step == 2:
            print("提示：pass 也会返回 None，单独通过缺失值测试不代表已完成。")
        passed = 0
        for label, value, expected in cases:
            if run_case(fn, label, value, expected):
                passed += 1
            else:
                failed.append(f"动手 {step} · {label}")
        total += len(cases)
        scores.append(f"动手 {step} · 测试已通过 {passed}/{len(cases)}")
        print(scores[-1])
    print("\n========== 测试汇总 ==========")
    print(*scores, sep="\n")
    print(f"总计通过 {total - len(failed)}/{total}")
    if failed:
        print("待检查", "、".join(failed))


if __name__ == "__main__":
    check()
