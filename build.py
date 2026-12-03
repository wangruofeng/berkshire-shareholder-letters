"""根据发行公司、财年与署名生成离线双语档案。需 Python 3 和 Pandoc。"""
from hashlib import sha256
from html import escape
from pathlib import Path
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parent
STYLE_VERSION = sha256((ROOT / 'assets' / 'style.css').read_bytes()).hexdigest()[:12]
DATA = ROOT / 'collections'
ARCHIVE = json.loads((DATA / 'archive.json').read_text())
AUTHORS = ARCHIVE['authors']
PORTRAITS = json.loads((ROOT/'assets/portraits/credits.json').read_text())
SERIES = ARCHIVE['collections']
ROWS = {key: sorted(json.loads((DATA / key / 'catalog.json').read_text()),
                    key=lambda row: row['year'], reverse=True) for key in SERIES}
SITE = ('伯克希尔·哈撒韦股东信档案', 'Berkshire Hathaway Shareholder Letters')


GUIDES = {
    'shares': ('A 类股与 B 类股', 'Class A and Class B shares'),
    'books': ('巴菲特与芒格书目', 'Buffett and Munger in print'),
    'history': ('公司沿革', 'Company history'),
    'owners-manual': ('《股东手册》导读', 'Reading the Owner’s Manual'),
    'wesco-merger': ('韦斯科并购始末', 'The Wesco merger'),
    'buffett-and-munger': ('巴菲特与芒格对读', 'Reading Buffett and Munger together'),
}


READING_NOTES_TITLE = ('读懂股东信', 'Reading the shareholder letters')
READING_NOTES = {
    'economic-goodwill': (1983, ('喜诗糖果的经济商誉', 'Economic goodwill at See’s Candies')),
    'owner-earnings': (1986, ('Scott Fetzer 的所有者收益', 'Owner earnings at Scott Fetzer')),
    'look-through-earnings': (1993, ('少数股权投资的穿透收益', 'Look-through earnings from minority holdings')),
}


def bi(zh, en):
    return f'<span data-l="zh">{escape(zh)}</span><span data-l="en" lang="en">{escape(en)}</span>'


def validate_catalogs():
    for key, rows in ROWS.items():
        years = [row['year'] for row in rows]
        if not years or len(set(years)) != len(years):
            raise ValueError(f'{key}: empty collection or duplicate fiscal year')
        for row in rows:
            folder = DATA/key/'letters'/str(row['year'])
            for filename in ('en.md', 'zh.md', row['original']):
                if not (folder/filename).is_file() or not (folder/filename).stat().st_size:
                    raise ValueError(f'Missing letter file: {folder/filename}')
            for person in row['authors'] + row.get('contributors', []):
                if person not in AUTHORS:
                    raise ValueError(f'Unknown author in {folder}: {person}')


def save(path, content):
    dest = ROOT / path
    dest.parent.mkdir(exist_ok=True, parents=True)
    dest.write_text(content, encoding='utf-8')


def shell(titles, body, prefix=''):
    zh, en = map(escape, titles)
    return f'''<!doctype html><html lang="zh-CN" data-lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="{prefix}favicon.ico" type="image/x-icon">
<title data-zh="{zh}" data-en="{en}">{zh}</title><link rel="stylesheet" href="{prefix}assets/style.css?v={STYLE_VERSION}">
<script src="{prefix}assets/language.js"></script></head><body>
<header><div class="bar"><a href="{prefix}index.html" class="brand"><i aria-hidden="true">B</i>Berkshire <small>{bi('股东信档案','Letter Archive')}</small></a>
<nav><a class="source" href="{prefix}index.html#authors">{bi('按作者浏览','Authors')}</a>
<button type="button" class="language-toggle"><span data-l="zh" lang="en">EN</span><span data-l="en" lang="zh-CN">简中</span></button>
<a class="repo-link" href="https://github.com/wangruofeng/berkshire-shareholder-letters" aria-label="GitHub"><img src="{prefix}assets/github.svg" width="18" height="18" alt=""></a>
<a class="x-link" href="https://x.com/oneruofeng" aria-label="X @oneruofeng"><img src="{prefix}assets/x.svg" width="18" height="18" alt=""></a></nav></div></header>
{body}<footer><a href="{prefix}index.html">{bi(*SITE)}</a><a href="{prefix}disclaimer.html">{bi("免责声明", "Disclaimer")}</a>
<a href="https://www.berkshirehathaway.com/">{bi('伯克希尔官网','Official website')}</a></footer>
<script src="{prefix}assets/reader.js?v=2"></script></body></html>'''


