# 포트폴리오 생성기 (객체지향프로그래밍 2차 과제)

1차 과제의 GitHub Pages 포트폴리오를 **Python 객체지향 프로그램이 데이터를 검증하고 HTML을 생성하는 구조**로 개선했습니다.

| | 주소 |
|---|---|
| 개선 후 페이지 (생성 결과) | https://songsuhan04.github.io/portfolio-oop/ |
| 개선 전 페이지 (1차 원본 사본) | https://songsuhan04.github.io/portfolio-oop/before/ |
| 전후 코드 비교 | https://github.com/songsuhan04/portfolio-oop/compare/1fe02a0...main |

첫 커밋 `1fe02a0`이 1차 과제 원본 그대로입니다. 1차 저장소는 private이라서 원본을 이 저장소의 첫 커밋과 `before/index.html`에 보관했습니다.

## 실행 방법

Python 3.9 이상, 외부 라이브러리 없음.

```bash
python3 generate.py                                     # data/portfolio.json → index.html 생성
python3 generate.py --data data/invalid_example.json    # 잘못된 데이터: 생성 거부, index.html 그대로
python3 -m unittest -v                                  # 확인 사례 19개 실행
```

**사이트 반영:** `data/portfolio.json`을 고친 뒤 `python3 generate.py`를 실행하고, 생성된 `index.html`을 커밋·push하면 GitHub Pages(main 브랜치 루트)에 반영됩니다.

## 1. 무엇을, 왜 개선했나

**개선 대상:** 프로젝트·활동 이력 콘텐츠 관리와 페이지 생성 과정

**이전 방식:** `index.html` 한 파일에 프로젝트 5개(`<article>`)와 활동 3개(`<li>`)가 HTML로 직접 들어 있었습니다.
- 프로젝트 하나를 추가하려면 15줄 정도의 `<article>` 블록을 복사해 고쳐야 했습니다.
- 제목을 비우거나, 종료 연도를 시작 연도보다 앞에 쓰거나, 링크를 잘못 써도 아무것도 막지 않았습니다.
- 카드 모양을 바꾸려면 카드 5개를 모두 고쳐야 했습니다.

**변경한 방식:** 내용은 `data/portfolio.json`, 페이지 틀은 `template.html`로 나누고, 그 사이를 객체들이 맡습니다. 내용을 객체로 만들면서 규칙을 검사하고, 통과한 경우에만 HTML을 생성합니다. 화면 모습은 이전과 같습니다 (사례 19).

## 2. 주요 객체와 협력

```
data/portfolio.json ──▶ load_portfolio ──▶ Project / Activity / Link   (항목 하나 + 그 규칙)
                                       └──▶ ProjectCatalog               (목록 전체 + 그 규칙)
                                                    │ newest_first()
template.html ──▶ PageBuilder ◀── Section("projects", 항목들, ProjectCardFormatter)
                       │        ◀── Section("activities", 항목들, ActivityTimelineFormatter)
                       ▼
                   index.html          (generate.py 가 이 객체들을 만들고 연결: composition root)
```

| 객체 | 책임 (아는 것 / 하는 일) | 모르는 것 |
|---|---|---|
| `Project`, `Activity`, `Link` | 자기 정보와 규칙. 생성할 때 규칙을 검사하고, 생성 후에는 바뀌지 않음 | 화면에 어떻게 그려지는지 |
| `ProjectCatalog` | 프로젝트 목록. 제목 중복 거부, 최신순 정렬 | HTML |
| `ProjectCardFormatter`, `ActivityTimelineFormatter` | 항목 **하나**를 HTML 조각으로 바꿈. 특수문자 이스케이프 | 항목을 찾거나 고치는 일 |
| `Section` | 페이지의 한 구역: 어떤 항목을 어떤 Formatter로 어느 빈칸에 넣는지. 항목이 없으면 안내 문구 | 다른 구역 |
| `PageBuilder` | 템플릿 빈칸 `{{...}}`과 Section을 짝지어 페이지 완성 | 항목의 규칙 |

**한 기능의 실행 흐름 (`python3 generate.py`):**

