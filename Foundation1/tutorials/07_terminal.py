"""配合 07_terminal.md 使用。先看运行结果，不用改代码。"""

import sys
from pathlib import Path


def main() -> None:
    print("谁在运行我？", sys.executable)
    print("工作目录在哪？", Path.cwd())
    print("脚本文件在哪？", Path(__file__).resolve())
    print("程序正在等你输入。试试把带逗号的内容当作一行文字交给它。")
    text = input("图书馆留言 > ")
    print(f"收到 {text!r}，类型是 {type(text).__name__}。")
    print("留言结束，程序即将退出。")


if __name__ == "__main__":
    main()