def author_links(row, prefix):
    return ' · '.join(f'<a href="{prefix}authors/{key}.html">{bi(*AUTHORS[key])}</a>' for key in row['authors'])


def year_span(rows):
    years = [r['year'] for r in rows]
    return f'{min(years)} — {max(years)}' if min(years) != max(years) else str(years[0])


def section_title(label, meta):
    return f'<div class="catalog-title"><h2>{label}</h2><span>{meta}</span></div>'


def listings(entries, prefix, by_author=False):
    rows = []
    for key, r in sorted(entries, key=lambda v: v[1]['year'], reverse=True):
        y = r['year']
        detail = bi(*SERIES[key]['name']) if by_author else ' · '.join(bi(*AUTHORS[a]) for a in r['authors'])
        for person in r.get('contributors', []):
            zh, en = AUTHORS[person]
            detail += '<small>' + bi(f'含{zh}附文', f'Includes an essay by {en}') + '</small>'
        rows.append(f'<li><a class="archive-row" href="{prefix}read/{key}/{y}.html"><b>{y}</b><span>{detail}</span><time>{r["date"]}</time></a></li>')
    label = bi('发行公司','Issuer') if by_author else bi('署名','Author')
    return f'<div class="archive-row columns"><span>{bi("财年","Fiscal year")}</span><span>{label}</span><span>{bi("落款日期","Date signed")}</span></div><ul>{"".join(rows)}</ul>'


def bilingual_articles(folder, key):
    texts = []
    for lang, locale in [('zh', 'zh-CN'), ('en', 'en')]:
        source = ROOT/folder/f'{key}.{lang}.md'
        fragment = subprocess.check_output(['pandoc', '-f', 'gfm', '-t', 'html5',
            '--id-prefix', lang+'-', str(source)], text=True)
        texts.append(f'<article data-l="{lang}" lang="{locale}">{fragment}</article>')
    return ''.join(texts)


def author_portrait(author):
    photo = PORTRAITS.get(author)
    if not photo:
        return ''
    return f'''<figure class="author-portrait">
<img src="../assets/portraits/{author}.jpg" width="{photo['width']}" height="{photo['height']}" aria-labelledby="author-name" alt="{escape(AUTHORS[author][1])}">
<figcaption><a href="{photo['source']}">{bi(*photo['credit'])}</a> · <a href="{photo['license_url']}">{bi(*photo['terms'])}</a>
<br>{bi('维基共享资源', 'Wikimedia Commons')}</figcaption></figure>'''


def indexes():
    cards = []
    for key, info in SERIES.items():
        rs = ROWS[key]
        count = bi(f'{len(rs)} 个年度', f'{len(rs)} years')
        cards.append(f'<a class="collection-card" href="read/{key}/index.html"><span>{year_span(rs)}</span><h3>{bi(*info["name"])}</h3><div>{count}</div></a>')
        sources = ' · '.join(f'<a href="{url}">{bi(*AUTHORS[a])}</a>' for a, url in info['sources'])
        body = f'''<main class="home catalog-page"><a class="back" href="../../index.html">{bi('全部系列','All collections')}</a>
<div class="kicker">{escape(info['issuer'].upper())}</div>{section_title(bi(*info['name']), year_span(rs))}
<p class="source-links">{bi('官网目录','Official indexes')}　{sources}</p>{listings([(key,r) for r in rs],'../../')}</main>'''
        save(f'read/{key}/index.html',shell(info['name'],body,'../../'))
    people = []
    for a, names in AUTHORS.items():
        matches = [(k,r) for k,rs in ROWS.items() for r in rs if a in r['authors']+r.get('contributors',[])]
        people.append(f'<a href="authors/{a}.html">{bi(*names)}</a>')
        heading = section_title(bi(*names), year_span([r for _, r in matches]))
        if any((ROOT/'authors'/f'{a}.{lang}.md').is_file() for lang in ('zh', 'en')):
            heading = (f'<div class="document guide author-profile"><div class="doc-head"><h1 id="author-name">{bi(*names)}</h1></div>'
                       f'{author_portrait(a)}{bilingual_articles("authors", a)}</div>'
                       + section_title(bi('收录的股东信', 'Letters in the archive'), year_span([r for _, r in matches])))
        body = f'''<main class="home catalog-page"><a class="back" href="../index.html#authors">{bi('作者目录','Authors')}</a>
{heading}{listings(matches,'../',True)}</main>'''
        save(f'authors/{a}.html',shell(names,body,'../'))
    guides = ''.join(f'<a href="guides/{key}.html">{bi(*title)}</a>' for key, title in GUIDES.items())
    latest = ROWS['berkshire'][0]['year']
    body = f'''<main class="home"><section class="hero"><div class="intro"><div class="kicker">BERKSHIRE HATHAWAY</div>
<h1>{bi('股东信档案','Shareholder Letters')}</h1><p>{bi('按发行公司、作者和财年查阅股东信，切换简体中文与英文阅读。','Browse letters by company, author and fiscal year in Chinese and English.')}</p>
<a class="primary" href="read/berkshire/{latest}.html">{bi(f'读 {latest} 年伯克希尔股东信',f'Read the {latest} Berkshire letter')}</a></div>
<div class="facsimile" aria-hidden="true"><div class="paper"><img src="assets/berkshire-cover.jpg" alt=""></div></div></section>
<section class="catalog" id="catalog">{section_title(bi('按发行公司浏览','Collections'),bi(f'{sum(map(len,ROWS.values()))} 封',f'{sum(map(len,ROWS.values()))} letters'))}
<div class="collection-grid">{"".join(cards)}</div></section><section id="authors">{section_title(bi('按作者浏览','Authors'),'')}
<div class="author-links">{"".join(people)}</div></section>
<section id="guides">{section_title(bi("伯克希尔资料", "Berkshire reference"), "")}<div class="author-links">{guides}<a href="reading-notes/index.html">{bi(*READING_NOTES_TITLE)}</a></div></section></main>'''
    save('index.html',shell(SITE,body))


