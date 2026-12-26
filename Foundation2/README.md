# Foundation2 · 网页采集与数据分析

[正式作业](homework/) · [教学练习](tutorials/) · [语法笔记](tutorials/Foundation2语法笔记.md) · [辅导 Skill](.agents/skills/python-practice-tutor/SKILL.md)

## 作业进度

| 任务 | 进度 | 代码与说明 | 数据 |
| --- | --- | --- | --- |
| 01 教务通知 | 已完成 | [采集程序](homework/web_scraping/01_fzu_notices/notices.py) | [通知 CSV](homework/web_scraping/01_fzu_notices/notices.csv) |
| 02 知乎话题 | 离线测试 17/17，在线访问受限 | [程序入口](homework/web_scraping/02_zhihu/main.py) · [运行说明](homework/web_scraping/02_zhihu/) | 待采集 |
| 03 开源之夏 | 已在本地验证单个项目的五个字段 | [接口与进度](homework/web_scraping/03_ospp/) | 待批量采集 |
| 04 Open-Meteo | 未开始 | [任务说明](homework/web_scraping/04_open_meteo/) | 待采集 |
| 数据分析 | 未开始 | [Pandas、Matplotlib、NumPy](homework/data_analysis/) | 待生成 |

## 运行环境

使用 Python 3.10 及以上版本。在仓库根目录打开终端，激活虚拟环境后执行以下命令。

~~~bash
python -m pip install requests lxml playwright
python -m playwright install chromium
python Foundation2/tutorials/01_requests_xpath/14_check_crawler.py
python Foundation2/homework/web_scraping/02_zhihu/main.py
~~~

第一个脚本离线检查教务通知采集逻辑。第二个脚本在本地模拟浏览器页面，验证断点续采和 CSV 读回。测试中的 200 条回答为虚构样例。实际访问问题页时收到 40362，尚未完成在线采集。

## 学习记录

- [01～14 · requests 与 XPath](tutorials/01_requests_xpath/) 涵盖页面请求、正文解析、附件、分页与断点续采。
- [15～26 · Playwright](tutorials/02_playwright/) 涵盖浏览器定位、动态加载、问题与回答去重、CSV 导出。第 26 课保留待填写的练习。
- [完整课程目录](tutorials/README.md) 包含 07B、10B、10C 共 29 个脚本。教学文件按主题分组，组内保留原文件名以便相互导入。
