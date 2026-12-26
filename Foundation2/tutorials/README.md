# Foundation2 课程目录

[语法笔记](./Foundation2语法笔记.md) · [通知采集作业](../homework/notice_crawler/notices.py)

从仓库根目录运行第一课，或在 VS Code 中选好 Python 解释器后打开对应脚本。

~~~sh
python -m pip install requests lxml playwright
python -m playwright install chromium
python Foundation2/tutorials/01_first_page.py
~~~

按课号顺序阅读。脚本之间会相互导入，下载时请保留目录结构。默认练习使用本地样例，第 03 课会在脚本旁生成 CSV。部分课程另有联网入口，运行前请阅读文件开头的说明。

第 06 课需要自己在本目录创建 `fzu_notice.py`，第 07B 课用模拟响应检查这份练习。第 14 课读取上方链接中的作业脚本。


## 网页请求与通知列表

- [01 · 请求网页](./01_first_page.py)
- [02 · 通知详情与链接](./02_notice_details.py)
- [03 · CSV 读写](./03_notice_csv.py)
- [04 · 通知列表](./04_notice_list.py)
- [05 · 日期与发布部门](./05_notice_fields.py)
- [06 · 复用字段提取函数](./06_use_fields.py)
- [07 · 收集整页通知](./07_collect_page.py)
- [07B · 整页采集自测](./07b_page_practice.py)
- [08 · 缺失字段](./08_missing_fields.py)

## 正文、附件与批量采集

- [09 · 提取正文](./09_notice_content.py)
- [10 · 附件链接](./10_attachment_links.py)
- [10B · 下载次数参数](./10b_download_counts.py)
- [10C · 查询下载次数](./10c_attachment_counts.py)
- [11 · 翻页](./11_pagination.py)
- [12 · 整合通知数据](./12_notice_pipeline.py)
- [13 · 小批量预览](./13_live_preview.py)
- [14 · 断点续爬自测](./14_check_crawler.py)

## Playwright 与问题页

- [15 · 浏览器自动化](./15_browser_basics.py)
- [16 · 观察话题页](./16_zhihu_observe.py)
- [17 · 问题 ID 去重](./17_zhihu_question_ids.py)
- [18 · 滚动加载](./18_zhihu_load_more.py)
- [19 · 观察问题详情](./19_zhihu_question_probe.py)
