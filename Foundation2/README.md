# Foundation2 · 网页采集与数据分析

[正式作业](作业/) · [教学练习](教程/) · [语法笔记](教程/Foundation2语法笔记.md) · [辅导 Skill](.agents/skills/python-practice-tutor/SKILL.md)

## 作业进度

| 任务 | 进度 | 代码与说明 | 数据 |
| --- | --- | --- | --- |
| 01 教务通知 | 已完成 | [异步版](作业/网页采集/01_教务通知/async_notices.py) · [同步版](作业/网页采集/01_教务通知/notices.py) | [通知 CSV](作业/网页采集/01_教务通知/notices.csv) |
| 02 知乎话题 | 离线测试 17/17，在线访问受限 | [程序入口](作业/网页采集/02_知乎/main.py) · [运行说明](作业/网页采集/02_知乎/) | 待采集 |
| 03 开源之夏 | 经典模式 104 条，五列 | [接口与进度](作业/网页采集/03_开源之夏/) | [项目 CSV](作业/网页采集/03_开源之夏/projects.csv) |
| 04 Open-Meteo | 未开始 | [任务说明](作业/网页采集/04_历史天气/) | 待采集 |
| 数据分析 | 未开始 | [Pandas、Matplotlib、NumPy](作业/数据分析/) | 待生成 |

## 运行环境

使用 Python 3.10 及以上版本。在仓库根目录打开终端，激活虚拟环境后执行以下命令。

~~~bash
python -m pip install requests httpx lxml playwright
python -m playwright install chromium
python Foundation2/教程/01_网页解析/14_check_crawler.py
python Foundation2/作业/网页采集/02_知乎/main.py
~~~

第一个脚本离线检查教务通知采集逻辑。第二个脚本在本地模拟浏览器页面，验证断点续采和 CSV 读回。测试中的 200 条回答为虚构样例。实际访问问题页时收到 40362，尚未完成在线采集。

## 学习记录

- [01～14 · requests 与 XPath](教程/01_网页解析/) 涵盖页面请求、正文解析、附件、分页与断点续采。
- [15～26 · Playwright](教程/02_浏览器自动化/) 涵盖浏览器定位、动态加载、问题与回答去重、CSV 导出。第 26 课保留待填写的练习。
- [27 · 异步采集](教程/03_接口请求/27_async_notices.py) 练习共享信号量和并发测速。
- [完整课程目录](教程/README.md) 包含 07B、10B、10C 共 30 个脚本。教学文件按主题分组，组内保留原文件名以便相互导入。
