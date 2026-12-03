# Wesco 致股东的信

查理·芒格在韦斯科金融公司 1997 至 2009 财年年报中发表的 13 封股东信。每封均附简体中文全文、英文阅读版和英文原版 PDF。目录按财年排序，同时列出信末的实际落款日期。

[官方文档目录](https://www.berkshirehathaway.com/wesco/WescoHome.html)

## 阅读

下载或克隆仓库后，直接用浏览器打开 `index.html`。站点资源均随仓库提供，离线可用。在右上角切换「简中 / EN」，在信件页选择年份、跳转章节或打开英文 PDF。中文为本项目所译，历史网址、财务数据和叙述时点均按原信保留。

## 文件

- `letters/` 存放可编辑的中英文 Markdown，一年两份。
- `originals/` 存放从伯克希尔·哈撒韦官网下载的 PDF。
- `read/` 存放 13 个双语信件页面。

修改 Markdown 后，在已安装 Python 3 和 Pandoc 的环境中运行 `python3 build.py`，即可重新生成静态网页。
