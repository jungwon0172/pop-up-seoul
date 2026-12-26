# 오프닝, 서울

HTML을 직접 고치지 마세요. 매일 자동으로 다시 만들어지면서 사라집니다. `build/content/`의 글을 고친 뒤 다시 만듭니다.

```
python3 build/build.py    # 모든 페이지 만들기 (설치할 것 없음)
node build/og.js          # 새 일정의 공유 이미지 만들기 (playwright 필요)
python3 build/check.py    # 점검
```

- `content/events.txt` 일정. 맨 위에 쓰는 법이 있습니다. 끝난 일정은 지우지 않아도 자동으로 '지난 일정'으로 옮겨집니다.
- `content/venues.txt` 장소, `areas.txt` 동네, `guides.txt` 가이드, `courses.txt` 코스, `glossary.txt` 용어, `checklist.txt` 체크리스트
- `pages.py` 소개·약관·목록 설명, `static/` 화면 모양과 동작, `art.py` 그림
- `.github/workflows/daily.yml` 이 매일 0시 10분(서울)에 다시 만듭니다. 저장소 Settings > Secrets and variables > Actions 에 `SEOUL_API_KEY`(서울 열린데이터광장 인증키)를 넣으면 서울시 전시·축제도 매일 받아 `/city.html`에 보여 줍니다. 키가 없으면 이 부분만 건너뜁니다.
- 글꼴은 쓰인 글자만 담았습니다. 새 글자가 다르게 보이면 `build/fonts.py`를 돌리세요.