| # | 보내는 쪽 | 메시지 | 받는 쪽 | 결과 |
|---|---|---|---|---|
| 1 | `generate` | `load_portfolio(path)` | loader | JSON을 읽음 |
| 2 | loader | `Project.from_dict(raw)` | `Project` | 규칙 검사 후 객체 생성 (위반 시 `ValueError`) |
| 3 | loader | `catalog.add(project)` | `ProjectCatalog` | 중복 검사 후 추가 |
| 4 | `generate` | `catalog.newest_first()` | `ProjectCatalog` | 정렬된 tuple 복사본 |
| 5 | `generate` | `PageBuilder(template).build(sections)` | `PageBuilder` | 빈칸 개수 검사 |
| 6 | `PageBuilder` | `section.render()` | `Section` | 항목마다 `formatter.format(item)` 호출 |
| 7 | `generate` | 파일 쓰기 | — | **1~6이 모두 성공했을 때만** |

## 3. 적용한 객체지향 개념

| 개념 | 적용 위치 |
|---|---|
| 캡슐화와 불변식 (수업 2장) | `Project.__post_init__`이 생성 시점에 규칙 검사. `frozen=True`로 생성 후 재대입 차단 (`p.title = ""` → `FrozenInstanceError`) |
| 실패 원자성 (2장) | `ProjectCatalog.add`는 검사를 다 통과해야 목록을 바꿈. `generate.py`는 페이지를 끝까지 만든 뒤에만 파일을 씀 |
| 복사본 반환 (2장) | `newest_first()`가 내부 list 대신 tuple을 돌려줌. `tags`도 list가 아닌 tuple (frozen이어도 list 안은 바뀔 수 있기 때문) |
| 책임 분리와 협력 (3장) | 항목(정보·규칙) / 목록 / 한 항목의 모양(Formatter) / 페이지 조립(PageBuilder)을 서로 다른 객체가 맡음 |
| 인터페이스 (3장 Protocol) | `Formatter` Protocol: `format(item)`만 있으면 어떤 표시 방식이든 Section에 끼울 수 있음 |
| 조합과 composition root (3장) | `Section`이 Formatter를 **가지고** 위임함. 어떤 Formatter를 쓸지는 `generate.py` 한 곳에서 결정 |

**지키는 규칙:**
- 제목·설명·맥락은 공백만으로 채울 수 없음
- 연도는 2000~2100 사이의 정수 (`True`/`"2026"` 거부)
- 태그는 최소 1개, 대소문자만 다른 중복도 거부
- 링크는 `https://`만 허용 (`javascript:` 같은 주소가 페이지에 들어가는 것 차단)
- 활동의 종료 연도는 시작 연도보다 빠를 수 없음 (같은 해는 허용, `null`이면 진행 중)
- 프로젝트 제목 중복 거부
- 템플릿의 빈칸과 Section은 정확히 1:1

## 4. 중요한 설계 결정

**결정 1. 규칙은 항목 객체가 생성될 때 검사하고, 그 뒤로는 바꿀 수 없게 했다.**
검사를 HTML 생성 단계에 두면, 생성 코드가 바뀔 때마다 검사가 빠질 위험이 있습니다. `Project`가 생성될 때 검사하고 `frozen=True`로 막아 두면, **존재하는 `Project`는 항상 규칙을 만족한다**고 믿고 나머지 코드를 쓸 수 있습니다 (수업 2장 "생성자가 첫 관문"). 비용은 수정할 값이 생기면 객체를 새로 만들어야 한다는 점인데, 이 프로그램은 읽고 생성만 하므로 문제가 없습니다.

**결정 2. 표시 방식을 상속 대신 Formatter 객체로 분리했다.**
`ProjectSection`, `ActivitySection` 같은 하위 클래스가 `render()`를 오버라이드하는 방법(수업 4장)도 가능했습니다. 하지만 구역마다 달라지는 건 "항목 하나를 그리는 방식"뿐이고, 빈 목록 처리나 이어 붙이기는 같습니다. 그래서 공통 부분은 `Section` 하나로 두고, 달라지는 부분만 `Formatter` 객체로 바꿔 끼우게 했습니다 (수업 4장 마지막 "상속 vs 조합"에서 조합 쪽). 카드형 대신 목록형으로 바꾸고 싶으면, 새 Formatter 클래스 하나를 만들고 `generate.py`의 한 줄만 바꾸면 됩니다.

## 5. 확인 사례 (`python3 -m unittest -v`, 19개 모두 통과)

