#!/usr/bin/env python3
"""깨진 링크, 태그, 제목 점검: python3 build/check.py"""
import glob, os, re, sys, json
from html.parser import HTMLParser
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []; seen = {}
T = {'index.html': '오프닝, 서울 | 서울 전시·팝업스토어 일정 모음', 'exhibitions.html': '서울 전시 일정 모음 | 오프닝, 서울', 'popups.html': '서울 팝업스토어 일정 모음 | 오프닝, 서울', 'free.html': '서울 무료 전시·팝업 모음 | 오프닝, 서울', 'about.html': '소개 | 오프닝, 서울', 'contact.html': '문의 | 오프닝, 서울', 'privacy.html': '개인정보처리방침 | 오프닝, 서울', 'terms.html': '이용약관 | 오프닝, 서울'}
VOID = set('meta link br input img hr path circle rect ellipse use'.split())
class P(HTMLParser):
    def __init__(s): super().__init__(); s.st = []; s.err = []
    def handle_starttag(s, t, a):
        if t not in VOID: s.st.append(t)
    def handle_startendtag(s, t, a): pass
    def handle_endtag(s, t):
        if t in VOID: return
        if not s.st or s.st[-1] != t: s.err.append(t)
        else: s.st.pop()
F = [f for f in glob.glob(R + '/*.html') + glob.glob(R + '/e/*.html') if 'google36' not in f]
for f in F:
    n = os.path.relpath(f, R); h = open(f, encoding='utf-8').read()
    if h.count('naver-site-verification') != 1 or '3532e4aaf9fe01cacf57bff0d0c0d1e66beb4225' not in h: bad.append((n, '네이버 태그'))
    if h.count('<h1') != 1: bad.append((n, 'h1 개수'))
    t = re.search('<title>(.*?)</title>', h)[1]
    if t in seen: bad.append((n, '같은 제목', seen[t]))
    seen[t] = n
    if n in T and T[n] != t: bad.append((n, '제목이 바뀜', t))
    if '0000000000' in h: bad.append((n, '가짜 광고칸'))
    p = P(); p.feed(h)
    if p.err or p.st: bad.append((n, '태그 짝', p.err[:3], p.st[:3]))
    i = re.findall(r'\bid="([^"]+)"', h)
    if len(i) != len(set(i)): bad.append((n, 'id 중복'))
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S): json.loads(j)
    for u in re.findall(r'(?:href|src)="(/[^"]*)"', h):
        q = u.split('?')[0]; a = q.split('#')[1] if '#' in q else ''; q = q.split('#')[0]; g = R + ('/index.html' if q == '/' else q)
        if not os.path.exists(g): bad.append((n, '없는 링크', u))
        elif a and '.svg' not in q and f'id="{a}"' not in open(g, encoding='utf-8').read(): bad.append((n, '없는 위치', u))
    m = re.search(r'assets/og/([\w-]+)\.jpg', h)
    if not os.path.exists(f'{R}/assets/og/{m[1]}.jpg'): bad.append((n, '공유 이미지 없음 (node build/og.js)'))
print(len(F), '쪽 점검,', '문제 없음' if not bad else ''); [print(*b) for b in bad]; sys.exit(bool(bad))
