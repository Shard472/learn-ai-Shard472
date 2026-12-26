"""第 6 课 | 把自己写过的函数用到真实通知上

先在本文件按 F5 看演示，再在同目录新建 fzu_notice.py 完成两处练习。
演示只读虚构通知，不联网。正式作业运行时会访问一次列表页。
在 VS Code 里可以右键本文件的标签，选择向右拆分，左边打开正式作业。
"""

from importlib import import_module
from lxml import html

# 一、导入你写过的函数
# 文件名以数字开头，使用 import_module，括号里填文件名，不含 .py。
# fields 是给这个模块起的名字。fields.read_date 就是第五课中你定义的函数。
# 第五课末尾有 if __name__ == "__main__" 保护，所以导入时不会运行那六个测试。
fields = import_module("05_notice_fields")

# 二、观察同一条通知
# 字符串 source 经过解析后，node 代表一整个 li，和正式作业里的 nodes[0] 类型相同。
source = """<li>
  <span class="doclist_time">
    2030-02-03
  </span>【 资料室 】
  <a href="info/21.htm">地图借阅说明</a>
</li>"""
node = html.fromstring(source)


# 用途：用一条虚构通知演示如何调用第五课的两个函数，并对照预期值显示日期和部门。
def demo():
    print("输入 HTML\n", source)
    print("日期原文", node.xpath("./span/text()"))
    print("部门所在的直接文字", node.xpath("./text()"))

    # 示例：把节点交给函数，把返回值存进变量，再使用它。
    date = fields.read_date(node)
    print(f"\n日期  预期 '2030-02-03'  实际 {date!r}  类型 {type(date).__name__}")
    print("┌ 你的 read_publisher 内部的 print")
    publisher = fields.read_publisher(node)
    print("└ 调试结束")
    print(f"部门  预期 '资料室'  实际 {publisher!r}  类型 {type(publisher).__name__}")
    print("检查结果", "通过" if (date, publisher) == ("2030-02-03", "资料室") else "请检查第五课的函数")


# 三、动手位置：fzu_notice.py。保留你写好的请求和标题、链接提取代码。
#
# 动手 1 | 在文件顶部导入第五课
# 参考本文件的 import_module 导入行和 fields 赋值行。
# 两份 .py 各自拥有自己的变量，所以正式作业也需要导入一次。
# 不要复制这里的 source 和 node，正式作业已经有真实的 node 了。
#
# 动手 2 | 在 if nodes: 内，打印完整网址的下一行继续写，和上一行对齐。
# 输入：node，也就是 nodes[0]。把同一个节点分别交给 read_date 和 read_publisher。
# 保存两个返回值，再用你熟悉的 f-string 分两行打印。暂时只处理第一条。
# 预期：原有标题和网址后面多出“发布日期”和“发布部门”。日期没有空白，部门没有【】。
# 自查：到浏览器里核对同一条通知的 span 和部门。真实内容会更新，不要写死示例值。
# 如果出现“原始文字段”，那是你在第五课函数里写的 print，调用函数时它也会执行。
# 如果报 'str' object has no attribute 'xpath'，检查是不是把 title 或 href 传进去了。
#
# 思考：为什么两个函数都收到同一个 node，却能取到不同的内容？

if __name__ == "__main__":
    demo()