def reading_notes_index():
    cards = ''.join(
        f'<a class="collection-card" href="{key}.html"><span>{year}</span><h3>{bi(*title)}</h3></a>'
        for key, (year, title) in READING_NOTES.items())
    body = f'''<main class="home catalog-page"><a class="back" href="../index.html#guides">{bi('伯克希尔资料','Berkshire reference')}</a>
<div class="doc-head"><h1>{bi(*READING_NOTES_TITLE)}</h1></div><div class="collection-grid">{cards}</div></main>'''
    save('reading-notes/index.html', shell(READING_NOTES_TITLE, body, '../'))


def reference_pages(folder, pages, back_url, back_title):
    for key, title in pages.items():
        body = f'''<main class="home catalog-page guide"><a class="back" href="{back_url}">{bi(*back_title)}</a>
<div class="document"><div class="doc-head"><h1>{bi(*title)}</h1></div>{bilingual_articles(folder, key)}</div></main>'''
        save(f'{folder}/{key}.html', shell(title, body, '../'))


def disclaimer():
    title = ('免责声明', 'Disclaimer')
    paragraphs = [
        ('本站由读者独立维护，与伯克希尔·哈撒韦及韦斯科金融无隶属关系。股东信反映作者在撰写当时的观点，供历史研究与阅读参考，不构成投资建议。',
         'Readers maintain this archive independently of Berkshire Hathaway and Wesco Financial. The letters reflect their authors’ views at the time of writing. They are provided for historical research and do not constitute investment advice.'),
        ('中文译文仅供对照阅读。如对措辞、金额或财年有疑问，请以各信件页面链接的官方英文原件为准。',
         'The Chinese translations are unofficial. For exact wording, figures and fiscal years, consult the official English original linked on each letter’s page.'),
        ('网站生成器、界面脚本和样式采用 MIT 许可证。股东信原件、译文、图片和字体各有权利归属，使用时请查阅相应的来源和许可说明。',
         'The site generator, interface scripts and styles are licensed under MIT. The letters, translations, images and fonts have their own rights holders. Consult their source and license notices before reuse.'),
    ]
    prose = ''.join(f'<p>{bi(*pair)}</p>' for pair in paragraphs)
    body = f'''<main class="home catalog-page"><div class="document"><div class="doc-head"><h1>{bi(*title)}</h1></div>
<article>{prose}<p class="source-links"><a href="LICENSE">{bi("查看 MIT 许可证", "Read the MIT License")}</a></p></article></div></main>'''
    save('disclaimer.html', shell(title, body))


