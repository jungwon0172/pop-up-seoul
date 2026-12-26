#!/usr/bin/env python3
"""오프닝, 서울 전체 페이지 만들기: python3 build/build.py (표준 라이브러리만 사용)"""
import datetime, glob, hashlib, html, json, os, re, shutil, sys
B = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(B); sys.path.insert(0, B)
import art
from pages import *
SITE = 'https://pop-up-seoul.vercel.app'
TODAY = os.environ.get('BUILD_DATE') or (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date().isoformat()
CHECKED = '2026-12-26'   # 일정 전체를 마지막으로 확인한 날. 일정 하나만 다시 확인했으면 events.txt 에 'v 날짜' 줄을 넣는다.
D = datetime.date.fromisoformat; x = html.escape
rd = lambda f: open(os.path.join(B, f), encoding='utf-8').read()
def lines(f): return [l for l in rd('content/' + f).split('\n') if l.strip() and not l.startswith('# ')]
WD = '월화수목금토일'
def kd(d, y=False): t = D(d); return (f'{t.year}년 ' if y else '') + f'{t.month}월 {t.day}일({WD[t.weekday()]})'
def days(a, b): return (D(b) - D(a)).days
def stat(s, e):
    if s and s > TODAY: n = days(TODAY, s); return 'n', '내일 시작' if n == 1 else f'{n}일 뒤 시작'
    if e and e < TODAY: return 'x', '끝난 일정'
    if e: n = days(TODAY, e); return ('u', '오늘 마감') if n == 0 else ('u', f'{n}일 남음') if n <= 7 else ('o', '진행중')
    return 'o', '진행중'

# ---------- 자료 읽기 ----------
VEN = {}
for l in lines('venues.txt'):
    k, *v = l.split('|'); assert len(v) == 11, l
    VEN[k] = dict(zip('name addr gu area lat lng stn hours closed park site'.split(), v))
AREA = {}
for blk in rd('content/areas.txt').split('\n@')[1:]:
    h, *b = blk.strip().split('\n'); s, n, o, st, la, ln = h.split('|'); AREA[s] = dict(slug=s, name=n, one=o, stn=st, lat=float(la), lng=float(ln), body=b)
KC = {'전시': 'ex', '팝업': 'po', '축제': 'fe'}; REL = {'o': '공식 확인', 'p': '언론 확인', 'g': '모음글 확인'}
EV = []
for blk in rd('content/events.txt').split('\n@')[1:]:
    h, *b = blk.strip().split('\n'); f = h.split('|'); assert len(f) == 11, h
    e = dict(zip('id n c v s e price free book tags art'.split(), f)); e.update(src=[], chk=CHECKED, h='', closed='', w='', d='', k='')
    for l in b:
        if not l.strip(): continue
        q, t = l[0], l[2:].strip()
        if q == 'r': e['src'].append(t.rsplit('|', 2))
        elif q == 'v': e['chk'] = t
        else: e[{'h': 'h', 'c': 'closed', 'w': 'w', 'i': 'i', 's': 'see', 't': 'tip', 'y': 'yes', 'n': 'no', 'd': 'd', 'k': 'k'}[q]] = t
    V = VEN[e['v']]; e['V'] = V; e['h'] = e['h'] or V['hours']; e['closed'] = e['closed'] or V['closed']; e['tags'] = e['tags'].split(); e['see'] = e['see'].split('|')
    assert e['art'] in art.A, e['art']; assert e['src'] and all(len(s) == 3 and s[2] in REL for s in e['src']), e['id']
    e['rel'] = min((s[2] for s in e['src']), key='opg'.index)
    e['u'] = (D(e['chk']) + datetime.timedelta(21)).isoformat()   # 끝나는 날을 모르면 확인 뒤 3주까지만 보여 준다
    if not e['w']: e['w'] = f"{kd(e['s'])} ~ {kd(e['e'])}"; e['wl'] = f"{kd(e['s'], 1)} ~ {kd(e['e'], 1)}"
    else: e['wl'] = e['w']
    cl = e['closed']; e['off'] = [i for i, c in (('0', '일'), ('6', '토')) if f'{c}요일' in cl or '토·일' in cl]
    if re.search('(^|, )월요일', cl): e['off'].append('1')
    e['off'] = [int(i) for i in e['off']]; e['ny'] = '1월 1일' in cl or '공휴일' in cl and e['id'].startswith('coreana')
    m = [int(z.replace(',', '')) for z in re.findall(r'([\d,]{4,})원', e['price'])]; e['m'] = max(m) if m and e['free'] == 'n' else 0
    if not e['e'] and TODAY > e['u']: e['e'] = e['u']
    e['bg'] = int(hashlib.md5(e['id'].encode()).hexdigest(), 16) % 3; EV.append(e)
assert len({e['id'] for e in EV}) == len(EV)
BY = {e['id']: e for e in EV}
st = lambda e: stat(e['s'], e['e'])
LIVE = sorted((e for e in EV if st(e)[0] != 'x'), key=lambda e: (e['s'] > TODAY, e['e'] or '9'))
OLD = [e for e in EV if st(e)[0] == 'x']
def openon(e, d): return (not e['s'] or e['s'] <= d) and (not e['e'] or e['e'] >= d) and D(d).isoweekday() % 7 not in e['off'] and not (e['ny'] and d[5:] == '01-01')
def books(name):
    o = []
    for blk in rd('content/' + name).split('\n@')[1:]:
        h, *b = blk.strip().split('\n'); o.append((h.split('|'), [l for l in b if l.strip()]))
    return o
GUIDE = books('guides.txt'); COURSE = books('courses.txt'); GLO = [l.split('|') for l in lines('glossary.txt')]; CHK = lines('checklist.txt')
ENDED = [l.split('|') for l in lines('ended.txt')]
SEOUL = json.load(open(B + '/content/seoul.json', encoding='utf-8')) if os.path.exists(B + '/content/seoul.json') else []
SEOUL = [r for r in SEOUL if r['e'] >= TODAY]

# ---------- 공통 틀 ----------
def ver(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()[:8]
os.makedirs(R + '/assets/fonts', exist_ok=True); os.makedirs(R + '/e', exist_ok=True)
for f in ('style.css', 'app.js'): shutil.copy(f'{B}/static/{f}', f'{R}/assets/{f}')
open(R + '/assets/art.svg', 'w').write(art.sprite())
js = [dict(id=e['id'], n=e['n'], c=e['c'], g=e['V']['gu'], z=e['V']['area'], p=e['V']['name'], ad=e['V']['addr'], s=e['s'], e=e['e'], u=e['u'], f=int(e['free'] == 'y'), m=e['m'], r=e['price'], t=e['tags'], b=e['bg'], a=e['art'], w=e['w'], d=e['i'], k=AREA[e['V']['area']]['name'] + ' ' + e['V']['stn'] + ' ' + ' '.join(e['see']), off=e['off'], ny=int(e['ny']), y=float(e['V']['lat']), x=float(e['V']['lng']), i=e['rel']) for e in EV]
open(R + '/assets/data.js', 'w', encoding='utf-8').write('window.EV=' + json.dumps(js, ensure_ascii=False, separators=(',', ':')) + ';')
CSS, JS, DJ = (f'/assets/{f}?v=' + ver(f'{R}/assets/{f}') for f in ('style.css', 'app.js', 'data.js'))
DF = B + '/dates.json'; DATES = json.load(open(DF)) if os.path.exists(DF) else {}; MAP = []; NEW = {}
def ico(d): return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>'
I = dict(home='M4 11l8-7 8 7v9h-5v-6H9v6H4z', cal='M4 6h16v14H4zM4 10h16M8 3v4M16 3v4', map='M12 21c-5-6-7-8-7-12a7 7 0 0 1 14 0c0 4-2 6-7 12zM12 11.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z', save='M6 3h12v18l-6-5-6 5z', book='M12 6c-3-2-6-2-8-1v14c2-1 5-1 8 1 3-2 6-2 8-1V5c-2-1-5-1-8 1zM12 6v14', find='M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM16 16l5 5', sun='M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2', big='M3 19l5-13 5 13M5 15h6M15 19l3-8 3 8M16 16h4')
NAV = [('/', '전체'), ('/exhibitions.html', '전시'), ('/popups.html', '팝업'), ('/festivals.html', '축제·마켓'), ('/free.html', '무료'), ('/pick.html', '골라주기'), ('/courses.html', '코스'), ('/areas.html', '동네별'), ('/guide.html', '가이드')] + ([('/city.html', '서울시 행사')] if SEOUL else [])
TAB = [('/', '홈', 'home'), ('/calendar.html', '달력', 'cal'), ('/map.html', '지도', 'map'), ('/my.html', '저장', 'save'), ('/guide.html', '가이드', 'book')]
def ld(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace('</', '<\\/') + '</script>'
def page(path, title, desc, body, *, og='default', index=True, data=True, extra='', key=None, crumb=None):
    url = '/' if path == 'index.html' else '/' + path; can = SITE + url
    if crumb is not None:
        extra += ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate([('홈', '/')] + crumb + [(re.sub(r' \| 오프닝, 서울$', '', title), url)])]})
        cr = '<p class="crumb"><a href="/">홈</a>' + ''.join(f' / <a href="{u}">{x(n)}</a>' for n, u in crumb) + '</p>'
        body = body.replace('<!--crumb-->', cr, 1)
    cur = lambda u: ' aria-current="page"' if u == url else ''
    h = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{x(title, False)}</title>
