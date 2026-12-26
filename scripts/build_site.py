#!/usr/bin/env python3
"""Build the lab's static pages. The original personal site is never written."""

from html import escape
from hashlib import sha256
from datetime import date, datetime
import json
import re
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
LAB = json.loads((ROOT / "site-data/lab.json").read_text(encoding="utf-8"))
EVENTS = json.loads((ROOT / "site-data/events.json").read_text(encoding="utf-8"))
PUBLICATIONS = json.loads((ROOT / "site-data/publications.json").read_text(encoding="utf-8"))
PUBLICATION_SOURCES = json.loads((ROOT / "site-data/publications-sources.json").read_text(encoding="utf-8"))
STUDENTS = json.loads((ROOT / "site-data/students.json").read_text(encoding="utf-8"))
ZH_NAMES = {student["name"]: student["name_zh"] for student in STUDENTS if student.get("name_zh")}
NAVIGATION = [("Home", ""), ("Events", "events"), ("Team", "team"), ("Publications", "publications"), ("Paper Reading", "paper-reading"), ("Contact us", "opportunities")]
ZH_NAV = {"": "首页", "events": "实验室动态", "team": "团队成员", "publications": "论文成果",
          "paper-reading": "文献分享", "opportunities": "联系我们"}
ZH_TERMS = json.loads((ROOT / "site-data/terms.zh.json").read_text(encoding="utf-8"))
BUILD_YEAR = date.today().year
VERSION_SOURCES = (
    "scripts/build_site.py",
    "site-data/lab.json",
    "site-data/events.json",
    "site-data/terms.zh.json",
    *(f"site-data/events/{event['slug']}.zh.html" for event in EVENTS),
    *(f"site-data/events/{event['slug']}.html" for event in EVENTS),
    "site-data/publications.json",
    "site-data/publications-sources.json",
    "site-data/students.json",
    "assets/lab/lab.css",
    "assets/lab/site.js",
    "assets/lab/vendor/yale-lumen.css",
    "assets/lab/vendor/yale-team.css",
    "assets/lab/vendor/yale-publications.css",
) + tuple(sorted({
    student.get("photo") or "assets/lab/student-placeholder.png" for student in STUDENTS
}))
SITE_VERSION = sha256(
    str(BUILD_YEAR).encode() + b"\0" + b"\0".join((ROOT / path).read_bytes() for path in VERSION_SOURCES)
).hexdigest()[:12]


def e(value):
    return escape(str(value), quote=True)


def asset_url(path, prefix):
    version = sha256((ROOT / path).read_bytes()).hexdigest()[:12]
    return f"{prefix}{path}?v={version}"


def page_url(path, prefix):
    # GitHub Pages caches HTML for ten minutes; use one cache key per build on every lab page.
    return f'{prefix}{path + "/" if path else ""}?v={SITE_VERSION}'


