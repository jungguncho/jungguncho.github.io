# Daily Smart Farm Brief (`/briefs/`)

시범 뉴스 피드. 정적 페이지 `index.html`이 `briefs.json`을 불러와 카드를 렌더링하고,
`feed.xml`(RSS 2.0)은 같은 JSON에서 `build_feed.py`로 생성한다.

## 매일 브리핑 항목 추가 (자동화용 절차)

1. `briefs/briefs.json`의 `"briefs"` 배열 **맨 앞**에 아래 템플릿대로 항목 하나를 추가한다.
2. 새 장(章)을 쓰면 `"chapters"`에 `"Ch.XX": {"short": "...", "title": "...", "en": "..."}`를 추가한다.
   (교과서 「스마트농업 총론」 7부 29장 목차 기준: `smartfarm-archive/스마트농업-교과서-상세목차.md`)
3. `python3 briefs/build_feed.py`를 실행해 `briefs/feed.xml`을 다시 만든다.
4. `meta.updated`를 오늘 날짜로 바꾸고 커밋·푸시한다.

    git add briefs && git commit -m "briefs: add 2026-12-24 issue" && git push origin main

`index.html`은 수정할 필요가 없다 (`briefs.json`만 읽는다).

### 항목 템플릿

```json
{
  "id": "YYYY-MM-DD-short-slug",
  "date": "YYYY-MM-DD",
  "issue": 9,
  "chapters": ["Ch.19", "Ch.18"],
  "title": "한국어 제목 — 핵심 수치 포함",
  "title_en": "Original paper / article title",
  "source": "Journal 16(24):2792 · MDPI · 2026-12-18",
  "url": "https://doi.org/...",
  "summary": ["핵심 1줄", "핵심 2줄", "핵심 3줄"],
  "tags": ["표시용 태그", "2D LiDAR"],
  "hashtags": ["스마트농업", "공백없는해시태그"]
}
```

- `chapters`: 첫 항목이 대표 장(필터 칩 기준), 나머지는 관련 장. 코드만 쓰고 표시 이름은 `chapters`에서 가져온다.
- `id`: 고유 slug. 항목 앵커(`#<id>`)에 쓰인다. 필터 해시는 `#Ch.19`처럼 장 코드를 쓴다.
- `hashtags`: 공백·기호 없이. 카드의 `3줄 요약 복사` 버튼 문구 끝에 붙는다.

## 파일

- `index.html` — 장별 필터 칩 · 검색 · 카드 렌더링 (브라우저에서 `briefs.json` fetch)
- `briefs.json` — 데이터 원본 (source of truth)
- `feed.xml` — RSS 2.0 피드 (자동 생성)
- `build_feed.py` — `python3 build_feed.py` 로 `feed.xml` 재생성 (표준 라이브러리만 사용)
