"""확인 사례. 실행: python3 -m unittest -v

각 테스트 이름 앞의 번호는 README '확인 사례' 표의 번호와 같다.
"""
import dataclasses
import json
import os
import shutil
import tempfile
import unittest
from html.parser import HTMLParser

from generate import build_page, main
from portfolio.catalog import ProjectCatalog
from portfolio.models import Activity, Link, Project
from portfolio.render import ActivityTimelineFormatter, PageBuilder, ProjectCardFormatter, Section

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "portfolio.json")
TEMPLATE = os.path.join(ROOT, "template.html")


def make_project(**changes):
    """테스트용 정상 프로젝트. 바꾸고 싶은 값만 넘긴다."""
    fields = dict(title="테스트 프로젝트", year=2026, context="개인",
                  summary="설명", tags=("Python",))
    fields.update(changes)
    return Project(**fields)


class VisibleContent(HTMLParser):
    """페이지에서 '화면에 보이는 글자'와 '링크 주소'만 모은다 (공백 차이는 무시)."""

    def __init__(self):
        super().__init__()
        self.words, self.hrefs = [], []

    def handle_data(self, data):
        self.words += data.split()

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.hrefs.append(dict(attrs).get("href"))


def visible(page):
    parser = VisibleContent()
    parser.feed(page)
    return parser.words, parser.hrefs


class NormalCases(unittest.TestCase):
    def test_01_valid_project_keeps_its_values(self):
        p = make_project(badge="팀장", links=(Link("GitHub", "https://github.com/x"),))
        self.assertEqual(p.title, "테스트 프로젝트")
        self.assertEqual(p.links[0].label, "GitHub")

    def test_02_real_data_builds_page_with_all_projects_in_order(self):
        page, n_projects, n_activities = build_page(DATA, TEMPLATE)
        self.assertEqual((n_projects, n_activities), (5, 3))
        titles = ["Callog (콜록)", "football-vision", "K-Shield 주니어 학습 노트",
                  "인공지능 수학 실습", "Space Travel"]
        positions = [page.index(t) for t in titles]
        self.assertEqual(positions, sorted(positions))   # 원래 순서 그대로

    def test_03_newest_first_sorts_by_year_and_keeps_order_within_year(self):
        catalog = ProjectCatalog()
        catalog.add(make_project(title="A", year=2022))
        catalog.add(make_project(title="B", year=2026))
        catalog.add(make_project(title="C", year=2026))
        self.assertEqual([p.title for p in catalog.newest_first()], ["B", "C", "A"])

    def test_04_activity_period_labels(self):
        self.assertEqual(Activity("학교", "재학", 2023).period_label(), "2023 –")
        self.assertEqual(Activity("교육", "수료", 2026, 2026).period_label(), "2026")
        self.assertEqual(Activity("동아리", "활동", 2024, 2025).period_label(), "2024 – 2025")


class InvalidAndBoundaryCases(unittest.TestCase):
    def test_05_blank_title_is_refused(self):
        for bad in ("", "   "):
            with self.assertRaises(ValueError):
                make_project(title=bad)

    def test_06_year_boundaries(self):
        make_project(year=2000)          # 경계값: 허용
        make_project(year=2100)          # 경계값: 허용
        for bad in (1999, 2101, True, "2026"):
            with self.assertRaises(ValueError):
                make_project(year=bad)

    def test_07_tags_must_exist_and_not_repeat(self):
        with self.assertRaises(ValueError):
            make_project(tags=())
        with self.assertRaises(ValueError):
            make_project(tags=("Python", "python"))   # 대소문자만 다른 중복

    def test_08_only_https_links_are_allowed(self):
        for bad in ("javascript:alert(1)", "http://example.com", ""):
            with self.assertRaises(ValueError):
                Link("GitHub", bad)

    def test_09_activity_end_before_start_is_refused(self):
        Activity("교육", "수료", 2026, 2026)   # 경계값: 같은 해는 허용
        with self.assertRaises(ValueError):
            Activity("교육", "수료", 2026, 2025)

    def test_10_missing_required_field_is_refused(self):
        with self.assertRaises(ValueError):
            Project.from_dict({"title": "제목만 있음"})

    def test_11_template_placeholder_must_match_exactly_once(self):
        section = Section("projects", [], ProjectCardFormatter(), "없음")
        with self.assertRaises(ValueError):
            PageBuilder("<main></main>").build([section])                         # 빈칸 없음
        with self.assertRaises(ValueError):
            PageBuilder("{{projects}} {{projects}}").build([section])            # 빈칸 두 개
        with self.assertRaises(ValueError):
            PageBuilder("{{projects}} {{activities}}").build([section])          # 채울 Section 없음

    def test_12_empty_list_shows_message(self):
        page = PageBuilder("{{projects}}").build(
            [Section("projects", [], ProjectCardFormatter(), "아직 등록된 프로젝트가 없습니다.")])
        self.assertEqual(page, "아직 등록된 프로젝트가 없습니다.")

    def test_13_html_in_data_is_escaped(self):
        html = ProjectCardFormatter().format(make_project(title="<script>alert(1)</script>"))
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)


