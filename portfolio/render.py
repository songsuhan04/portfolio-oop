"""화면(HTML)을 만드는 객체들.

- Formatter: 항목 '하나'를 HTML 조각으로 바꾼다. 항목을 찾거나 고치지 않는다.
- Section: 페이지의 한 구역. 어떤 항목들을, 어떤 Formatter 로, 템플릿의 어느 빈칸에 넣을지 안다.
- PageBuilder: 템플릿의 빈칸을 Section 결과로 채워 완성된 페이지 문자열을 돌려준다.
(수업 3장: Formatter 를 바꿔 끼우는 구조, 책임 분리)
"""
import html
import re
from typing import Protocol

PLACEHOLDER = re.compile(r"\{\{(\w+)\}\}")   # 템플릿의 빈칸 모양: {{projects}}


def _e(text):
    """HTML 특수문자(<, >, &, ")를 바꿔서, 데이터가 태그로 해석되지 않게 한다."""
    return html.escape(text)


class Formatter(Protocol):
    """항목 하나를 HTML 문자열로 바꾸는 객체가 가져야 할 모양 (수업 3장 Protocol)."""
    def format(self, item) -> str: ...


class ProjectCardFormatter:
    """Project 하나 → 카드(<article>) 하나."""

    def format(self, project):
        title = _e(project.title)
        if project.badge:
            title += f'<span class="badge">{_e(project.badge)}</span>'
        lines = [
            '      <article class="item">',
            '        <div class="item-head">',
            f'          <h3>{title}</h3>',
            f'          <span class="meta">{project.year} · {_e(project.context)}</span>',
            '        </div>',
            f'        <p>{_e(project.summary)}</p>',
        ]
        if project.role:
            lines.append(f'        <p>{_e(project.role)}</p>')
        tags = "".join(f"<li>{_e(t)}</li>" for t in project.tags)
        lines += ['        <ul class="tags small">', f'          {tags}', '        </ul>']
        if project.links:
            links = "\n".join(
                f'          <a href="{_e(l.url)}">{_e(l.label)} →</a>' for l in project.links)
            lines += ['        <div class="links">', links, '        </div>']
        lines.append('      </article>')
        return "\n".join(lines)


class ActivityTimelineFormatter:
    """Activity 하나 → 타임라인의 한 줄(<li>)."""

    def format(self, activity):
        return "\n".join([
            '        <li>',
            f'          <div class="when">{_e(activity.period_label())}</div>',
            f'          <div><strong>{_e(activity.title)}</strong><span>{_e(activity.detail)}</span></div>',
            '        </li>',
        ])


class Section:
    """페이지의 한 구역. 항목이 하나도 없으면 빈 화면 대신 안내 문구를 보여 준다."""

    def __init__(self, placeholder, items, formatter, empty_html, separator="\n"):
        self.placeholder = placeholder
        self._items = tuple(items)          # 받은 목록을 복사해 둔다
        self._formatter = formatter
        self._empty_html = empty_html
        self._separator = separator

    def render(self):
        if not self._items:
            return self._empty_html
        return self._separator.join(self._formatter.format(item) for item in self._items)


class PageBuilder:
    """템플릿의 {{빈칸}}을 Section 결과로 채운다.

    규칙: 템플릿의 빈칸과 Section 이 정확히 하나씩 짝이 맞아야 한다.
    빈칸이 남거나, 빈칸이 없는 Section 이 있으면 페이지를 만들지 않는다.
    """

    def __init__(self, template):
        self._template = template

    def build(self, sections):
        rendered = {}
        for section in sections:
            if section.placeholder in rendered:
                raise ValueError(f"같은 빈칸에 Section 이 두 개입니다: {section.placeholder}")
            count = self._template.count("{{" + section.placeholder + "}}")
            if count != 1:
                raise ValueError(f"템플릿에 {{{{{section.placeholder}}}}} 빈칸이 정확히 1개 있어야 합니다 (현재 {count}개)")
            rendered[section.placeholder] = section.render()

        def fill(match):
            name = match.group(1)
            if name not in rendered:
                raise ValueError(f"채울 Section 이 없는 빈칸이 있습니다: {{{{{name}}}}}")
            return rendered[name]

        # 템플릿을 한 번만 훑으며 채운다: 채워 넣은 내용 속의 {{...}}는 다시 바꾸지 않는다.
        return PLACEHOLDER.sub(fill, self._template)