def page(title, route, content, description, zh):
    active = route.split("/")[0]
    nav_prefix = "../" * len(Path(route).parts) or "./"
    prefix = "../" * (len(Path(route).parts) + int(zh)) or "./"
    lang, alternate = ("zh-CN", "en") if zh else ("en", "zh-CN")
    switch_url = page_url(route, prefix if zh else prefix + "zh/")
    switch_label = "en" if zh else "zh"
    switch_name = "en (Switch to English)" if zh else "zh（切换到中文）"
    address = ('中国杭州 · <a href="https://www.zju.edu.cn/">浙江大学</a>玉泉校区' if zh else
               'Address: Yuquan Campus, <a href="https://www.zju.edu.cn/english/">Zhejiang University</a> | Hangzhou, China')
    page_styles = ''
    if active == "team":
        page_styles = f'''  <link rel="stylesheet" href="{prefix}assets/lab/vendor/fontawesome/css/all.min.css">
  <link rel="stylesheet" href="{asset_url('assets/lab/vendor/yale-team.css', prefix)}">
'''
    elif active == "publications":
        page_styles = f'''  <link rel="stylesheet" href="{asset_url('assets/lab/vendor/yale-publications.css', prefix)}">
'''
    destination = LAB["location"] + ", Hangzhou, China"
    map_url = "https://www.google.com/maps/search/?" + urlencode({"api": 1, "query": destination})
    directions_url = "https://www.google.com/maps/dir/?" + urlencode({"api": 1, "destination": destination})
    links = []
    for label, path in NAVIGATION:
        current = ' class="active"' if path == active else ""
        aria = ' aria-current="page"' if path == active else ""
        links.append(f'<li{current}><a href="{page_url(path, nav_prefix)}"{aria}>{ZH_NAV[path] if zh else label}</a></li>')
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{e(description)}">
  <meta name="bbic-site-version" content="{SITE_VERSION}">
  <link rel="alternate" hreflang="{alternate}" href="{switch_url}">
  <title>{e(LAB['name'])} — {e(title)}</title>
  <link rel="icon" type="image/x-icon" href="{prefix}assets/lab/favicon.ico">
  <link rel="icon" type="image/png" sizes="16x16" href="{prefix}assets/lab/favicon-16x16.png">
  <link rel="icon" type="image/png" sizes="32x32" href="{prefix}assets/lab/favicon-32x32.png">
  <link rel="stylesheet" href="{prefix}assets/lab/vendor/yale-lumen.css">
  <link rel="stylesheet" href="{asset_url('assets/lab/lab.css', prefix)}">
{page_styles}  <script src="{asset_url('assets/lab/site.js', prefix)}" defer></script>
</head>
<body class="lab-site">
  <a class="skip-link" href="#main">{"跳至正文" if zh else "Skip to content"}</a>
  <header>
    <nav class="navbar navbar-default navbar-fixed-top" aria-label="{'主导航' if zh else 'Main navigation'}">
      <div class="container-fluid">
        <a class="language-switch" href="{switch_url}" hreflang="{alternate}" lang="{alternate}" aria-label="{switch_name}" title="{switch_name}">{switch_label}</a>
        <div class="navbar-header">
          <button class="navbar-toggle collapsed" type="button" aria-controls="lab-navigation" aria-expanded="false" aria-label="{'切换导航菜单' if zh else 'Toggle navigation'}" data-nav-toggle>
            <span class="icon-bar"></span><span class="icon-bar"></span><span class="icon-bar"></span>
          </button>
          <a class="navbar-brand" href="{page_url('', nav_prefix)}">
            <img class="lab-logo" src="{prefix}assets/lab/bbic-logo.png" width="1375" height="809" alt="">
            <span>{e(LAB['nav_name'])}</span>
          </a>
        </div>
        <div class="collapse navbar-collapse" id="lab-navigation">
          <ul class="nav navbar-nav navbar-right">
            {''.join(links)}
          </ul>
        </div>
      </div>
    </nav>
  </header>
  <main class="container-fluid lab-main" id="main">
{content}
  </main>
  <footer class="lab-footer">
    <div class="container-fluid">
      <p>© {BUILD_YEAR} {e(LAB['name'])}.</p>
      <p>{address}
        (<a href="{e(map_url)}" target="_blank" rel="noopener noreferrer">{"地图" if zh else "Maps"}</a>,
        <a href="{e(directions_url)}" target="_blank" rel="noopener noreferrer">{"路线" if zh else "Directions"}</a>)<br>
        {"邮箱" if zh else "Contact"}: <a href="mailto:{e(LAB['email'])}">{e(LAB['email'])}</a></p>
      <p class="design-credit">{"网站设计参考" if zh else "Website design references GitHub academic homepage projects:"}
        <a href="https://github.com/yale-nlp/yale-nlp.github.io">Yale NLP Lab</a></p>
    </div>
  </footer>
