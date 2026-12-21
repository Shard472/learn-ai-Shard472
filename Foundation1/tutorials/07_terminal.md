# 第七课 · 终端里的下一行字，谁来读？

这是个人练习稿。先做第一关，约 5 分钟。每关下方都能直接写观察结果。编辑笔记时按 Ctrl+S 保存。

## 第一关　认出输入提示

以前做长门的作业时，你输入过 `长门,100,115`，PowerShell 报了“参数列表中缺少参量”。这次用同一行字做实验。

1. 在 VS Code 打开同目录的 [07_terminal.py](07_terminal.py)。把鼠标移到编辑器右上角的三角形上，记下浮出的命令名。若有多个选项，选“在终端中运行 Python 文件”（Run Python File in Terminal）。
2. 点运行，切到下方的“终端”。观察启动脚本的那行命令，以及脚本打印的三条路径。
3. 等看到 `图书馆留言 >`，输入下面这行，按回车。这里不用加引号。

```text
长门,100,115
```

4. 观察程序收到了什么。等 `PS ...>` 再次出现，再输入下面这条 PowerShell 命令。

```powershell
Get-Location
```

| 屏幕上的提示 | 接下来谁读你输入的内容 |
| --- | --- |
| `PS ...>` | PowerShell 会把输入解析成命令或表达式 |
| `图书馆留言 >` | 小脚本运行到 `input()`，会把这一行读成字符串 |
| `>>>` | Python 交互解释器在等 Python 代码。输入 `exit()` 可退出它 |

终端是显示文字、接收键盘输入的窗口。窗口里运行的程序可以变化。看到 PowerShell 提示符重新出现，说明这次前台运行的脚本已经结束了。

**我的观察**

- 我点的按钮叫……
- 运行或调试
- 留言的类型是……。有两个逗号，程序收到了几份数据？
- str，一份数据：长门，100，115
- 我上次看到报错时，谁在读那行字？我从哪里看出来的？
- 他要的是powershell的命令，我给他发的是程序的输入，发错了


## 第二关　把三角形按钮拆开看

在 PowerShell 提示符后逐行运行。只复制命令，别把提示符也复制进去。

```powershell
Set-Location -LiteralPath './Foundation1'
Get-Location
Get-ChildItem -Name
Get-Command python -All | Select-Object Source
python -c "import sys; print(sys.executable)"
```

- `Set-Location` 切换工作目录。含空格的路径用引号包起来。
- `Get-ChildItem` 列出当前目录的内容。能看到 `tutorials` 和 `WhiteDragonLibrary` 就找对地方了。
- `Get-Command` 列出命令候选。`-c` 让 Python 执行引号里的代码，打印实际运行的解释器路径后退出。

现在手动启动同一个脚本。等留言提示出现，输入任意一句话，按回车。

```powershell
python .\tutorials\07_terminal.py
```

如果 `python` 找不到或打开了商店，可以直接用之前作业用过的解释器。下面的 `&` 让 PowerShell 执行引号里的程序路径，后面是交给它的脚本路径。

```powershell
& (Get-Command python).Source '.\tutorials\07_terminal.py'
```

**怎样读懂运行按钮**

回看第一关。对于这次选择的“在终端中运行 Python 文件”，可以把启动命令拆成两部分读。先看它启动了哪个 Python，再看交给 Python 的是哪个脚本。把这两部分和脚本输出的第一、第三条路径对照。你之前截图中开头的 `&` 就是上面那种写法。

点按钮和手动输入 `python` 可能选中同一份解释器，也可能不同。即使版本号一样，也要看 `sys.executable`。只需记录观察到的情况，无须改环境设置。

**我的观察**

- 我的两种启动方式用的解释器是否相同？比较了哪条输出？
- 相同，这条输出谁在运行我？
- 如果同学问三角形做了什么，我会这样解释……
- 把py文件和终端的输入交给python解释器
## 第三关　同一个文件，换个位置启动

第二关运行时，工作目录在 `Foundation1`，脚本在它的 `tutorials` 子目录。现在逐行执行下面的命令。

```powershell
Set-Location -LiteralPath './tutorials'
Test-Path -LiteralPath '.\tutorials\07_terminal.py'
Test-Path -LiteralPath '.\07_terminal.py'
python .\07_terminal.py
```

如果上一关使用了完整的解释器路径，这里也可以用同样的方式，只修改脚本路径。完成留言后，再看第二、第三条路径。

`Test-Path` 只检查指定位置是否存在。`.\` 表示从工作目录出发，`..\` 表示回到上一级。以盘符和反斜杠开头的完整路径，例如 `D:\示例\练习.py`，属于绝对路径。

**我的观察**

- 两次检查的结果依次是……。第一个路径多走了哪一层？
- False和True，tutorials这一层
- 换目录后，工作目录和脚本文件的位置分别发生了什么变化？
- 工作目录从Foundation1变成Foundation1\tutorials，脚本文件的位置没变
## 最后一站　自己启动白龙图书馆

从第三关结束的位置出发，进入放着图书馆入口的目录。

```powershell
Set-Location -LiteralPath '..\WhiteDragonLibrary'
Get-ChildItem -Name
```

找到 `main.py` 后，模仿上一关自己写一条启动命令。看到菜单后输入 `0` 退出。留意输入前后的提示符。

## 文档二的个人草稿

考核要求写自己的终端问题和运行按钮的作用。用上面的实际观察写两小段，答题时可把路径简写成“解释器路径”和“脚本路径”。不用贴含用户名的截图。

### 我在作业里遇到的终端问题

当时我想……。屏幕上出现了……。后来我发现……。如果要测试一个只定义了函数的文件，我会……

提示：回忆 `display_status`。程序里只写了 `def`，谁负责调用它？如果没有 `input()`，它会停下来等键盘输入吗？

### 点击运行按钮后发生了什么

我使用的命令名是……。从终端里我观察到……。手动运行同一个文件时，我还要留意……
我当时想测试刚写的函数是不是正确的，结果没有输出，是因为我只定义了这个函数，但没有调用。
当时 PowerShell 尝试按照自己的语法解析 长门,100,115，发现语法不符合要求，所以报错
正确调用函数应该在定义函数的外面调用它 display_status("长门", 100, 115)
没有固定的输入提示
运行按钮帮我运行了python解释器和py文件
python.exe是python解释器，.py 文件就是保存 Python 源代码的文本文件
在powershell里运行也可以
工作目录决定相对路径从哪里开始计算。
脚本路径决定要执行哪个 .py 文件。
解释器路径决定使用哪个 Python 解释器。
py解释器的地址决定用哪份解释器（如果有多份解释器的话）