def article(folder, lang, base):
    fragment = subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none',
        '--id-prefix',lang+'-',str(folder/f'{lang}.md')],text=True)
    # Resolve manuscript-relative images and links against the annual source folder.
    fragment = re.sub(r'((?:src|href)=")(?![a-z]+:|/|#)([^"]+)', lambda m: m[1]+base+m[2], fragment, flags=re.I)
    headings = list(re.finditer(r'<h[1-6]([^>]*)>(.*?)</h[1-6]>',fragment,re.S))
    chunks = [fragment[:headings[0].start()] if headings else fragment]
    captions = [('',bi('信件开头','Opening'))]
    for i, h in enumerate(headings):
        captions.append((h[1],h[2]))
        chunks.append(fragment[h.end():headings[i+1].start() if i+1<len(headings) else None])
    toc, content = [], []
    for n, (chunk,(attrs,caption)) in enumerate(zip(chunks,captions)):
        if not n and not chunk.strip(): continue
        anchor = f'{lang}-s{n}'
        # Strip markup in heading links so footnote links cannot nest inside TOC anchors.
        label = re.sub('<[^>]+>','',caption) if n else caption
        toc.append(f'<a href="#{anchor}">{label}</a>')
        h = f'<h2{attrs}>{caption}</h2>' if n else ''
        chunk = chunk.replace('<table','<div class="table-scroll" tabindex="0"><table').replace('</table>','</table></div>')
        content.append(f'<section id="{anchor}" data-section="{n}">{h}{chunk}</section>')
    return ''.join(toc), ''.join(content)


def reader(key, row, idx):
    y = row['year']
    folder = DATA/key/'letters'/str(y)
    base = f'../../collections/{key}/letters/{y}/'
    toc, texts = [], []
    for lang in ('zh','en'):
        links, prose = article(folder,lang,base)
        toc.append(f'<div data-l="{lang}">{links}</div>')
        texts.append(f'<article data-l="{lang}" lang="{"zh-CN" if lang=="zh" else "en"}">{prose}</article>')
    rs = ROWS[key]
    options = ''.join(f'<option value="{r["year"]}" {"selected" if r==row else ""}>{r["year"]}</option>' for r in rs)
    titles = (f'{y} 年致股东信 · {SERIES[key]["name"][0]}',f'{y} Letter · {SERIES[key]["name"][1]}')
    older = f'<a href="{rs[idx+1]["year"]}.html">{bi("上一财年","Earlier")} {rs[idx+1]["year"]}</a>' if idx+1<len(rs) else ''
    newer = f'<a href="{rs[idx-1]["year"]}.html">{bi("下一财年","Later")} {rs[idx-1]["year"]}</a>' if idx else ''
    fmt = Path(row['original']).suffix.upper()[1:]
    credit = f'<a href="{row["source"]}">{bi("官网原文","Official source")}</a>'
    if row.get('translation_source'):
        credit += f' · <a href="{row["translation_source"]}">{bi("译文底本","Translation source")}</a>'
    aligned = str(row.get('aligned_sections', SERIES[key].get('aligned_sections',False))).lower()
    contribution = ' · '.join(bi('附文作者：'+AUTHORS[p][0], 'Additional essay by '+AUTHORS[p][1])
                              for p in row.get('contributors', []))
    body=f'''<main class="reading" data-aligned="{aligned}"><aside><div class="side-inner"><a class="back" href="index.html">{bi(*SERIES[key]['name'])}</a>
<label>{bi('选择财年','Fiscal year')} <select id="year">{options}</select></label>
<details class="sections" open><summary>{bi('本信目录','In this letter')}</summary>{''.join(toc)}</details></div></aside>
<div class="document"><div class="doc-head"><div class="kicker">{escape(SERIES[key]['issuer'].upper())}</div><h1>{bi(f'{y} 年致股东信',f'{y} Letter to Shareholders')}</h1>
<div class="byline">{author_links(row,'../../')} · {row['date']} <a class="original" href="{base}{row['original']}">{bi('英文原件','Original')} ({fmt})</a></div>{contribution}</div>
{''.join(texts)}<p class="source-links">{credit}</p><div class="pager">{older}<a href="index.html">{bi('系列目录','Collection')}</a>{newer}</div></div></main>'''
    save(f'read/{key}/{y}.html',shell(titles,body,'../../'))
    if key=='wesco':
        save(f'read/{y}.html',f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><link rel="icon" href="../favicon.ico" type="image/x-icon"><title>{titles[0]}</title>
<script>location.replace("wesco/{y}.html"+location.search+location.hash)</script><a href="wesco/{y}.html">韦斯科 {y} · Wesco Financial</a></html>''')


if __name__=='__main__':
    validate_catalogs()
    indexes()
    reading_notes_index()
    reference_pages('guides', GUIDES, '../index.html#guides', ('伯克希尔资料', 'Berkshire reference'))
    reference_pages('reading-notes', {k: title for k, (_, title) in READING_NOTES.items()}, 'index.html', READING_NOTES_TITLE)
    disclaimer()
    for series, rows in ROWS.items():
        for i, row in enumerate(rows):
            reader(series,row,i)
