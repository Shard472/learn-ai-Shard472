# Foundation2 课程目录

[语法笔记](./Foundation2语法笔记.md) · [通知采集作业](../homework/web_scraping/01_fzu_notices/notices.py)

从仓库根目录运行第一课，或在 VS Code 中选好 Python 解释器后打开对应脚本。

~~~sh
python -m pip install requests lxml playwright
python -m playwright install chromium
python Foundation2/tutorials/01_requests_xpath/01_first_page.py
~~~

按课号顺序阅读。脚本之间会相互导入，下载时请保留目录结构。默认练习使用本地样例，第 03 课会在脚本旁生成 CSV。部分课程另有联网入口，运行前请阅读文件开头的说明。

第 06 课需要自己在 01_requests_xpath 目录创建 `fzu_notice.py`，第 07B 课用模拟响应检查这份练习。第 14 课读取上方链接中的作业脚本。


## 网页请求与通知列表

- [01 · 请求网页](./01_requests_xpath/01_first_page.py)
- [02 · 通知详情与链接](./01_requests_xpath/02_notice_details.py)
- [03 · CSV 读写](./01_requests_xpath/03_notice_csv.py)
- [04 · 通知列表](./01_requests_xpath/04_notice_list.py)
- [05 · 日期与发布部门](./01_requests_xpath/05_notice_fields.py)
- [06 · 复用字段提取函数](./01_requests_xpath/06_use_fields.py)
- [07 · 收集整页通知](./01_requests_xpath/07_collect_page.py)
- [07B · 整页采集自测](./01_requests_xpath/07b_page_practice.py)
- [08 · 缺失字段](./01_requests_xpath/08_missing_fields.py)

## 正文、附件与批量采集

- [09 · 提取正文](./01_requests_xpath/09_notice_content.py)
- [10 · 附件链接](./01_requests_xpath/10_attachment_links.py)
- [10B · 下载次数参数](./01_requests_xpath/10b_download_counts.py)
- [10C · 查询下载次数](./01_requests_xpath/10c_attachment_counts.py)
- [11 · 翻页](./01_requests_xpath/11_pagination.py)
- [12 · 整合通知数据](./01_requests_xpath/12_notice_pipeline.py)
- [13 · 小批量预览](./01_requests_xpath/13_live_preview.py)
- [14 · 断点续爬自测](./01_requests_xpath/14_check_crawler.py)

## Playwright 与问题页

- [15 · 浏览器自动化](./02_playwright/15_browser_basics.py)
- [16 · 观察话题页](./02_playwright/16_zhihu_observe.py)
- [17 · 问题 ID 去重](./02_playwright/17_zhihu_question_ids.py)
- [18 · 滚动加载](./02_playwright/18_zhihu_load_more.py)
- [19 · 观察问题详情](./02_playwright/19_zhihu_question_probe.py)

- [20 · 读取问题和回答](./02_playwright/20_zhihu_fields.py)
- [21 · 展开与加载更多](./02_playwright/21_expand_answers.py)
- [22 · 整合单题记录](./02_playwright/22_collect_question.py)
- [23 · 批量采集与分类](./02_playwright/23_collect_batch.py)
- [24 · CSV 导出和读回](./02_playwright/24_export_answers.py)
- [25 · 页面状态检查](./02_playwright/25_question_check.py)
- [26 · 单条回答展开（待填写练习）](./02_playwright/26_expand_card.py)

第 26 课保留三个 pass。第 20～25 课默认使用本地模拟页。第 25 课联网时需要在 --live 后提供问题编号。

## 后续主题

[API 与 JSON](03_api/) · [数据分析](04_data_analysis/)