| # | 종류 | 입력·요청 | 예상 결과 | 실제 |
|---|---|---|---|---|
| 2 | 정상 | 실제 데이터로 페이지 생성 | 프로젝트 5개·활동 3개, 원래 순서 | 통과 |
| 3 | 정상 | 2022, 2026, 2026 순으로 추가 후 정렬 | B, C, A (같은 해는 등록 순서 유지) | 통과 |
| 5 | 잘못된 요청 | 제목 `""`, `"   "` | `ValueError` | 통과 |
| 6 | 경계 | 연도 2000, 2100 / 1999, 2101, `True`, `"2026"` | 앞 둘은 허용, 뒤 넷은 거부 | 통과 |
| 8 | 잘못된 요청 | 링크 `javascript:alert(1)`, `http://...` | 거부 | 통과 |
| 9 | 경계 | 활동 2026~2026 / 2026~2025 | 앞은 허용, 뒤는 거부 | 통과 |
| 12 | 경계 | 프로젝트가 0개 | "아직 등록된 프로젝트가 없습니다." 표시 | 통과 |
| 13 | 잘못된 요청 | 제목에 `<script>` | `&lt;script&gt;`로 바뀌어 태그로 실행되지 않음 | 통과 |
| 14 | 상태 유지 | 같은 제목 두 번 추가 | 두 번째 거부, 개수 1·기존 항목 그대로 | 통과 |
| 15 | 상태 유지 | `newest_first()` 결과에 추가 시도 | 불가, 카탈로그 개수 그대로 | 통과 |
| 17 | 상태 유지 | `invalid_example.json`(제목이 공백뿐)으로 생성 | 종료 코드 1, 기존 `index.html` 내용 그대로 | 통과 |
| 18 | 확장 | JSON에 6번째 프로젝트 추가 (코드 수정 없음) | 페이지에 나타나고, 2022년 항목보다 앞 | 통과 |
| 19 | 리팩터링 유지 | 생성 결과와 1차 원본 비교 | 보이는 글자·링크 주소가 모두 같음 | 통과 |

(나머지 1, 4, 7, 10, 11, 16번도 `tests/test_portfolio.py`에 있습니다.)

**수동 확인:** `python3 generate.py --data data/invalid_example.json`을 실행하면 아래처럼 나오고 `git status`에 `index.html` 변경이 생기지 않습니다.
```
생성 거부: projects[1] '   ': '프로젝트 제목' 값이 비어 있습니다
기존 index.html 파일은 바뀌지 않았습니다.
```

## 6. 이점 · 비용 · 한계

- **이점:** 프로젝트 추가는 JSON에 항목 하나를 쓰는 것으로 끝나고 (사례 18), 잘못된 내용은 게시되기 전에 걸러집니다. 카드 모양은 `ProjectCardFormatter` 한 곳만 고치면 모든 카드에 반영됩니다.
- **비용:** 파일이 1개에서 여러 개(데이터·템플릿·코드)로 늘었고, 내용을 고친 뒤 `generate.py`를 실행해야 하는 단계가 하나 생겼습니다.
- **한계:** 정적 페이지를 만드는 도구라서 브라우저에서 검색·필터 같은 상호작용은 없습니다. 생성된 `index.html`을 사람이 직접 고치면 다음 생성 때 덮어쓰입니다. About·Contact 구역은 이번 범위에서 제외해 템플릿에 그대로 두었습니다.

## 파일 구성

```
generate.py              실행 진입점, 객체를 만들고 연결 (composition root)
portfolio/models.py      Project, Activity, Link: 항목과 규칙
portfolio/catalog.py     ProjectCatalog: 목록과 규칙
portfolio/render.py      Formatter, Section, PageBuilder: HTML 생성
portfolio/loader.py      JSON → 객체
data/portfolio.json      포트폴리오 내용
data/invalid_example.json  거부 시연용 잘못된 데이터
template.html            페이지 틀 ({{projects}}, {{activities}} 빈칸)
tests/test_portfolio.py  확인 사례 19개
before/index.html        1차 과제 원본 사본
index.html               생성 결과 (GitHub Pages가 보여 주는 파일)
```

**출처:** 페이지 디자인과 `template.html`은 1차 과제에서 만든 페이지를 그대로 사용했습니다. 글꼴은 Pretendard(jsDelivr CDN)를 씁니다. 설계는 수업 2~4장 예제(`Task`·`StudyPlan`의 규칙 관리, `Formatter`·composition root, 상속과 조합 비교)를 참고했습니다.
