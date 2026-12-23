# 스마트농업 총론 · 최신 동향 아카이브 (`/briefs/`)

해외 스마트팜·우주농업 최신 연구와 동향을 **블로그 글 형식**으로 매일 쌓는 정적 아카이브.
제목은 「스마트농업 총론 · 최신 동향 아카이브」이며, 프로필 페이지(`../index.html`)와는 서로 링크하지 않는다(상·하단 `Back to Profile` 링크 없음).
`index.html`이 `briefs.json`을 불러와 글 목록(카드)과 본문 뷰를 렌더링하고,
`feed.xml`(RSS 2.0)은 같은 JSON에서 `build_feed.py`로 생성한다.

- 목록 화면: 제목 · 날짜 · `[Ch.XX]` 장 태그 · 도입 리드(`lead`, 2~3줄) · 읽는 시간 · `글 읽기 →`
- 글 화면: `#post-{id}` 해시로 열린다(브라우저 뒤로가기·링크 공유 지원). 본문은 아래 3개 섹션을 순서대로 보여 준다.
  1. **왜 이 소식이 중요한가** (배경과 문제의식) → `type: "why"`
  2. **핵심 내용과 주요 수치** (연구·기술 디테일) → `type: "detail"`
  3. **교과서 「스마트농업 총론」 `[Ch.XX]`와의 연결고리 & 현장 시사점** → `type: "link"`
  그 아래 **원문 출처 링크**와 **`공유용 요약 복사` 버튼**이 붙는다.
- 상단 필터는 **2단 구조**다. 1줄은 `전체` + `1부~7부` 칩 8개뿐이고(7부 29장 부 구성은 `smartfarm-textbook/TOC.md` 기준: 1부 1~4장 · 2부 5~8장 · 3부 9~12장 · 4부 13~16장 · 5부 17~21장 · 6부 22~25장 · 7부 26~29장), 기본 `전체` 상태에서는 2번째 줄이 숨겨진다. 부를 누르면 그 부에 속한 글이 필터링되면서 바로 아래 2번째 줄에 `N부 전체` + 그 부 소속 장 중 글이 있는 장 칩(`Ch.XX ...`)이 열린다. 글이 0건인 부는 비활성(0)으로 표시한다.
- 장 칩을 누르면 `#Ch.19`처럼 장 코드 해시(기존 위키독스 딥링크 호환)로 좁혀지고, `#Ch.19`로 직접 열거나 카드·본문의 `[Ch.19]` 칩을 누르면 해당 부가 자동으로 선택되며 하위 장 줄이 함께 켜진다. 부만 선택한 상태의 해시는 `#P5`다. 검색은 제목·리드·본문·요약·태그를 모두 훑는다.
- 검색 노출 차단: `index.html`에 `<meta name="robots" content="noindex, nofollow">`, 루트 `robots.txt`에 `Disallow: /briefs/`.
  프로필 비연결: 메인 이력서(`../index.html`)에는 이 페이지로 가는 링크가 없고, 이 페이지 상단·하단에도 프로필로 돌아가는 링크(`Back to Profile`)를 두지 않는다.

## 매일 브리핑 항목 추가 (자동화용 절차)

1. `briefs/briefs.json`의 `"briefs"` 배열 **맨 앞**에 아래 템플릿대로 블로그 글 항목 하나를 추가한다.
   - 반드시 `/workspace/smartfarm-archive/`의 실제 브리핑·아카이브 원문 내용으로 쓴다.
   - 원문에 없는 수치는 절대 지어내지 않는다. 한계·주의(논평 여부, 시험 세트 크기 등)도 함께 적는다.
2. 새 장(章)을 쓰면 `"chapters"`에 `"Ch.XX": {"short": "...", "title": "...", "en": "..."}`를 추가한다.
   (교과서 「스마트농업 총론」 7부 29장 목차 기준: `smartfarm-archive/스마트농업-교과서-상세목차.md`)
3. `python3 briefs/build_feed.py`를 실행해 `briefs/feed.xml`을 다시 만든다.
4. `meta.updated`를 오늘 날짜로 바꾸고 커밋·푸시한다.

    git add briefs && git commit -m "briefs: add 2026-12-24 issue" && git push origin main

`index.html`은 수정할 필요가 없다 (`briefs.json`만 읽는다).

### 항목 템플릿 (블로그 글 형식)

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
  "lead": "목록 카드에 보이는 도입 리드 문단 2~3줄. 왜 이 글이 중요한지가 드러나게.",
  "summary": ["공유용 요약 1줄", "공유용 요약 2줄", "공유용 요약 3줄"],
  "article": [
    {
      "type": "why",
      "heading": "왜 이 소식이 중요한가",
      "paragraphs": ["배경과 문제의식 문단 1", "문단 2"]
    },
    {
      "type": "detail",
      "heading": "핵심 내용과 주요 수치",
      "paragraphs": ["연구 설계·방법 설명 문단"],
      "bullets": ["원문 보고 수치 1", "원문 보고 수치 2"]
    },
    {
      "type": "link",
      "heading": "교과서 「스마트농업 총론」 [Ch.XX]와의 연결고리 & 현장 시사점",
      "paragraphs": ["어느 장·절과 어떻게 연결되는지, 현장 시사점"],
      "bullets": ["선택 사항: 코드·데이터 링크 등"]
    }
  ],
  "tags": ["표시용 태그", "2D LiDAR"],
  "hashtags": ["스마트농업", "공백없는해시태그"]
}
```

- `chapters`: 첫 항목이 대표 장(필터 칩 기준), 나머지는 관련 장. 코드만 쓰고 표시 이름은 `chapters`에서 가져온다.
- `id`: 고유 slug. 글 주소 앵커는 `#post-<id>`다(장 필터 해시는 `#Ch.19`).
- `lead`: 목록 카드의 리드 문단이자 본문 첫머리의 강조 문단. 2~3줄(대략 120~220자).
- `article`: 세 섹션의 순서는 화면에 쓰인 그대로 `why → detail → link`. `heading`을 생략하면 `type`으로 기본 제목을 붙인다.
  각 섹션은 `paragraphs`(문단 배열)와 `bullets`(불릿 배열, 선택)를 가질 수 있다.
  불릿 안의 URL은 글 화면에서 자동으로 링크가 된다.
- `summary`: `공유용 요약 복사` 버튼과 RSS 요약에 들어가는 3줄 핵심 요약.
- `hashtags`: 공백·기호 없이. `공유용 요약 복사` 문구 끝에 붙는다.

## 파일

- `index.html` — 글 목록(장별 필터 칩·검색) + 블로그 본문 뷰(해시 라우팅 `#post-{id}`) (브라우저에서 `briefs.json` fetch)
- `briefs.json` — 데이터 원본 (source of truth)
- `feed.xml` — RSS 2.0 피드 (자동 생성, `content:encoded`에 본문 포함)
- `build_feed.py` — `python3 build_feed.py` 로 `feed.xml` 재생성 (표준 라이브러리만 사용)
- `../robots.txt` — `/briefs/` 크롤링 차단
