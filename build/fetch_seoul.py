#!/usr/bin/env python3
"""서울 열린데이터광장 '서울시 문화행사 정보'(공공누리 1유형)에서 전시·축제를 받아 build/content/seoul.json 에 저장한다.
인증키는 환경변수 SEOUL_API_KEY 로만 받는다. 키가 없으면 아무 일도 하지 않는다."""
import datetime, json, os, re, sys, urllib.request
key = os.environ.get('SEOUL_API_KEY', '').strip()
if not key: print('SEOUL_API_KEY 가 없어 건너뜁니다'); sys.exit(0)
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date().isoformat()
rows, start, total = [], 1, 1
while start <= total and start < 8000:
    url = f'http://openapi.seoul.go.kr:8088/{key}/json/culturalEventInfo/{start}/{start + 999}/'
    try: d = json.load(urllib.request.urlopen(url, timeout=60)).get('culturalEventInfo')
    except Exception as e: sys.exit('받지 못했습니다: ' + type(e).__name__)   # 주소에 키가 들어 있어 오류 내용을 그대로 찍지 않는다
    if not d: sys.exit('응답에 자료가 없습니다. 인증키를 확인하세요')
    total = d['list_total_count']; rows += d['row']; start += 1000
seen, out = set(), []
for r in rows:
    if not re.search('전시|축제', r.get('CODENAME') or ''): continue
    s, e = (r.get('STRTDATE') or '')[:10], (r.get('END_DATE') or '')[:10]
    t = re.sub(r'\s+', ' ', r.get('TITLE') or '').strip(); link = (r.get('HMPG_ADDR') or r.get('ORG_LINK') or '').strip()
    if not (s and e and t and link.startswith('http')) or e < today or t in seen: continue
    seen.add(t); out.append(dict(t=t, c='전시' if '전시' in r['CODENAME'] else '축제', g=r.get('GUNAME') or '', p=(r.get('PLACE') or '').strip(), s=s, e=e, f=(r.get('IS_FREE') or '').strip(), u=link))
out.sort(key=lambda x: (x['e'], x['t']))
json.dump(out[:300], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'content', 'seoul.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out), '건 저장')