<meta name="description" content="{x(desc)}">
{'' if index else '<meta name="robots" content="noindex, follow">' + chr(10)}<link rel="canonical" href="{can}">
<meta property="og:title" content="{x(title)}">
<meta property="og:description" content="{x(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{can}">
<meta property="og:image" content="{SITE}/assets/og/{og}.jpg">
<meta property="og:site_name" content="오프닝, 서울">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="naver-site-verification" content="3532e4aaf9fe01cacf57bff0d0c0d1e66beb4225" />
<meta name="google-adsense-account" content="ca-pub-2557338953436433">
<meta name="theme-color" content="#14151b">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="apple-touch-icon" href="/assets/icon-180.png"><link rel="manifest" href="/manifest.webmanifest">
<script>try{{var r=document.documentElement;if(localStorage.getItem('opening.theme')==='"light"')r.dataset.theme='light';if(localStorage.getItem('opening.big')==='true')r.setAttribute('data-big','')}}catch(e){{}}</script>
<link rel="stylesheet" href="{CSS}">
{extra}
</head>
<body>
<a class="skip" href="#main">본문으로 가기</a>
<header class="hd"><div class="w"><a class="logo" href="/"><i>●</i>오프닝, 서울</a><a class="ib" href="/?q=#list" aria-label="일정 찾기">{ico(I['find'])}</a><button class="ib" data-big-btn aria-label="글자 크게 보기">{ico(I['big'])}</button><button class="ib" data-theme-btn aria-label="밝은 화면과 어두운 화면 바꾸기">{ico(I['sun'])}</button></div></header>
<nav class="nav" aria-label="주요 메뉴"><div class="w">{''.join(f'<a href="{u}"{cur(u)}>{n}</a>' for u, n in NAV)}</div></nav>
<main id="main">
{body}
</main>
<footer class="ft"><div class="w"><div class="c"><div><a class="logo" href="/"><i>●</i>오프닝, 서울</a><p>서울에서 지금 볼 수 있는 전시·팝업 정보를 모아 소개합니다. 일정은 바뀔 수 있으니 방문 전에 출처를 다시 확인해 주세요.</p></div>
<ul><li><a href="/calendar.html">달력</a></li><li><a href="/map.html">지도</a></li><li><a href="/my.html">저장한 일정</a></li><li><a href="/archive.html">지난 일정</a></li></ul>
<ul><li><a href="/checklist.html">방문 전 체크리스트</a></li><li><a href="/glossary.html">쉬운 용어 설명</a></li><li><button class="btn" data-help>30초 사용법</button></li></ul>
<ul><li><a href="/about.html">소개</a></li><li><a href="/contact.html">문의</a></li><li><a href="/privacy.html">개인정보처리방침</a></li><li><a href="/terms.html">이용약관</a></li><li><button class="btn" data-ckopen>쿠키 설정</button></li></ul></div>
<small>&copy; 2026 오프닝, 서울. 모든 일정 정보는 출처의 저작권을 따르며, 변경·취소될 수 있습니다.</small></div></footer>
<nav class="bt" aria-label="빠른 메뉴">{''.join(f'<a href="{u}"{cur(u)}>{ico(I[i])}{n}</a>' for u, n, i in TAB)}</nav>
<div class="ck" id="ck" role="region" aria-label="쿠키 선택" hidden><p>이 사이트는 Google AdSense 광고에 쿠키를 쓸 수 있어요. 거부하면 광고를 부르지 않습니다. <a href="/privacy.html">자세히</a></p><div><button class="btn" data-ck="no">거부</button><button class="btn p" data-ck="yes">동의</button></div></div>
<dialog id="dlg-help" aria-labelledby="hh"><h2 id="hh">30초 사용법</h2><ol><li>첫 화면에서 '이번 주말'이나 '무료'를 눌러 좁혀 보세요.</li><li>마음에 드는 일정은 책갈피 모양을 눌러 저장해요.</li><li>상세 페이지에서 시간과 쉬는 날을 보고 길 찾기를 누르세요.</li><li>고르기 어려우면 <a href="/pick.html">골라주기</a>에서 질문 세 개에 답하세요.</li></ol><button class="btn p" data-install hidden>앱처럼 설치하기</button> <button class="btn" data-close>닫기</button></dialog>
{f'<script src="{DJ}"></script>' if data else ''}<script src="{JS}"></script>
</body>
</html>
'''
    out = os.path.join(R, path); os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf-8').write(h)
    if index:
        sig = hashlib.md5((key or body).encode()).hexdigest()[:12]; old = DATES.get(url); NEW[url] = old if old and old[0] == sig else [sig, TODAY]; MAP.append(url)

def pic(e, cls=''): u = f'<svg><use href="/assets/art.svg#{e["art"]}"/></svg>'; return f'<span class="pic b{e["bg"]} {cls}" aria-hidden="true">{u}{u}</span>'
def card(e, stay=False):
    s = st(e); pg = max(0, min(100, round(days(e['s'], TODAY) / max(1, days(e['s'], e['e'])) * 100))) if e['s'] and e['e'] else 0; left = days(TODAY, e['e']) if e['e'] else 99
    tear = f' data-tear="{2 if left <= 2 else 1}"' if 0 <= left <= 7 and s[0] != 'n' else ''
    return f'''<article class="tk {KC[e['c']]}" data-e="{e['id']}"{tear}{' data-stay' if stay else ''}>{pic(e)}<button class="sv" data-save="{e['id']}" aria-label="{x(e['n'])} 저장" aria-pressed="false">{ico(I['save'])}</button><div class="tb"><div class="tags"><span class="cat">{e['c']}</span><span class="gu">{e['V']['gu']}</span><span class="st {s[0]}">{s[1]}</span><span class="gu offd" hidden>오늘 휴관</span></div><h3><a href="/e/{e['id']}.html">{x(e['n'])}</a></h3><p>{x(e['i'])}</p></div><div class="perf"><i style="--g:{pg}"></i></div><div class="sb"><div><b>기간</b>{e['w']}</div><div><b>장소</b>{x(e['V']['name'])}</div><div><b>요금</b>{x(e['price'])}</div></div></article>'''

# ---------- 목록 ----------
def chip(k, v, t): return f'<button class="chip" data-set="{k}:{v}" aria-pressed="{"true" if v == "all" else "false"}">{t}</button>'
def listing(L, cat=None, free=False, search=False):
    gus = sorted({e['V']['gu'] for e in L}); none = [g for g in GU if g not in gus]
    cats = '' if cat else chip('c', '전시', '전시') + chip('c', '팝업', '팝업') + chip('c', '축제', '축제·마켓')
    return f'''<section id="list" class="w"><div class="fl"><div class="r scr">{chip('d', 'today', '오늘 열어요')}{chip('d', 'week', '이번 주말')}{chip('d', 'month', '이번 달')}{chip('d', 'soon', '곧 시작')}{'' if free else '<button class="chip" data-set="f:1" aria-pressed="false">무료만</button>'}{cats}</div>
