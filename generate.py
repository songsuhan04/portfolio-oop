"""포트폴리오 페이지 생성기 (실행 진입점).

    python3 generate.py                        # data/portfolio.json → index.html
    python3 generate.py --data data/invalid_example.json   # 잘못된 데이터: 거부, index.html 은 그대로

이 파일은 객체들을 만들고 서로 연결만 한다 (수업 3장 'composition root').
어떤 Formatter 를 쓸지 바꾸고 싶으면 이 파일만 고치면 된다.
"""
import argparse
import sys

from portfolio.loader import load_portfolio
from portfolio.render import ActivityTimelineFormatter, PageBuilder, ProjectCardFormatter, Section


def build_page(data_path, template_path):
    """데이터와 템플릿으로 완성된 페이지 문자열을 만든다. 파일은 쓰지 않는다."""
    catalog, activities = load_portfolio(data_path)
    with open(template_path, encoding="utf-8") as f:
        template = f.read()

    sections = [
        Section("projects", catalog.newest_first(), ProjectCardFormatter(),
                empty_html='      <p class="meta">아직 등록된 프로젝트가 없습니다.</p>',
                separator="\n\n"),
        Section("activities", activities, ActivityTimelineFormatter(),
                empty_html='        <li><div class="when">-</div><div><span>등록된 활동이 없습니다.</span></div></li>'),
    ]
    return PageBuilder(template).build(sections), catalog.count(), len(activities)


def main(argv=None):
    parser = argparse.ArgumentParser(description="포트폴리오 index.html 생성기")
    parser.add_argument("--data", default="data/portfolio.json")
    parser.add_argument("--template", default="template.html")
    parser.add_argument("--out", default="index.html")
    args = parser.parse_args(argv)

    try:
        page, n_projects, n_activities = build_page(args.data, args.template)
    except ValueError as e:
        # 페이지를 끝까지 만들지 못했으면 파일을 아예 건드리지 않는다:
        # 기존의 올바른 index.html 이 그대로 남는다 (수업 2장 failure atomicity).
        print(f"생성 거부: {e}", file=sys.stderr)
        print(f"기존 {args.out} 파일은 바뀌지 않았습니다.", file=sys.stderr)
        return 1

    with open(args.out, "w", encoding="utf-8") as f:   # 모든 검사를 통과한 뒤에만 쓴다
        f.write(page)
    print(f"생성 완료: {args.out} (프로젝트 {n_projects}개, 활동 {n_activities}개)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
