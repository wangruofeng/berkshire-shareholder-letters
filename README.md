# 伯克希尔·哈撒韦股东信档案

[在线阅读](https://wangruofeng.github.io/berkshire-shareholder-letters/)

按发行公司、作者和财年整理股东信。直接打开 `index.html` 即可离线浏览。每个年度都提供简体中文全文、英文阅读版和官方英文原件。

| 发行公司 | 财年 | 收录范围 |
| --- | --- | --- |
| 伯克希尔·哈撒韦 | 1977–2024 | 沃伦·巴菲特的 48 封年度信。2014 年原件同时收录查理·芒格的五十周年附文。 |
| 伯克希尔·哈撒韦 | 2025 | 格雷格·阿贝尔的首封年度信。 |
| 韦斯科金融 | 1997–2009 | 查理·芒格写给韦斯科股东的 13 封信。 |

年度取自年报所属财年，目录同时列出信末落款日期。2007 财年伯克希尔原信的落款精确到月。

## 伯克希尔资料

- [A 类股与 B 类股](guides/shares.html)比较经济权益、表决权和转换规则，并说明早期股东信的拆股口径。
- [巴菲特与芒格书目](guides/books.html)注明书信、演讲的作者和选编者，附出版社或原信出处。
- [公司沿革](guides/history.html)从两家纺织前身讲到保险、铁路和管理层交接，链接到相应年度的股东信。
- [《股东手册》导读](guides/owners-manual.html)按原编号梳理 1983 年股东信的 13 条经营原则，结合 1996 年版手册解读每股价值、企业所有权和留存收益。
- [韦斯科并购始末](guides/wesco-merger.html)对照交易协议、每股对价与交割公告。
- [巴菲特与芒格对读](guides/buffett-and-munger.html)以喜诗糖果为例，联读两人的五十周年回顾与巴菲特写芒格的悼文。

资料均可切换中英文。双语源稿位于 `guides/`，由 `build.py` 生成阅读页。

## 读懂股东信

[专题目录](reading-notes/index.html)按三个财年重算原信中的案例。每篇附中英文切换、站内章节直达链接和伯克希尔官网原文。

- [1983 · 喜诗糖果的经济商誉](reading-notes/economic-goodwill.html)
- [1986 · Scott Fetzer 的所有者收益](reading-notes/owner-earnings.html)
- [1993 · 少数股权投资的穿透收益](reading-notes/look-through-earnings.html)

## 阅读与来源

首页可以按公司或作者进入。同一财年的两家公司各有独立页面。阅读页提供语言切换、年份选择、章节目录、离线原件和官网来源。旧版 `read/1997.html` 至 `read/2009.html` 链接仍可进入相应的韦斯科信件。

- 官方索引：[巴菲特年度信](https://www.berkshirehathaway.com/letters/letters.html)、[阿贝尔年度信](https://www.berkshirehathaway.com/letters/gealetters.html)、[芒格致韦斯科股东信](https://www.berkshirehathaway.com/wesco/WescoHome.html)。
- 伯克希尔 1977–2024 年中英文阅读稿以 [gptwang/WarrenBuffett 的固定版本](https://github.com/gptwang/WarrenBuffett/tree/4ccc5e7e84e82c1314673e1bdbaae2639a2ecd75) 为底本。该项目使用 DeepSeek 翻译。底本许可随附于 `collections/berkshire/LICENSE-WarrenBuffett.txt`。官方原件保留其原有权利声明。
- 伯克希尔 2025 年和韦斯科系列的简体中文由本项目按原件翻译。本站译文均为非官方译文，查阅财务数字时可对照同页原件。

## 目录结构

```text
collections/
  archive.json                 # 发行公司、作者及其官方索引
  berkshire/
    catalog.json               # 财年、署名、附文作者、落款日期、官方地址
    letters/<财年>/
      en.md                    # 英文阅读稿
      zh.md                    # 简体中文阅读稿
      original.pdf 或 original.html
  wesco/                       # 与伯克希尔系列使用相同结构
authors/<作者>.html             # 跨系列作者目录
read/<系列>/index.html          # 系列目录
read/<系列>/<财年>.html         # 年度双语阅读页
index.html                     # 网站首页
assets/                        # 共享样式、语言切换和页面资源
build.py                       # 静态页面生成器
```

增加年度时，将原件和双语阅读稿放进对应年度目录，在该系列的 `catalog.json` 中登记来源和署名。增加发行公司或作者时更新 `collections/archive.json`。安装 Python 3 和 Pandoc 后，在项目根目录运行 `python3 build.py` 即可重新生成网站。

## 免责声明

本站由读者独立维护，供历史研究与阅读参考。股东信中的观点仅代表作者撰写时的看法，不构成投资建议。中文译文为非官方译文，措辞与财务数字请以各篇链接的官方英文原件为准。[阅读完整免责声明](disclaimer.html)

## 发布与许可

GitHub Pages 从 `main` 分支根目录发布静态页面。修改内容、模板或 `assets/style.css` 后，运行 `python3 build.py`，将生成的 HTML 与源文件一并推送即可更新网站。构建时会根据 CSS 文件内容自动生成样式版本号。

网站生成器、界面脚本和样式采用 [MIT 许可证](LICENSE)。股东信原件、译文、照片和封面保留各自的权利与来源说明。历史中英文底稿的许可见[随附文件](collections/berkshire/LICENSE-WarrenBuffett.txt)，思源宋体的网页子集按 [SIL Open Font License 1.1](assets/fonts/OFL.txt) 提供。

## 维护者

[@oneruofeng](https://x.com/oneruofeng)