<details class="more"><summary>동네와 상황으로 더 좁히기</summary><div><p class="lb">누구와, 어떤 날</p><div class="r">{chip('t', '데이트', '데이트')}{chip('t', '혼자', '혼자')}{chip('t', '아이와', '아이와')}{chip('t', '실내', '비 오는 날(실내)')}{chip('t', '야외', '야외')}</div><p class="lb">지역</p><div class="r">{''.join(chip('a', g, f"{g} {sum(e['V']['gu'] == g for e in L)}") for g in gus)}</div><details><summary class="lb">지금 일정이 없는 구 {len(none)}곳</summary><p class="gu">{', '.join(none)}</p></details></div></details>
<div class="r"><p class="cnt" aria-live="polite">일정 <b id="n">{len(L)}</b>개</p><label><span class="skip">정렬</span><select id="sort"><option value="end">마감 임박순</option><option value="new">최근 시작순</option><option value="near">가까운 순</option></select></label></div></div>
<div class="grid" id="grid"{f' data-cat="{cat}"' if cat else ''}{' data-free="1"' if free else ''}>{''.join(card(e) for e in L)}</div>
<div class="empty" id="none" hidden><h3>조건에 맞는 일정이 없어요</h3><p>날짜나 동네 조건을 풀면 더 많은 일정이 나와요.</p><button class="btn p" id="reset">조건 모두 지우기</button> <a class="btn" href="/pick.html">골라주기로 찾기</a></div></section>'''
GU = '강남구 강동구 강북구 강서구 관악구 광진구 구로구 금천구 노원구 도봉구 동대문구 동작구 마포구 서대문구 서초구 성동구 성북구 송파구 양천구 영등포구 용산구 은평구 종로구 중구 중랑구'.split()
def faq(L): return ld({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in L]}), '<div class="prose">' + ''.join(f'<h3>{x(q)}</h3><p>{x(a)}</p>' for q, a in L) + '</div>'
ids = lambda L: ','.join(e['id'] for e in L)
F1, F2 = faq(FAQ)
gl = lambda L: '<ul class="list">' + ''.join(f'<li><a href="/guide-{h[0]}.html"><b>{x(h[1])}</b><span>{x(h[3])}</span></a></li>' for h, _ in L) + '</ul>'
can = [e for e in LIVE if openon(e, TODAY) and e['rel'] != 'g']; pk = (can or LIVE)[days('2026-01-01', TODAY) % len(can or LIVE)]
hero = f'''<section class="hero"><div class="w"><div><p class="eye"><span data-today>{kd(TODAY, 1)}</span> 기준 <span data-live="">{len(LIVE)}</span>개</p><h1>지금, 서울에서<br>열려 있는 것들</h1><p class="sub">전시와 팝업스토어, 계절 축제를 한자리에 모았습니다. 시간, 요금, 입장 방법까지 출발 전에 확인하세요.</p><form class="srch" role="search"><label class="skip" for="q">일정 찾기</label><input id="q" type="search" placeholder="이름, 동네, 브랜드로 찾기" autocomplete="off"><button class="btn p">찾기</button></form></div><div id="pick">{card(pk, True)}</div></div></section>
<div class="w"><div class="quick" aria-label="상황별 바로가기"><a href="/pick.html">오늘 어디 갈까?</a><a href="/free.html">무료</a><a href="/?t=실내">비 오는 날</a><a href="/?t=데이트">데이트</a><a href="/?t=혼자">혼자</a><a href="/?t=아이와">아이와</a></div></div>'''
page('index.html', '오프닝, 서울 | 서울 전시·팝업스토어 일정 모음', '서울에서 지금 진행중이거나 곧 열리는 전시회와 팝업스토어 일정을 한눈에 모아봅니다. 무료 전시부터 인기 브랜드 팝업까지.',
     hero + listing(LIVE) + f'<section class="w"><h2>처음이라면 읽어 보세요</h2>{gl(GUIDE[:5])}<p><a class="btn" href="/guide.html">가이드 모두 보기</a></p><h2>자주 묻는 질문</h2>{F2}</section>', key='home' + ids(LIVE),
     extra=ld({'@context': 'https://schema.org', '@type': 'WebSite', 'name': '오프닝, 서울', 'url': SITE + '/', 'description': '서울에서 지금 열리는 것들', 'inLanguage': 'ko'}) + ld({'@context': 'https://schema.org', '@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': f"{SITE}/e/{e['id']}.html"} for i, e in enumerate(LIVE)]}) + F1)
for path, cat, title, h1, desc, sub in LISTS:
    L = [e for e in LIVE if (e['free'] == 'y' if cat == 'free' else e['c'] == cat)]
    page(path, title, desc, f'<section class="hero one"><div class="w"><p class="eye"><span data-today>{kd(TODAY, 1)}</span> 기준 <span data-live="{cat}">{len(L)}</span>개</p><h1>{h1}</h1><p class="sub">{sub}</p></div></section>' + listing(L, None if cat == 'free' else cat, cat == 'free') + f'<section class="w nar prose"><h2>{LTXT[cat][0]}</h2>' + ''.join(f'<p>{p}</p>' for p in LTXT[cat][1:]) + '</section>', key=path + ids(L) + str(LTXT[cat]), crumb=[])

# ---------- 상세 ----------
BOOK = {'자유': '예약 없이 들어가요', '확인': '입장 방법은 공식 채널에서 확인', '예매': '표를 예매하거나 현장에서 구매', '예약·현장': '예약하거나 현장에서 대기', '예약 필수': '예약 필수, 현장 입장 없음', '현장': '현장에서 바로 입장', '현장 대기': '현장에서 대기 등록', '앱 참여권': '앱에서 참여권 받기'}
from urllib.parse import quote
for e in EV:
    V = e['V']; s = st(e); a = AREA[V['area']]; pr = e['c']
    near = [o for o in LIVE if o is not e and o['V']['area'] == V['area']][:3]; near += [o for o in LIVE if o is not e and o['c'] == e['c'] and o not in near][:3 - len(near)]
    nq = quote(V['addr'] if not V['addr'].endswith('일대') else V['name']); unk = '<span class="gu">안내에서 확인하지 못했어요. 공식 채널을 확인하세요.</span>'
    off = '일월화수목금토'; hours = x(e['h']) if e['h'] else unk; closed = x(e['closed']) if e['closed'] else ('<span class="gu">따로 안내 없음</span>')
    cs = [h for h, b in COURSE if any(l.split('|')[1] == e['id'] for l in b)]
    gd = {'전시': ('museum-manners', '미술관에서 긴장하지 않는 법'), '팝업': ('popup-reservation', '팝업 예약, 처음이라면 이것부터'), '축제': ('winter-lights', '서울 겨울 빛 축제와 연말 마켓 한눈에')}[e['c']]
    body = f'''<div class="w pg"><!--crumb--><div class="ev" data-one="{e['id']}"><div class="prose evh"><div class="{KC[e['c']]}">{pic(e, KC[e['c']])}</div><div class="tags"><span class="gu">{e['c']}</span><span class="gu">{V['gu']}</span><span id="stat" class="st {s[0]}">{s[1]}</span></div><h1>{x(e['n'])}</h1><p class="note" id="ontoday" hidden></p><p class="lead">{x(e['i'])}</p></div>
