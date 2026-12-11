#!/usr/bin/env python3
"""행사별 안내 페이지 생성기.

index.html의 행사 탭 내용(사진·소개·기본 제공), 요금, 자주 묻는 질문, 머리말·꼬리말을 그대로 가져와
/dol/ /bridal/ /propose/ /hwangap/ /meeting/ /wedding/ 페이지를 만든다.
index.html의 탭 내용을 고친 뒤에는 저장소 루트에서 다시 실행하면 행사별 페이지도 같이 맞춰진다.

    python3 _tools/build_event_pages.py

(밑줄로 시작하는 폴더라 GitHub Pages에는 올라가지 않는다.)
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://onthetop.kr'
SRC = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()

GENERAL_FAQ = ['인원 추가는', '세팅 비용', '대관 요금', '실제 이용 후기', '주차가', '대중교통', '예약 변경']
BRAND_FAQ = ['스튜디오 온더탑과 온더탑 파티룸']

EVENTS = [
    dict(id='dol', nav='돌&백일', name='광교 돌잔치·백일상',
         title='광교 돌잔치·백일상 장소 — 스튜디오 온더탑 | 온더탑 파티룸&사진관',
         desc='광교호수공원이 내려다보이는 SK뷰레이크타워 35층에서 가족끼리 오붓하게 치르는 소규모 돌잔치·백일상. '
              '돌잡이 용품, 떡·꽃·케이크 셋팅, 아이 드레스 기본 제공. 최대 25인 단독 사용, 네이버 평점 4.94.',
         og='images/og-dol.jpg',
         faq=['광교에서 소규모 돌잔치', '영유아도 인원', '식사나 케이터링', '수용 가능 인원']),
    dict(id='bridal', nav='브라이덜샤워', name='광교 브라이덜샤워',
         title='광교 브라이덜샤워 장소 — 스튜디오 온더탑 | 온더탑 파티룸&사진관',
         desc='수원 광교에서 가장 높은 곳, SK뷰레이크타워 35층 아치창 포토존에서 하는 브라이덜샤워. '
              '꽃 장식 무료, 파티 드레스 무료 대여, 보드게임 등 파티 용품 기본 제공. 최대 25인 단독 사용, 네이버 평점 4.94.',
         og='images/og-bridal.jpg',
         faq=['드레스 대여', '노래방이나 놀거리', '식사나 케이터링', '수용 가능 인원']),
    dict(id='propose', nav='프로포즈', name='광교 프로포즈',
         title='광교 프로포즈 장소 — 스튜디오 온더탑 | 온더탑 파티룸&사진관',
         desc='광교 야경이 보이는 SK뷰레이크타워 35층 프로포즈. LED 초 25개, 대형 조화 장식, 맞춤 영상·이미지 셋팅이 '
              '기본 포함되어 도착만 하면 됩니다. 프로포즈 영상 제작 옵션 120,000원. 네이버 평점 4.94.',
         og='images/og-propose.jpg',
         faq=['프로포즈 이벤트 준비', '사전답사', '휴무일']),
    dict(id='hwangap', nav='환갑&칠팔순', name='광교 환갑·칠순·팔순',
         title='광교 환갑·칠순·팔순 잔치 장소 — 스튜디오 온더탑 | 온더탑 파티룸&사진관',
         desc='부모님 환갑연·칠순·팔순 잔치를 가족끼리 프라이빗하게. 기념 테이블 셋팅 기본, 맞춤 현수막 무료, '
              '영유아 하이체어·범보의자 완비, 케이터링 뷔페 신청 가능. 광교 SK뷰레이크타워 35층, 네이버 평점 4.94.',
         og='images/og-image.jpg',
         faq=['환갑잔치에 아기', '노래방이나 놀거리', '식사나 케이터링', '영유아도 인원', '수용 가능 인원']),
    dict(id='meeting', nav='회의실', name='광교 회의실·강의실',
         title='광교 회의실·강의실 대관 — 스튜디오 온더탑 | 온더탑 파티룸&사진관',
         desc='최대 30인 규모의 밝은 회의·강의 공간. 초고속 와이파이, 고사양 컴퓨터, 연동 전자칠판, 마이크 제공, '
              '맞춤 테이블 셋팅. 세미나·워크숍·소규모 강의에 적합. 수원 광교 SK뷰레이크타워 35층.',
         og='images/og-meeting.jpg',
         faq=['수용 가능 인원', '식사나 케이터링', '사전답사', '휴무일']),
    dict(id='wedding', nav='스몰웨딩', name='광교 스몰웨딩',
         title='광교 스몰웨딩 장소 — 스튜디오 온더탑 | 온더탑 파티룸&사진관',
         desc='가까운 가족과 친구만 모시는 작은 결혼식. 35층에서 예식 후 같은 건물 40층 레이크뷰 레스토랑 단독룸에서 '
              '식사까지. 웨딩 드레스 무료 제공(보유 드레스). 수원 광교 SK뷰레이크타워, 네이버 평점 4.94.',
         og='images/og-wedding.jpg',
         faq=['드레스 대여', '식사나 케이터링', '수용 가능 인원', '사전답사']),
]
EXTRA_NAV = [('testimonials', '고객후기'), ('access', '오시는길')]


def cut(s, start, end, include_end=True):
    a = s.index(start)
    b = s.index(end, a)
    return s[a:b + (len(end) if include_end else 0)]


def rootify(h):
    """상대 주소(images/…, en.html 등)를 사이트 루트 기준(/images/…)으로 바꾼다."""
    h = re.sub(r'(?<=["\'(,\s])(images/|reviews/|favicon\.|apple-touch-icon|icon-192|en\.html|cn\.html|rss\.xml|llms\.txt)',
               r'/\1', h)
    # 홈의 탭을 가리키던 #링크(예: #testimonials)는 홈 주소로
    return re.sub(r'href="#(?!faq"|price"|location")', 'href="/#', h)


head = SRC[:SRC.index('</head>')]
STYLES = '\n'.join(re.findall(r'<style>.*?</style>', head, re.S))
FONT_LINKS = '\n'.join(l for l in head.splitlines()
                       if l.startswith('<link rel="preconnect"') or ('rel="stylesheet"' in l and l.startswith('<link')))
ICONS = '\n'.join(l for l in head.splitlines() if l.startswith('<link rel="icon"') or l.startswith('<link rel="apple-touch-icon"'))

HEADER = cut(SRC, '<header class="site-head">', '</header>')
HEADER = re.sub(r'<h1 class="site-logo"><a href="[^"]*">(.*?)</a></h1>', r'<p class="site-logo"><a href="/">\1</a></p>', HEADER)
FOOTER = cut(SRC, '<footer>', '</footer>')
FLOAT = cut(SRC, '<div class="float-cta"', '</div>')
PRICE = cut(SRC, '<section class="price shared" id="price">', '</section>')
FAQ_BLOCK = cut(SRC, '<section class="faq shared" id="faq">', '</section>')
FAQ_ITEMS = re.findall(r'<details><summary>(.*?)</summary>(.*?)</details>', FAQ_BLOCK, re.S)

graph = None
for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', head, re.S):
    if '#service-dol' in blk:
        graph = json.loads(blk)['@graph']
SERVICES = {g['@id'].rsplit('-', 1)[1]: g for g in graph if g.get('@type') == 'Service'}


def faq_for(ev):
    keys = ev['faq'] + GENERAL_FAQ + BRAND_FAQ
    out, seen = [], set()
    for k in keys:
        for q, a in FAQ_ITEMS:
            if k in q and q not in seen:
                seen.add(q)
                out.append(f'    <details><summary>{q}</summary>{a}</details>')
    return '\n'.join(out)


def nav(cur):
    tabs = ''.join(f'\n    <li><a href="/{e["id"]}/"{" class=\"active\" aria-current=\"page\"" if e["id"] == cur else ""}>{e["nav"]}</a></li>'
                   for e in EVENTS)
    tabs += ''.join(f'\n    <li><a href="/#{i}">{t}</a></li>' for i, t in EXTRA_NAV)
    mob = '\n  <a href="/">홈</a>' + ''.join(f'\n  <a href="/{e["id"]}/">{e["nav"]}</a>' for e in EVENTS)
    mob += ''.join(f'\n  <a href="/#{i}">{t}</a>' for i, t in EXTRA_NAV)
    mob += '\n  <a href="/en.html">🇺🇸 English</a>\n  <a href="/cn.html">🇨🇳 中文</a>'
    return (f'<nav id="mobMenu" class="mob-menu" aria-label="모바일 메뉴">{mob}\n</nav>\n\n'
            f'<nav class="tabs" aria-label="메뉴">\n  <ul>{tabs}\n  </ul>\n</nav>')


def section(ev):
    sec = cut(SRC, f'<section class="page" id="{ev["id"]}">', '</section>')
    sec = sec.replace('<section class="page"', '<section class="page active"', 1)
    pt = sec.index('<div class="pagetext">')
    body = sec[pt:]
    body = re.sub(r'<h2 class="serif">(.*?)</h2>', r'<h1 class="serif">\1</h1>', body, count=1)
    crumb = (f'\n      <p class="ev-crumb"><a href="/">스튜디오 온더탑</a> › <span>{ev["name"]}</span></p>')
    body = body.replace('<div class="pagetext">', '<div class="pagetext">' + crumb, 1)
    return sec[:pt] + body


def more(cur):
    links = ' · '.join(f'<a href="/{e["id"]}/">{e["name"]}</a>' for e in EVENTS if e['id'] != cur)
    return (f'  <nav class="ev-more shared" aria-label="다른 행사 안내">\n    <p><b>다른 행사도 보기</b> — {links}</p>\n'
            f'    <p><a href="/">스튜디오 온더탑 홈으로</a></p>\n  </nav>')


ACCESS = '''  <section class="shared ev-access" id="location">
    <p class="eyebrow">LOCATION</p>
    <h2 class="serif" style="font-family:'Noto Serif KR',serif;font-size:1.5rem;font-weight:600;margin-bottom:8px">오시는 길</h2>
    <p>경기도 수원시 영통구 법조로 25, SK뷰레이크타워 오피스 A동 3516호 (35층)</p>
    <p><a href="/#access">지도와 자세한 길 안내 보기 →</a></p>
  </section>'''

EXTRA_CSS = '''<style>
.pagetext h1{font-size:1.3rem;font-weight:600;margin-bottom:6px}
.ev-crumb{font-size:.8rem;color:#8A7A63;margin-bottom:10px}
.ev-crumb a{color:inherit}
.ev-more{margin:26px auto 6px;font-size:.92rem;line-height:1.9;color:#5C4B37}
.ev-more a{color:#5C4B37;text-underline-offset:3px}
.ev-access{margin:40px auto 10px;font-size:.95rem;line-height:1.8}
.ev-access a{color:var(--lake,#3E6A8A)}
</style>'''

SCRIPT = '''<script>
// 햄버거 메뉴
const hamb = document.getElementById('hamb');
const mobMenu = document.getElementById('mobMenu');
hamb.addEventListener('click', () => mobMenu.classList.toggle('open'));
mobMenu.querySelectorAll('a').forEach(a => a.addEventListener('click', () => mobMenu.classList.remove('open')));
</script>'''


def jsonld(ev):
    url = f'{SITE}/{ev["id"]}/'
    svc = dict(SERVICES[ev['id']])
    svc['url'] = url
    data = {
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': ev['title'], 'description': ev['desc'],
             'inLanguage': 'ko', 'isPartOf': {'@id': f'{SITE}/#website'}, 'about': {'@id': svc['@id']},
             'primaryImageOfPage': {'@type': 'ImageObject', 'url': f'{SITE}/{ev["og"]}'},
             'breadcrumb': {'@id': url + '#breadcrumb'}},
            {'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': '스튜디오 온더탑', 'item': f'{SITE}/'},
                {'@type': 'ListItem', 'position': 2, 'name': ev['name'], 'item': url}]},
            svc,
        ]}
    return '<script type="application/ld+json">\n' + json.dumps(data, ensure_ascii=False, indent=2) + '\n</script>'


def esc(t):
    return t.replace('&', '&amp;').replace('"', '&quot;')


def page(ev):
    url = f'{SITE}/{ev["id"]}/'
    faq = (f'  <section class="faq shared" id="faq">\n    <p class="eyebrow">FAQ</p>\n'
           f'    <h2 class="serif" style="font-family:\'Noto Serif KR\',serif;font-size:1.5rem;font-weight:600;margin-bottom:20px">'
           f'{ev["name"]} 자주 묻는 질문</h2>\n{faq_for(ev)}\n  </section>')
    html = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(ev["title"]).replace("&quot;", '"')}</title>
<meta name="description" content="{esc(ev["desc"])}">
<meta name="robots" content="index, follow, max-image-preview:large">
{ICONS}
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(ev["title"])}">
<meta property="og:description" content="{esc(ev["desc"])}">
<meta property="og:image" content="{SITE}/{ev["og"]}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:site_name" content="스튜디오 온더탑">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="ko_KR">
{FONT_LINKS}
<link rel="alternate" type="application/rss+xml" title="스튜디오 온더탑" href="/rss.xml">
{jsonld(ev)}
{STYLES}
{EXTRA_CSS}
</head>
<body>

{HEADER}

{nav(ev["id"])}

<main>
  {section(ev)}

{more(ev["id"])}

  {PRICE}

{faq}

{ACCESS}
</main>

{FOOTER}

{FLOAT}

{SCRIPT}
</body>
</html>
'''
    return rootify(html)


if __name__ == '__main__':
    for ev in EVENTS:
        d = os.path.join(ROOT, ev['id'])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as f:
            f.write(page(ev))
        print('wrote', ev['id'] + '/index.html')