class StatePreservation(unittest.TestCase):
    def test_14_duplicate_title_refused_and_catalog_unchanged(self):
        catalog = ProjectCatalog()
        catalog.add(make_project(title="Callog"))
        with self.assertRaises(ValueError):
            catalog.add(make_project(title="Callog", year=2022))
        self.assertEqual(catalog.count(), 1)
        self.assertEqual(catalog.newest_first()[0].year, 2026)   # 기존 항목 그대로

    def test_15_returned_tuple_cannot_change_catalog(self):
        catalog = ProjectCatalog()
        catalog.add(make_project(title="A"))
        listing = catalog.newest_first()
        with self.assertRaises(AttributeError):
            listing.append(make_project(title="B"))   # tuple 이라 추가 자체가 불가
        self.assertEqual(catalog.count(), 1)

    def test_16_project_is_frozen(self):
        p = make_project()
        with self.assertRaises(dataclasses.FrozenInstanceError):
            p.title = ""   # 생성 후 규칙을 우회하는 재대입 차단

    def test_17_invalid_data_leaves_existing_page_untouched(self):
        tmp = tempfile.mkdtemp()
        try:
            out = os.path.join(tmp, "index.html")
            with open(out, "w", encoding="utf-8") as f:
                f.write("이전에 만든 올바른 페이지")
            code = main(["--data", os.path.join(ROOT, "data", "invalid_example.json"),
                         "--template", TEMPLATE, "--out", out])
            self.assertEqual(code, 1)
            with open(out, encoding="utf-8") as f:
                self.assertEqual(f.read(), "이전에 만든 올바른 페이지")
        finally:
            shutil.rmtree(tmp)


class ExtensionAndRefactoring(unittest.TestCase):
    def test_18_new_project_in_data_appears_without_code_change(self):
        with open(DATA, encoding="utf-8") as f:
            data = json.load(f)
        data["projects"].append({
            "title": "OOP 포트폴리오 생성기", "year": 2026, "context": "객체지향프로그래밍 과제",
            "summary": "데이터를 검증해 포트폴리오 HTML 을 생성한다.", "tags": ["Python", "OOP"],
            "links": [{"label": "GitHub", "url": "https://github.com/songsuhan04/portfolio-oop"}]})
        tmp = tempfile.mkdtemp()
        try:
            path = os.path.join(tmp, "portfolio.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
            page, n_projects, _ = build_page(path, TEMPLATE)
        finally:
            shutil.rmtree(tmp)
        self.assertEqual(n_projects, 6)
        self.assertIn("OOP 포트폴리오 생성기", page)
        self.assertLess(page.index("OOP 포트폴리오 생성기"), page.index("인공지능 수학 실습"))  # 2026 → 2022 앞

    def test_19_generated_page_shows_same_content_as_before(self):
        with open(os.path.join(ROOT, "before", "index.html"), encoding="utf-8") as f:
            before = f.read()
        after, _, _ = build_page(DATA, TEMPLATE)
        self.assertEqual(visible(after), visible(before))   # 보이는 글자와 링크가 모두 같다


if __name__ == "__main__":
    unittest.main()