<aside class="stub {KC[e['c']]}"><div class="a"><p class="d">{' ~ '.join(f'<span class="nb">{t}</span>' for t in e['w'].split(' ~ ')) if ' ~ ' in e['w'] else x(e['w'])}</p>{'<div class="bar"><i></i></div>' if e['s'] and e['e'] else ''}</div><div class="perf"></div><dl><dt>시간</dt><dd>{hours}</dd><dt>쉬는 날</dt><dd>{closed}</dd><dt>요금</dt><dd>{x(e['price'])}</dd><dt>입장</dt><dd>{BOOK[e['book']]}</dd>{f"<dt>관람</dt><dd>{x(e['d'])}</dd>" if e['d'] else ''}<dt>장소</dt><dd>{x(V['name'])}</dd><dt>확인</dt><dd>{REL[e['rel']]}</dd></dl><div class="acts"><button class="btn p" data-save="{e['id']}" aria-pressed="false"><span>저장하기</span></button><a class="btn" href="https://map.naver.com/p/search/{nq}" target="_blank" rel="noopener">길 찾기</a><button class="btn" id="addcal"{' disabled' if s[0] == 'x' else ''}>달력에 추가</button><button class="btn" data-share>공유</button>{f'<a class="btn" href="{V["site"]}" target="_blank" rel="noopener">공식 누리집</a>' if V['site'] else f'<a class="btn" href="https://search.naver.com/search.naver?query={quote(e["n"])}" target="_blank" rel="noopener">네이버 검색</a>'}</div></aside>
<article class="prose evb"><h2>무엇을 볼 수 있나</h2><ul>{''.join(f'<li>{x(t)}</li>' for t in e['see'])}</ul>
<h2>가기 전에 알아 둘 것</h2><p>{x(e['tip'])}</p>{f"<p>{x(e['k'])}</p>" if e['k'] else ''}
<div class="yn"><div><h3>이런 분께 추천해요</h3><p>{x(e['yes'])}</p></div><div><h3>이럴 땐 다시 생각해요</h3><p>{x(e['no'])}</p></div></div>
<h2>가는 길</h2><p>{x(V['addr'])}{'' if V['name'] in V['addr'] else ' (' + x(V['name']) + ')'}. 가까운 역은 {x(V['stn'])}이에요. 걷는 시간은 출발지에 따라 달라 지도에서 확인하는 것이 정확합니다.</p>{f"<p>주차: {x(V['park'])}</p>" if V['park'] else ''}
<p><a href="/area-{a['slug']}.html">{a['name']} 동네 안내</a>{''.join(f', <a href="/courses.html#{h[0]}">{x(h[1])}</a>' for h in cs)}</p>
<h2>확인한 출처</h2><ul class="src">{''.join(f'<li><span>{REL[k][:-3]}</span><a href="{x(u)}" target="_blank" rel="noopener">{x(n)}</a></li>' for n, u, k in e['src'])}</ul><p class="gu">마지막 확인 {kd(e['chk'], 1)}. {'주최 기관이나 브랜드의 공식 안내를 확인했어요.' if e['rel'] == 'o' else '언론 보도로 확인했어요.' if e['rel'] == 'p' else '모음글만 확인한 일정이에요. 가기 전에 공식 채널을 한 번 더 보세요.'} <a href="/contact.html">틀린 정보 알리기</a></p></article></div>
<h2>함께 볼 만한 일정</h2><div class="grid">{''.join(card(o) for o in near)}</div><p>처음이라면 <a href="/guide-{gd[0]}.html">{gd[1]}</a>을 먼저 읽어 보세요.</p></div>
<dialog id="dlg-cal" aria-labelledby="ch"><h2 id="ch">언제 갈까요?</h2><p class="gu">달력에 하루 일정으로 들어가고, 전날 오전 9시에 알려 줘요.</p><label for="cd">방문 날짜</label><input type="date" id="cd"><button class="btn p" id="mkics">달력 파일 만들기</button> <button class="btn" data-close>닫기</button></dialog>'''.replace('이것부터</a>을', '이것부터</a>를').replace('한눈에</a>을', '한눈에</a>를')
    j = {'@context': 'https://schema.org', '@type': 'ExhibitionEvent' if e['c'] == '전시' else 'Festival' if e['c'] == '축제' else 'Event', 'name': e['n'], 'description': e['i'], 'startDate': e['s'], 'eventStatus': 'https://schema.org/EventScheduled', 'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode', 'image': f"{SITE}/assets/og/{e['id']}.jpg", 'url': f"{SITE}/e/{e['id']}.html", 'location': {'@type': 'Place', 'name': V['name'], 'address': {'@type': 'PostalAddress', 'streetAddress': V['addr'], 'addressLocality': '서울', 'addressCountry': 'KR'}}}
    if e['e']: j['endDate'] = e['e']
    if e['free'] == 'y': j['isAccessibleForFree'] = True
    if e['m']: j['offers'] = {'@type': 'Offer', 'price': e['m'], 'priceCurrency': 'KRW', 'url': e['src'][0][1]}
    when = f"{e['w']}, {V['name']}. "
    page(f"e/{e['id']}.html", f"{e['n']} | 기간·요금·입장 방법 | 오프닝, 서울", (when + e['i'])[:150], body, og=e['id'], crumb=[({'전시': '전시', '팝업': '팝업', '축제': '축제·마켓'}[pr], {'전시': '/exhibitions.html', '팝업': '/popups.html', '축제': '/festivals.html'}[pr])], extra=ld(j) if e['s'] else '', key=json.dumps({k: v for k, v in e.items() if k != 'V'} | V, ensure_ascii=False))

# ---------- 가이드, 동네, 코스 ----------
def md(b):
    o = []; ul = False
    for l in b:
        if l.startswith('- '):
            if not ul: o.append('<ul>'); ul = True
            o.append('<li>' + x(l[2:]) + '</li>'); continue
        if ul: o.append('</ul>'); ul = False
        o.append(f'<h2>{x(l[3:])}</h2>' if l.startswith('## ') else f'<p>{x(l)}</p>')
    return ''.join(o) + ('</ul>' if ul else '')
for i, (h, b) in enumerate(GUIDE):
    tag = {'팝업': '팝업', '전시': '전시', '계절': '축제', '사진': '축제'}.get(h[2]); rel = [e for e in LIVE if (e['c'] == tag if tag else ('아이와' if h[0] == 'with-kids' else '데이트' if h[0] == 'date-course' else '혼자' if h[0] == 'solo-visit' else '실내') in e['tags'])]
    if h[0] == 'free-exhibitions': rel = [e for e in LIVE if e['free'] == 'y' and e['c'] == '전시']
    if h[0] == 'monday': rel = [e for e in LIVE if 1 not in e['off'] and e['h'] and e['c'] == '전시']
    page(f'guide-{h[0]}.html', f'{h[1]} | 오프닝, 서울', h[3], f'<article class="w pg nar prose"><!--crumb--><h1>{x(h[1])}</h1>{md(b)}</article><section class="w"><h2>지금 가 볼 만한 곳</h2><div class="grid">{"".join(card(e) for e in rel[:3])}</div><h2>이어서 읽기</h2>{gl([GUIDE[(i + k) % len(GUIDE)] for k in (1, 2, 3)])}</section>',
         crumb=[('가이드', '/guide.html')], key=str((h, b)), extra=ld({'@context': 'https://schema.org', '@type': 'Article', 'headline': h[1], 'description': h[3], 'author': {'@type': 'Organization', 'name': '오프닝, 서울'}, 'image': f'{SITE}/assets/og/default.jpg', 'inLanguage': 'ko'}))
grp = {}
for g in GUIDE: grp.setdefault(g[0][2], []).append(g)
page('guide.html', '전시·팝업 관람 가이드 | 오프닝, 서울', '팝업 예약, 무료 전시 찾는 법, 사진, 아이와 가기까지 처음 가는 사람을 위한 안내를 모았습니다.', '<div class="w pg nar"><!--crumb--><h1>관람 가이드</h1><p class="sub">처음 가는 분도 헤매지 않도록, 출발 전에 읽기 좋은 글을 모았습니다.</p>' + ''.join(f'<h2>{k}</h2>{gl(v)}' for k, v in grp.items()) + '<h2>도구</h2><ul class="list"><li><a href="/checklist.html"><b>방문 전 체크리스트</b><span>누르면 저장되는 열 가지 확인</span></a></li><li><a href="/glossary.html"><b>쉬운 용어 설명</b><span>웨이팅, 도슨트, 회차가 무슨 뜻인지</span></a></li></ul></div>', crumb=[], key=str([g[0] for g in GUIDE]))
cnt = lambda s: sum(e['V']['area'] == s for e in LIVE)
page('areas.html', '동네별 전시·팝업 | 오프닝, 서울', '성수, 홍대, 잠실, 광화문 등 동네별로 지금 열리는 전시와 팝업을 봅니다.', '<div class="w pg nar"><!--crumb--><h1>동네별로 보기</h1><p class="sub">한 동네만 정하면 하루에 두세 곳을 걸어서 볼 수 있어요.</p><ul class="list">' + ''.join(f'<li><a href="/area-{s}.html"><b>{a["name"]} {cnt(s)}개</b><span>{a["one"]}</span></a></li>' for s, a in AREA.items()) + '</ul></div>', crumb=[], key='areas' + str(AREA))
for s, a in AREA.items():
    L = [e for e in LIVE if e['V']['area'] == s]; C = [h for h, b in COURSE if any(l.split('|')[1] in BY and BY[l.split('|')[1]]['V']['area'] == s for l in b)]
    page(f'area-{s}.html', f"{a['name']} 전시·팝업 일정 | 오프닝, 서울", f"{a['one']}. {a['name']}에서 지금 볼 수 있는 전시와 팝업, 걷는 요령을 안내합니다.", f'<div class="w pg"><!--crumb--><div class="nar prose"><h1>{a["name"]}</h1><p class="lead">{a["one"]}</p>{md(a["body"])}<p>가까운 역: {a["stn"]}</p>' + (f'<p>코스: ' + ', '.join(f'<a href="/courses.html#{h[0]}">{x(h[1])}</a>' for h in C) + '</p>' if C else '') + f'</div><h2>지금 볼 수 있는 일정</h2><div class="grid">{"".join(card(e) for e in L)}</div></div>', crumb=[('동네별', '/areas.html')], key=str(a) + ids(L))
def step(l):
    t, i, d = l.split('|'); e = BY.get(i)
    return f'<li><time>{t}</time><div>' + (f'<a href="/e/{i}.html"><b>{x(e["n"])}</b></a>' + (' <span class="st x">끝난 일정이라 다른 곳으로 바꿔 주세요</span>' if st(e)[0] == 'x' else '') if e else '') + f'<p>{x(d)}</p></div></li>'
page('courses.html', '전시·팝업 반나절 코스 | 오프닝, 서울', '가까운 전시와 팝업, 축제를 시간 순서대로 묶은 서울 나들이 코스입니다.', '<div class="w pg nar"><!--crumb--><h1>걸어서 잇는 코스</h1><p class="sub">가까운 일정끼리 시간 순서로 묶었습니다. 식사와 이동 시간은 넉넉히 잡았어요.</p><p class="note">직접 걸어 본 기록이 아니라 운영시간과 위치를 맞춰 짠 계획이에요. 대기가 길면 순서를 바꾸세요.</p>' + ''.join(f'<h2 id="{h[0]}">{x(h[1])}</h2><p>{x(h[2])}. {x(h[3])}. {x(h[4])}에게 어울려요.</p><ol class="step">{"".join(step(l) for l in b)}</ol>' for h, b in COURSE) + '</div>', crumb=[], key=str(COURSE))

# ---------- 도구 ----------
page('calendar.html', '전시·팝업 달력 | 오프닝, 서울', '날짜를 누르면 그날 서울에서 볼 수 있는 전시와 팝업이 나오는 달력입니다.', '<div class="w pg"><!--crumb--><h1>달력으로 보기</h1><p class="sub">날짜를 누르면 쉬는 날을 뺀 그날의 일정이 나와요.</p><div class="chd"><h2 id="ym"></h2><button class="btn" data-mv="-1">이전 달</button><button class="btn" data-mv="1">다음 달</button></div><table class="cal"><thead><tr>' + ''.join(f'<th scope="col">{c}</th>' for c in '일월화수목금토') + '</tr></thead><tbody id="cal"></tbody></table><h2 id="day" aria-live="polite"></h2><p class="gu" id="dnote"></p><div class="grid" id="dlist"></div></div>', crumb=[], key='calendar1')
geo = json.load(open(B + '/content/gu.json')); W, H = 1000, 830; x0, x1, y0, y1 = 126.76, 127.19, 37.425, 37.705
px = lambda lo, la: (round((lo - x0) / (x1 - x0) * W, 1), round((y1 - la) / (y1 - y0) * H, 1))
gp = ''.join('<path class="g" d="' + ''.join('M' + ' '.join('%s,%s' % px(*q) for q in ring) + 'z' for ring in g) + f'"><title>{n}</title></path>' for n, g in geo.items())
rv = 'M' + ' '.join('%s,%s' % px(*q) for q in RIVER)
OFF = {'jongno': (0, -22), 'junggu': (34, 14), 'etc': (0, 0)}; pins = ''
for s, a in AREA.items():
    if s == 'etc': X, Y = px(127.0668, 37.6407)
    else: X, Y = px(a['lng'], a['lat']); X += OFF.get(s, (0, 0))[0]; Y += OFF.get(s, (0, 0))[1]
    nm = a['name'] if s != 'etc' else '노원·사당·금천·마곡'
    pins += f'<g class="pn" data-a="{s}" data-n="{a["name"]}" role="button" tabindex="0" aria-pressed="false" aria-label="{nm} 일정 보기"><circle cx="{X:.0f}" cy="{Y:.0f}" r="22"/><text class="ct" x="{X:.0f}" y="{Y + 5:.0f}">{cnt(s)}</text><text class="nm" x="{X:.0f}" y="{Y + (40 if s != "jongno" else -30):.0f}">{nm}</text></g>'
page('map.html', '지도로 보는 전시·팝업 | 오프닝, 서울', '서울 지도에서 동네를 누르면 지금 열리는 전시와 팝업을 볼 수 있습니다.', f'<div class="w pg"><!--crumb--><h1>지도로 보기</h1><p class="sub">동그라미를 누르면 그 동네 일정이 아래에 나와요. 숫자는 지금 볼 수 있는 일정 수입니다.</p><svg class="map" id="map" viewBox="0 0 {W} {H}" role="group" aria-label="서울 동네 지도">{gp}<path class="rv" d="{rv}"/>{pins}</svg><p class="gu">위치는 동네를 대표하는 자리로 표시했어요. 정확한 길은 일정 페이지의 길 찾기를 눌러 확인하세요. 구 경계: 통계청 자료(southkorea/seoul-maps).</p><h2 id="mt" aria-live="polite"></h2><div class="grid" id="mlist"></div></div>', crumb=[], key='map1')
def q(n, t, o): return f'<fieldset><legend>{t}</legend><div class="opt">' + ''.join(f'<label><input type="radio" name="{n}" value="{v}"{" checked" if i == 0 else ""}><span>{l}</span></label>' for i, (v, l) in enumerate(o)) + '</div></fieldset>'
page('pick.html', '오늘 어디 갈까? | 오프닝, 서울', '언제, 누구와, 예산 세 가지 질문에 답하면 서울 전시와 팝업 세 곳을 골라 줍니다.', '<div class="w pg"><!--crumb--><div class="nar"><h1>오늘 어디 갈까?</h1><p class="sub">세 가지만 고르면 지금 열린 일정 중 세 곳을 골라 드려요.</p><form class="qz" id="qz">' + q('when', '언제 가나요?', [('today', '오늘'), ('week', '이번 주말'), ('next', '일주일 뒤')]) + q('who', '누구와 가나요?', [('혼자', '혼자'), ('데이트', '연인·친구'), ('아이와', '아이와')]) + q('money', '한 사람 예산은요?', [('any', '상관없어요'), ('free', '무료만'), ('20', '2만 원까지')]) + '<button class="btn p">골라 주세요</button></form></div><section id="qres" hidden><h2 id="qt" aria-live="polite"></h2><div class="grid" id="qr"></div></section></div>', crumb=[], key='pick1')
page('my.html', '저장한 일정 | 오프닝, 서울', '저장한 전시와 팝업, 다녀온 곳, 메모를 모아 봅니다.', '<div class="w pg nar"><!--crumb--><h1>저장한 일정</h1><p class="sub" id="mysum"></p><div class="empty" id="mynone"><h3>아직 저장한 일정이 없어요</h3><p>일정 카드의 책갈피를 누르면 여기에 모여요. 한 번 저장한 일정은 인터넷이 끊겨도 열립니다.</p><a class="btn p" href="/#list">일정 보러 가기</a></div><ul class="list my" id="my"></ul><p class="note" id="mytools" hidden>저장 내용은 이 기기의 브라우저에만 남아요. 브라우저 기록을 지우면 함께 사라집니다.</p><h2>앱처럼 쓰기</h2><p class="sub">아이폰은 사파리의 공유 버튼에서 \'홈 화면에 추가\'를, 안드로이드는 크롬 메뉴에서 \'홈 화면에 추가\'를 누르세요.</p><button class="btn p" data-install hidden>지금 설치하기</button></div>', index=False, crumb=[])
page('checklist.html', '방문 전 체크리스트 | 오프닝, 서울', '전시와 팝업에 가기 전에 확인할 열 가지. 누르면 이 기기에 저장됩니다.', '<div class="w pg nar"><!--crumb--><h1>방문 전 체크리스트</h1><p class="sub">누른 내용은 이 기기에 저장돼요. 다음 나들이 전에 지우고 다시 쓰세요.</p><ul class="chk">' + ''.join(f'<li><label><input type="checkbox"><span>{x(c)}</span></label></li>' for c in CHK) + '</ul><button class="btn" id="chkreset">모두 지우기</button><p>왜 필요한지 궁금하면 <a href="/guide-check-before-go.html">헛걸음하지 않는 5분 확인법</a>을 읽어 보세요.</p></div>', crumb=[('가이드', '/guide.html')])
page('glossary.html', '전시·팝업 쉬운 용어 설명 | 오프닝, 서울', '웨이팅, 회차, 도슨트, 얼리버드처럼 전시와 팝업에서 자주 쓰는 말을 쉽게 풀었습니다.', '<div class="w pg nar"><!--crumb--><h1>쉬운 용어 설명</h1><table class="tbl"><tbody>' + ''.join(f'<tr><th scope="row"><b>{x(a)}</b></th><td>{x(b)}</td></tr>' for a, b in GLO) + '</tbody></table></div>', crumb=[('가이드', '/guide.html')])
rows = [(e['n'], e['c'], e['V']['gu'], e['s'], e['e'], e['V']['name'], e['id']) for e in OLD] + [(*r, '') for r in ENDED]; rows.sort(key=lambda r: r[4], reverse=True)
page('archive.html', '지난 일정 | 오프닝, 서울', '서울에서 열렸던 전시와 팝업의 기록입니다.', '<div class="w pg"><!--crumb--><h1>지난 일정</h1><p class="sub">끝난 전시와 팝업을 기록으로 남겨 둡니다. 비슷한 시기에 다시 열리는 행사를 짐작할 때 참고하세요.</p><table class="tbl"><thead><tr><th>이름</th><th>분류</th><th>끝난 날</th><th>장소</th></tr></thead><tbody>' + ''.join('<tr><td>' + (f'<a href="/e/{r[6]}.html">{x(r[0])}</a>' if r[6] else x(r[0])) + f'</td><td>{r[1]}</td><td>{kd(r[4], 1)}</td><td>{r[2]} {x(r[5])}</td></tr>' for r in rows) + '</tbody></table></div>', crumb=[], index=False)
if SEOUL: page('city.html', '서울시 문화행사 | 오프닝, 서울', '서울 열린데이터광장의 전시·축제 정보를 매일 새로 받아 보여 줍니다.', f'<div class="w pg"><!--crumb--><h1>서울시 문화행사</h1><p class="sub">서울시가 공개한 전시·축제 {len(SEOUL)}건을 마감이 가까운 순서로 보여 줍니다. 자세한 내용은 주최 측 누리집에서 확인하세요.</p><table class="tbl"><tbody>' + ''.join(f'<tr><td><a href="{x(r["u"])}" target="_blank" rel="noopener">{x(r["t"])}</a><br><span class="gu">{x(r["g"])} {x(r["p"])}</span></td><td>{kd(r["s"])} ~ {kd(r["e"])}<br>{x(r["f"])}</td></tr>' for r in SEOUL) + '</tbody></table><p class="gu">자료: 서울특별시 열린데이터광장 \'서울시 문화행사 정보\', 공공누리 제1유형(출처표시).</p></div>', crumb=[], index=False)
elif os.path.exists(R + '/city.html'): os.remove(R + '/city.html')

# ---------- 정책과 오류 화면 ----------
for path, title, desc, h1, body in LEGAL: page(path, title, desc, f'<div class="w pg nar prose"><!--crumb--><h1>{h1}</h1>{body}</div>', crumb=[])
page('404.html', '페이지를 찾을 수 없어요 | 오프닝, 서울', '주소가 바뀌었거나 없는 페이지입니다.', f'<div class="w pg"><h1>페이지를 찾을 수 없어요</h1><p class="sub">일정이 끝나 옮겨졌거나 주소가 잘못됐을 수 있어요. 이름으로 찾아보세요.</p><form class="srch" action="/"><input name="q" type="search" aria-label="일정 찾기" placeholder="이름, 동네, 브랜드"><button class="btn p">찾기</button></form><h2>곧 끝나는 일정</h2><div class="grid">{"".join(card(e) for e in LIVE[:3])}</div></div>', index=False)
page('offline.html', '인터넷 연결이 끊겼어요 | 오프닝, 서울', '저장한 일정은 인터넷 없이도 볼 수 있습니다.', '<div class="w pg nar"><h1>인터넷 연결이 끊겼어요</h1><p class="sub">저장한 일정과 최근에 연 페이지는 그대로 볼 수 있어요.</p><a class="btn p" href="/my.html">저장한 일정 보기</a></div>', index=False)

# ---------- 부속 파일 ----------
json.dump(NEW, open(DF, 'w'), indent=0, sort_keys=True)
open(R + '/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{NEW[u][1]}</lastmod></url>\n' for u in MAP) + '</urlset>\n')
core = ['/', '/offline.html', '/my.html', '/calendar.html', CSS, JS, DJ, '/assets/art.svg'] + sorted('/assets/fonts/' + os.path.basename(f) for f in glob.glob(R + '/assets/fonts/*.woff2'))
open(R + '/sw.js', 'w', encoding='utf-8').write(rd('static/sw.js').replace('__V__', hashlib.md5((''.join(core) + ids(LIVE)).encode()).hexdigest()[:8]).replace('__CORE__', json.dumps(core)))
open(R + '/manifest.webmanifest', 'w', encoding='utf-8').write(json.dumps(dict(name='오프닝, 서울', short_name='오프닝, 서울', start_url='/', scope='/', display='standalone', lang='ko', background_color='#14151b', theme_color='#14151b', icons=[dict(src=f'/assets/icon-{s}.png', sizes=f'{s}x{s}', type='image/png', purpose=p) for s in (192, 512) for p in ('any', 'maskable')]), ensure_ascii=False))
open(R + '/llms.txt', 'w', encoding='utf-8').write(LLMS + '\n## 지금 볼 수 있는 일정\n' + ''.join(f"- [{e['n']}]({SITE}/e/{e['id']}.html): {e['c']}, {V}, {e['w']}, {e['price']}\n" for e in LIVE for V in [e['V']['name']]) + '\n## 가이드\n' + ''.join(f'- [{h[1]}]({SITE}/guide-{h[0]}.html): {h[3]}\n' for h, _ in GUIDE))
open(R + '/vercel.json', 'w').write(json.dumps({'redirects': [{'source': '/index.html', 'destination': '/', 'permanent': True}], 'headers': [{'source': '/assets/fonts/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=31536000, immutable'}]}, {'source': '/sw.js', 'headers': [{'key': 'Cache-Control', 'value': 'no-cache'}]}]}, indent=2))
json.dump([dict(id='default', t='지금, 서울에서 열려 있는 것들', sub='서울 전시·팝업스토어 일정 모음', c='fe', a='lantern', b=0, cat='')] + [dict(id=e['id'], t=e['n'], sub=f"{e['w']}", c=KC[e['c']], a=e['art'], b=e['bg'], cat=e['c'] + '  ' + e['V']['gu']) for e in EV], open(B + '/og.json', 'w'), ensure_ascii=False)
print(f'{TODAY} 일정 {len(LIVE)}개(끝남 {len(OLD)}), sitemap {len(MAP)}, 무료 {sum(e["free"] == "y" for e in LIVE)}')