</body>
</html>
'''


def home(zh):
    base = "../" if zh else ""
    areas = "".join(f"<li>{e(ZH_TERMS.get(area, area) if zh else area)}</li>" for area in LAB["research_areas"])
    highlight = LAB["research_highlight"]
    news_by_month = {}
    for item in LAB["news"]:
        text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", e(item.get("text_zh", item["text"]) if zh else item["text"]))
        link = f' <a href="{e(item["link"])}">[{e(item.get("link_label_zh", item["link_label"]) if zh else item["link_label"])}]</a>' if item.get("link") else ''
        month = item["date"]
        if zh:
            dt = datetime.strptime(month, "%b %Y")
            month = f"{dt.year}年{dt.month}月"
        news_by_month.setdefault(month, []).append(f'<li>{text}{link}</li>')
    news = [f'''          <div class="news-entry">
            <dt>{e(month)}</dt>
            <dd><ul>{''.join(entries)}</ul></dd>
          </div>''' for month, entries in news_by_month.items()]
    news_html = "\n".join(news)
    if zh:
        introduction = f'''        <p>实验室隶属于<a href="https://www.zju.edu.cn/">浙江大学</a><a href="http://www.bbmi.zju.edu.cn/">脑与脑机融合前沿科学中心</a>，由<a href="../yuqi/">祁玉</a>研究员负责。</p>
        <p>主要研究方向</p>
        <ul class="research-areas">{areas}</ul>
        <p class="home-recruitment">欢迎对这些方向感兴趣的同学和研究人员<a href="{page_url('opportunities', './')}">与我们联系</a>，了解招生与合作机会。</p>'''
        feature = f'''我们关于手写运动神经编码的研究登上了 <a href="{e(highlight['publication_url'])}"><em>Nature Human Behaviour</em> 2025 年 6 月刊封面</a>。'''
    else:
        introduction = f'''        <p>We are a research group at the
          <a href="http://www.bbmi.zju.edu.cn/">Center for Brain and Brain-Machine Integration Frontiers</a>,
          <a href="https://www.zju.edu.cn/english/">Zhejiang University</a>,
          under the supervision of <a href="yuqi/">Yu Qi (祁玉)</a>.</p>
        <p>Our current research interests include:</p>
        <ul class="research-areas">{areas}</ul>
        <p class="home-recruitment">We welcome students and researchers interested in these directions. <a href="{page_url('opportunities', './')}">Contact us</a> for more information.</p>'''
        feature = f'''Our research on the neural encoding of handwriting was featured on the
        <a href="{e(highlight['publication_url'])}">June 2025 cover of <em>Nature Human Behaviour</em></a>.'''
    return f'''    <section class="home-intro" aria-labelledby="lab-title">
      <header class="home-heading">
        <img class="home-heading-logo" src="{base}assets/lab/bbic-logo.png" width="1375" height="809" alt="{'BBIC 实验室标志' if zh else 'BBIC Lab logo'}">
        <h1 id="lab-title">{'脑与脑启发计算实验室<span class="lab-abbreviation">（BBIC）</span>' if zh else "Brain and Brain-Inspired Computing (BBIC) Lab"}</h1>
      </header>
      <div class="home-intro-content">
        <figure class="home-photo">
          <img src="{base}{e(LAB['home_photo'])}" width="1352" height="1080" alt="{'实验室合影' if zh else 'BBIC Lab group photo'}">
        </figure>
        <h2 class="welcome-title">{"欢迎来到 BBIC！" if zh else "Welcome!"}</h2>
{introduction}
      </div>
    </section>
    <section class="research-feature" aria-labelledby="research-feature-title">
      <h2 class="line-through-title" id="research-feature-title"><span>{"研究亮点" if zh else e(highlight['title'])}</span></h2>
      <p class="research-feature-intro">{feature}</p>
      <div class="research-media">
      <figure class="research-cover">
        <a href="{e(highlight['publication_url'])}" aria-label="{'查看 Nature Human Behaviour 2025 年 6 月刊' if zh else 'View the June 2025 Nature Human Behaviour cover issue'}">
          <img src="{asset_url(highlight['cover'], base)}" width="827" height="1098" loading="lazy"
            alt="{'Nature Human Behaviour 2025 年 6 月刊封面：大脑中的书写' if zh else 'Nature Human Behaviour, June 2025 cover: Handwriting in the brain'}">
        </a>
        <figcaption><a href="{e(highlight['publication_url'])}">{"2025 年 6 月刊封面" if zh else "June 2025 cover issue"}</a></figcaption>
      </figure>
      <figure class="research-video">
        <video controls playsinline preload="none" width="1920" height="1080"
          poster="{asset_url(highlight['poster'], base)}" aria-label="{'实验室研究视频' if zh else 'BBIC Lab research video'}">
          <source src="{base}{e(highlight['video'])}" type="video/mp4">
          {"浏览器不支持视频播放。" if zh else "Your browser does not support embedded video."} <a href="{base}{e(highlight['video'])}">{"下载视频" if zh else "Download the video"}</a>.
        </video>
        <figcaption>{"视频来源" if zh else "Video"}: <a href="{e(highlight['source_url'])}">{"凤凰秀" if zh else "Fengshows"}</a></figcaption>
      </figure>
      </div>
      <p class="research-more">{"更多研究" if zh else "More research"}: <a href="{page_url('publications', './')}">{"论文成果" if zh else "Publications"}</a>{"。" if zh else "."}</p>
    </section>
    <section class="news-block" aria-labelledby="news-title">
      <h2 class="line-through-title" id="news-title"><span>{"最新消息" if zh else "News"}</span></h2>
      <div class="news-scroll" role="region" aria-label="{'实验室新闻' if zh else 'Lab news'}" tabindex="0">
        <dl class="news-list">
{news_html}
        </dl>
      </div>
    </section>'''


def paper_reading(zh):
    base = "../../" if zh else "../"
    sharing_by_year = {}
    for item in LAB["paper_sharing"]:
        presenter = item["presenter"]
        presenter_zh = ZH_NAMES.get(presenter) if zh else None
        display_date = item["date"]
        if zh:
            dt = datetime.strptime(f"{item['year']} {display_date}", "%Y %b %d")
            display_date = f"{dt.month}月{dt.day}日"
        presentation_links = []
        preview = item.get("slides_preview")
        if item["slides_format"].upper() == "PDF":
            preview = preview or item["slides"]
        if preview:
            presentation_links.append(f'<a href="{base}{e(preview)}" target="_blank" rel="noopener">{"预览" if zh else "Preview"} (PDF)</a>')
        if item["slides_format"].upper() != "PDF":
            presentation_links.append(f'<a href="{base}{e(item["slides"])}" download>{"下载" if zh else "Download"} ({e(item["slides_format"])})</a>')
        sharing_by_year.setdefault(item["year"], []).append(f'''        <div class="sharing-entry">
          <dt>{e(display_date)}</dt>
          <dd>
            <p>{"分享人与主题" if zh else "Presenter and topic:"}</p>
            <p><span lang="{'zh-CN' if presenter_zh else 'en'}">{e(presenter_zh or presenter)}</span>: {e(item['title'])}</p>
            <p>{' · '.join(presentation_links)} ·
              <a href="{e(item['paper_url'])}">{"论文原文" if zh else "Original paper"}</a></p>
          </dd>
        </div>''')
    year_sections = []
    for year in sorted(sharing_by_year, reverse=True):
        sharing_html = "\n".join(sharing_by_year[year])
        year_sections.append(f'''      <section class="reading-year" aria-labelledby="reading-year-{e(year)}">
        <h2 class="reading-year-heading" id="reading-year-{e(year)}">{e(year)}</h2>
        <dl class="sharing-list">
{sharing_html}
        </dl>
      </section>''')
    sections_html = "\n".join(year_sections)
    return f'''    <section class="page-copy paper-reading-page" aria-labelledby="paper-reading-title">
      <h1 id="paper-reading-title">{"文献分享" if zh else "Paper Reading"}</h1>
{sections_html}
    </section>'''


def scholar_profile(zh):
    return e(PUBLICATION_SOURCES["google_scholar_profile_zh" if zh else "google_scholar_profile"])


def team(zh):
    base = "../../" if zh else "../"
    students = []
    for student in STUDENTS:
        name = student.get("name") or "To be added"
        if zh:
            name = ZH_NAMES.get(name, name)
        photo = student.get("photo") or "assets/lab/student-placeholder.png"
        photo_alt = name if student.get("photo") else ""
        details = []
        if student.get("role"):
            details.append(f'<p>{e(ZH_TERMS.get(student["role"], student["role"]) if zh else student["role"])}</p>')
        if not student.get("name"):
            details.append('<p>Profile coming soon</p>')
        icons = []
        for field, icon, label in [("homepage", "fas fa-home", "Personal homepage"),
                                   ("github", "fab fa-github", "GitHub"),
                                   ("csdn", "fas fa-blog", "CSDN")]:
            if student.get(field):
                if zh and field == "homepage":
                    label = "个人主页"
                icons.append(f'<a href="{e(student[field])}" aria-label="{e(name)}: {label}" title="{label}" target="_blank" rel="noopener noreferrer"><i class="{icon} icon" style="color: black;" aria-hidden="true"></i></a>')
        if student.get("email"):
            icons.append(f'<a href="mailto:{e(student["email"])}" aria-label="{e(name)}: {"邮箱" if zh else "Email"}" title="{e(student["email"])}"><i class="fas fa-envelope icon" style="color: black;" aria-hidden="true"></i></a>')
        name_links = f'<span class="student-name-links">{"".join(icons)}</span>' if icons else ''
        interests = student.get("interests") or []
        if isinstance(interests, str):
            interests = [interests]
        if zh:
            interests = [ZH_TERMS.get(interest, interest) for interest in interests]
        interests_html = ''
        if interests:
            tags = ''.join(f'<li class="interest-item" title="{e(interest)}">{e(interest)}</li>' for interest in interests[:3])
            interests_html = f'              <div class="interests-box"><ul class="interests-list">{tags}</ul></div>\n'
        students.append(f'''          <div class="card">
            <figure>
              <div class="avatar">
                <img src="{e(asset_url(photo, base))}" alt="{e(photo_alt)}" width="150" height="150" loading="lazy">
              </div>
            </figure>
            <div class="card-body">
              <h3>{e(name)}{name_links}</h3>
              {''.join(details)}
{interests_html}            </div>
          </div>''')
    student_profiles = "\n".join(students)
    return f'''    <section class="team-page" aria-labelledby="team-title">
      <div class="page-copy">
      <h1 id="team-title">{"团队成员" if zh else "Team"}</h1>
      <h2>{"实验室负责人" if zh else "Principal Investigator"}</h2>
      <article class="faculty-profile">
        <a class="faculty-photo" href="{base}yuqi/" aria-label="{'访问祁玉老师的个人主页' if zh else 'Visit Yu Qi’s homepage'}">
          <img src="{base}yuqi/images/qiyu.png" alt="Yu Qi" width="220" height="250">
        </a>
        <div>
          <h3><a href="{base}yuqi/">{"祁玉" if zh else "Yu Qi (祁玉)"}</a></h3>
          <p>{"研究员、博士生导师" if zh else "Researcher / Doctoral Supervisor"}</p>
          <p>{"浙江大学医学院" if zh else "School of Medicine, Zhejiang University"}<br>
            {"脑与脑机融合前沿科学中心" if zh else "Center for Brain and Brain-Machine Integration Frontiers"}</p>
          <p>{"研究方向包括人工智能、脑机接口、神经信息模式识别与类脑计算。" if zh else "Research interests: artificial intelligence, brain-computer interfaces, neural information pattern recognition, and brain-inspired computing."}</p>
          <p><a href="{base}yuqi/">{"个人主页" if zh else "Personal homepage"}</a> ·
            <a href="{scholar_profile(zh)}">Google Scholar</a> ·
            <a href="mailto:qiyu@zju.edu.cn">{"邮箱" if zh else "Email"}</a></p>
        </div>
      </article>
      </div>
      <section class="students-section" aria-labelledby="students-title">
        <div class="page-copy">
          <h2 id="students-title">{"学生" if zh else "Students"}</h2>
          <div class="team-grid">
{student_profiles}
          </div>
        </div>
      </section>
      <div class="page-copy"><p class="join-note">{"想加入我们的团队？请" if zh else "Interested in working with us? "}<a href="{page_url('opportunities', '../')}">{ZH_NAV["opportunities"] if zh else "Contact us"}</a>{"。" if zh else "."}</p></div>
    </section>'''


def publications(zh):
    recent_papers = [p for p in PUBLICATIONS if p["year"] is not None and p["year"] >= 2021]
    years = sorted({p["year"] for p in recent_papers}, reverse=True)
    sections = []
    for year in years:
        entries = []
        for paper in (p for p in recent_papers if p["year"] == year):
            kind = paper["type"]
            primary_label = next((label for label in ("paper", "preprint", "scholar", "DBLP") if paper["links"].get(label)), next(iter(paper["links"])))
            primary_url = paper["links"][primary_label]
            additional_links = []
            for label, url in paper["links"].items():
                if label == primary_label or not url:
                    continue
                text = {"code": "Code", "scholar": "Scholar", "preprint": "Preprint"}.get(label.lower(), label)
                if zh:
                    text = ZH_TERMS.get(text, text)
                additional_links.append(f'<span class="separator" aria-hidden="true">|</span><a class="publication-code-link" href="{e(url)}">{e(text)}</a>')
            search = " ".join([paper["title"], paper["authors"]])
            entries.append(f'''          <li class="publication-item" data-publication data-type="{e(kind)}" data-search="{e(search)}">
            <div class="publication-title-container">
              <a class="publication-title" href="{e(primary_url)}">&quot;{e(paper['title'])}&quot;</a>
            </div>
            <span class="publication-authors">{e(paper['authors'])}</span>
            <div class="publication-venue-categories">
              <span class="publication-venue publication-venue-{e(kind)}">{e(paper['conference'])}</span>{''.join(additional_links)}
            </div>
          </li>''')
        sections.append(f'''      <section class="publication-year" data-year="{year}" aria-labelledby="year-{year}">
        <h2 class="line-through-title" id="year-{year}"><span>{year}</span></h2>
        <ul class="publication-list">{''.join(entries)}</ul>
      </section>''')
    type_controls = ''.join(f'''          <input class="publication-type-checkbox" type="checkbox" id="type-{kind}" value="{kind}" data-publication-type checked>
          <label class="publication-type-label publication-type-label-{kind}" for="type-{kind}">{ZH_TERMS[kind] if zh else label}</label>
