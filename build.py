"""将中英 Markdown 编排为可离线打开的静态阅读站。依赖 Pandoc。"""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
YEARS = range(2009, 1996, -1)
SOURCE = 'https://www.berkshirehathaway.com/wesco/WescoHome.html'


def bilingual(zh, en):
    return f'<span data-l="zh">{zh}</span><span data-l="en" lang="en">{en}</span>'


def shell(title, body, prefix=''):
    brand = bilingual('金融文库', 'Financial Archive')
    source = bilingual('官方网站', 'Official archive')
    return f'''<!doctype html>
<html lang="zh-CN" data-lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><link rel="stylesheet" href="{prefix}assets/style.css">
<script src="{prefix}assets/language.js"></script></head><body>
<header><div class="bar"><a href="{prefix}index.html" class="brand"><i aria-hidden="true">W</i>Wesco <small>{brand}</small></a>
<nav><a class="source" href="{SOURCE}">{source} ↗</a><div class="switch">
<button type="button" data-switch="zh" lang="zh-CN">简中</button><button type="button" data-switch="en" lang="en">EN</button></div></nav></div></header>
{body}<footer><a href="{SOURCE}">Wesco Financial Corporation ↗</a><span>1997 — 2009</span></footer>
<script src="{prefix}assets/reader.js"></script></body></html>'''


def metadata(year):
    source = (ROOT / f'letters/{year}.zh.md').read_text()
    date = re.search(r'(\d{4}) 年 (\d+) 月 (\d+) 日\s*$', source).groups()
    issued = '-'.join([date[0], date[1].zfill(2), date[2].zfill(2)])
    pages = [9, 9, 7, 7, 8, 9, 8, 8, 8, 8, 7, 8, 7][year-1997]
    return issued, pages


def article(year, lang):
    path = ROOT / f'letters/{year}.{lang}.md'
    fragment = subprocess.check_output(
        ['pandoc', '-f', 'gfm', '-t', 'html5', '--wrap=none', str(path)], text=True)
    parts = re.split(r'<h2[^>]*>(.*?)</h2>', fragment, flags=re.S)
    headings = [bilingual('业绩概览', 'Overview')] + parts[1::2]
    chunks = [parts[0]] + parts[2::2]
    toc, content = [], []
    for n, (heading, chunk) in enumerate(zip(headings, chunks)):
        anchor = f'{lang}-s{n}'
        toc.append(f'<a href="#{anchor}">{heading}</a>')
        chunk = chunk.replace('<table', '<div class="table-scroll" tabindex="0"><table').replace('</table>', '</table></div>')
        caption = f'<h2>{heading}</h2>' if n else ''
        content.append(f'<section id="{anchor}" data-section="{n}">{caption}{chunk}</section>')
    return ''.join(toc), ''.join(content)


def home():
    rows = []
    for y in YEARS:
        issued, pages = metadata(y)
        rows.append(f'<li><a class="archive-row" href="read/{y}.html"><b>{y}</b><span class="doc">{bilingual("致股东信","Letter to shareholders")}</span><time>{issued}</time><span class="count">{pages} {bilingual("页","pp.")}</span><span class="arrow">↗</span></a></li>')
    cover = '<div class="facsimile" aria-hidden="true"><div class="paper"><img src="assets/2009-cover.jpg" alt=""></div></div>'
    body = f'''<main class="home"><section class="hero"><div class="intro"><div class="kicker">WESCO FINANCIAL CORPORATION</div>
<h1>{bilingual("致股东的信","Letters to<br>Shareholders")}</h1>
<p>{bilingual("查理·芒格写给韦斯科金融股东的 13 封信，选自 1997 至 2009 财年年报。","Thirteen letters from Charles T. Munger to Wesco Financial shareholders, collected from the 1997–2009 annual reports.")}</p>
<a class="primary" href="read/2009.html">{bilingual("阅读 2009 年股东信","Read the 2009 letter")} <span>→</span></a></div>{cover}</section>
<section class="catalog" id="catalog"><div class="catalog-title"><h2>{bilingual("信件目录","The collection")}</h2><span>1997 — 2009</span></div>
<div class="archive-row columns"><span>{bilingual("财年","Fiscal year")}</span><span>{bilingual("文档","Document")}</span><span>{bilingual("落款日期","Date signed")}</span><span class="count">PDF</span><span></span></div><ul>{''.join(rows)}</ul></section></main>'''
    (ROOT / 'index.html').write_text(shell('Wesco · 致股东的信', body))


def reader(y):
    issued, pages = metadata(y)
    toc, prose = [], []
    for lang in ('zh', 'en'):
        links, text = article(y, lang)
        toc.append(f'<div data-l="{lang}">{links}</div>')
        prose.append(f'<article lang="{"zh-CN" if lang=="zh" else "en"}" data-l="{lang}">{text}</article>')
    options = ''.join(f'<option value="{year}" {"selected" if year==y else ""}>{year}</option>' for year in YEARS)
    older = f'<a href="{y-1}.html">← {y-1}</a>' if y > 1997 else ''
    newer = f'<a href="{y+1}.html">{y+1} →</a>' if y < 2009 else ''
    heading = bilingual(f'{y} 年致股东信', f'{y} Letter to Shareholders')
    body = f'''<main class="reading"><aside><div class="side-inner"><a class="back" href="../index.html#catalog">← {bilingual("信件目录","All letters")}</a>
<label>{bilingual("选择财年","Fiscal year")} <select id="year">{options}</select></label>
<details class="sections" open><summary>{bilingual("本信目录","In this letter")}</summary>{''.join(toc)}</details></div></aside>
<div class="document"><div class="doc-head"><div class="kicker">WESCO FINANCIAL CORPORATION</div><h1>{heading}</h1>
<div class="byline">{bilingual("查理·芒格","Charles T. Munger")} <span>·</span> {issued}
<a href="../originals/cm{y}.pdf">{bilingual("英文原件","Original PDF")} ↗</a></div></div>
{''.join(prose)}<div class="pager">{older}<a href="../index.html#catalog">{bilingual("返回目录","All letters")}</a>{newer}</div></div></main>'''
    (ROOT / f'read/{y}.html').write_text(shell(f'{y} · Wesco', body, '../'))


if __name__ == '__main__':
    (ROOT / 'read').mkdir(exist_ok=True)
    home()
    for year in YEARS:
        reader(year)