''' for kind, label in [("preprint", "Preprint"), ("journal", "Journal"), ("conference", "Conference"),
                        ("workshop", "Workshop"), ("chapter", "Book chapter")])
    year_options = ''.join(f'<option value="{year}">{year}</option>' for year in years)
    return f'''    <section class="publication-page" aria-labelledby="publications-title">
      <h1 class="sr-only" id="publications-title">{"2021 年以来的论文成果" if zh else "Publications, 2021 onward"}</h1>
      <a class="scholar-profile" href="{scholar_profile(zh)}">{"祁玉的 Google Scholar 主页" if zh else "Yu Qi on Google Scholar"}</a>
      <form class="publication-filters" role="search" aria-label="{'筛选论文' if zh else 'Filter publications'}" data-publication-filters hidden>
        <div id="publication-type-filter" role="group" aria-labelledby="publication-type-label">
          <h5 id="publication-type-label">{"论文类型" if zh else "Filter by publication type:"}</h5>
{type_controls}        </div>
        <div id="search-filter">
          <div class="publication-filter-field publication-search-field">
            <h5><label for="publication-search">{"搜索" if zh else "Search:"}</label></h5>
            <input id="publication-search" type="search" placeholder="{'输入论文标题或作者' if zh else 'Filter by title or author'}" autocomplete="off">
          </div>
          <div class="publication-filter-field">
            <h5><label for="publication-year">{"年份" if zh else "Year:"}</label></h5>
            <select id="publication-year">
              <option value="all">{"全部年份" if zh else "All years"}</option>{year_options}
            </select>
          </div>
        </div>
      </form>
      <p class="sr-only" role="status" aria-live="polite" aria-atomic="true" data-publication-count>{len(recent_papers)} {"篇论文" if zh else "publications"}</p>
      <p class="empty-results" data-empty-results hidden>{"未找到匹配的论文，请更换关键词或年份。" if zh else "No publications match your search. Try another term or year."}</p>
{''.join(sections)}
    </section>'''


def event_meta(event, *, collapsible=False):
    attrs = " data-expanded hidden" if collapsible else ""
    full = f'<time datetime="{e(event["start_date"])}"{attrs}>{e(event["dates"])}</time>'
    return f'<p class="event-meta">{full}<span>{e(event["location"])}</span></p>'


def event_body(event, prefix, zh, *, detail=False):
    suffix = ".zh.html" if zh else ".html"
    body = (ROOT / "site-data/events" / f"{event['slug']}{suffix}").read_text(encoding="utf-8")
    body = body.rstrip().replace('../../assets/', f'{prefix}assets/')
    # Photo events keep their cover in the summary when expanded.
    if not detail and not event.get("video"):
        return body
    return f'''      <figure>
        {event_article_media(event, prefix, zh)}
        <figcaption>{e(event['caption'])}</figcaption>
      </figure>
{body}'''


def event_article_media(event, prefix, zh):
    cover = asset_url(event["cover"], prefix)
    if event.get("video"):
        video = asset_url(event["video"], prefix)
        return f'''<video controls playsinline preload="none" poster="{cover}" aria-label="{e(event['caption'])}">
          <source src="{video}" type="video/mp4">
          <a href="{video}">{"下载视频" if zh else "Download the video"}</a>
        </video>'''
    return f'<img src="{cover}" alt="{e(event["cover_alt"])}">'


def events(event_list, zh):
    base = "../../" if zh else "../"
    entries = []
    # Sort months newest first, preserving the order in events.json within each month.
    previous_month = None
    for event in sorted(event_list, key=lambda item: item["start_date"][:7], reverse=True):
        month = date.fromisoformat(event["start_date"]).replace(day=1)
        if month != previous_month:
            heading = f"{month.year}年{month.month}月" if zh else f"{month:%B %Y}"
            entries.append(f'      <h2 class="event-month"><time datetime="{month:%Y-%m}">{heading}</time></h2>')
            previous_month = month
        url = page_url("events/" + event["slug"], "../")
        slug = e(event["slug"])
        cover_attrs = " data-collapsed" if event.get("video") else ""
        caption = "" if event.get("video") else f'\n            <figcaption data-expanded hidden>{e(event["caption"])}</figcaption>'
        entries.append(f'''      <article class="event-entry" aria-labelledby="{slug}">
        <div class="event-summary">
          <figure{cover_attrs}>
            <a href="{url}"><img src="{asset_url(event['cover'], base)}" alt="{e(event['cover_alt'])}"></a>{caption}
          </figure>
          <div>
            {event_meta(event, collapsible=True)}
            <h3 class="event-title" id="{slug}"><a href="{url}">{e(event.get('list_title', event['title']))}</a></h3>
            <p data-collapsed>{e(event.get('teaser', event['summary']))}</p>
            <p data-expanded hidden>{e(event['summary'])} {e(event['intro'])}</p>
            <button type="button" class="event-more" aria-expanded="false" aria-controls="{slug}-body" hidden>{"展开" if zh else "Expand"}</button>
          </div>
        </div>
        <div class="event-article" id="{slug}-body" hidden>
{event_body(event, base, zh)}
        </div>
      </article>''')
    entries_html = "\n".join(entries)
    return f'''    <section class="events-page" aria-labelledby="events-title">
      <h1 id="events-title">{"实验室动态" if zh else "Events"}</h1>
{entries_html}
    </section>'''


def event_article(event, zh):
    base = "../../../" if zh else "../../"
    return f'''    <article class="event-article">
      <a class="event-back" href="{page_url('events', '../../')}"><span aria-hidden="true">←</span> {"全部动态" if zh else "All events"}</a>
      <header>
        <h1>{e(event['title'])}</h1>
        {event_meta(event)}
      </header>
      <p>{e(event['summary'])} {e(event['intro'])}</p>
{event_body(event, base, zh, detail=True)}
    </article>'''


def opportunities(zh):
    if zh:
        return f'''    <section class="page-copy opportunities-page" aria-labelledby="contact-title">
      <h1 id="contact-title">联系我们</h1>
      <p>我们招收对神经信号处理、机器学习和类脑智能感兴趣的博士生、硕士生，也欢迎博士后和科研助理加入。</p>
      <h2>研究方向</h2>
      <p>我们研究脑机接口、鲁棒神经解码、神经表征与类脑计算。欢迎有计算机科学与技术、生物医学工程等专业背景的同学与我们联系。</p>
      <h2>联系方式</h2>
      <p>请发邮件至 <a href="mailto:{e(LAB['email'])}">{e(LAB['email'])}</a>，简要介绍你的学习或工作经历、研究兴趣和相关成果，方便我们进一步交流。</p>
      <p>你也可以浏览<a href="{page_url('publications', '../')}">论文成果</a>和<a href="../../yuqi/">祁玉老师的个人主页</a>，了解我们的研究。</p>
      <h2>地址</h2>
      <p>中国浙江省杭州市<a href="https://www.zju.edu.cn/">浙江大学</a>玉泉校区。</p>
    </section>'''
    return f'''    <section class="page-copy opportunities-page" aria-labelledby="contact-title">
      <h1 id="contact-title">Contact us</h1>
      <p>We welcome motivated PhD and master’s students, postdoctoral researchers, and research assistants
        interested in neural signal processing, machine learning, and brain-inspired intelligence.</p>
      <h2>Research with us</h2>
      <p>Our interests span brain-computer interfaces, robust neural decoding, neural representations,
        and brain-inspired computing. Students with backgrounds in Computer Science and Technology
        or Biomedical Engineering are encouraged to get in touch.</p>
      <h2>Get in touch</h2>
      <p>Please contact <a href="mailto:{e(LAB['email'])}">{e(LAB['email'])}</a> to discuss your interests and potential opportunities.
        A short introduction to your background, research interests, and relevant work would be helpful.</p>
      <p>You can learn more about our work through our <a href="{page_url('publications', '../')}">publications</a>
        and <a href="../yuqi/">Yu Qi’s homepage</a>.</p>
      <h2>Location</h2>
      <p>Yuquan Campus, <a href="https://www.zju.edu.cn/english/">Zhejiang University</a>, Hangzhou, China.</p>
    </section>'''


def main():
    for zh in (False, True):
        event_list = [{**event, **event["zh"]} for event in EVENTS] if zh else EVENTS
        pages = [
            ("", home(zh), "脑与脑启发计算实验室，研究脑机接口、神经解码与类脑智能。" if zh else
             "BBIC Lab: brain-computer interfaces, neural decoding, and brain-inspired intelligence."),
            ("events", events(event_list, zh), "实验室活动与学术交流。" if zh else "Events and activities at BBIC Lab."),
            ("team", team(zh), "实验室教师与学生。" if zh else "Faculty and students at BBIC Lab."),
            ("publications", publications(zh), "祁玉及合作者自 2021 年以来发表的论文。" if zh else
             "Research publications by Yu Qi and collaborators, grouped by year from 2021 onward."),
            ("paper-reading", paper_reading(zh), "实验室文献分享与报告资料。" if zh else
             "Paper-reading sessions and presentation materials at BBIC Lab."),
            ("opportunities", opportunities(zh), "联系实验室，了解招生与科研合作机会。" if zh else
             "Contact BBIC Lab about research opportunities and collaborations."),
        ]
        titles = ZH_NAV.copy() if zh else {route: title for title, route in NAVIGATION}
        for event in event_list:
            route = "events/" + event["slug"]
            titles[route] = event["title"]
            pages.append((route, event_article(event, zh), event["summary"]))
        for route, content, description in pages:
            destination = ROOT / ("zh" if zh else "") / route / "index.html"
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(page(titles[route], route, content, description, zh), encoding="utf-8")
            print(f"Built {destination.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
