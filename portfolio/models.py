"""포트폴리오 항목 하나하나를 나타내는 객체들.

각 클래스는 자기 정보(상태)와, 그 정보가 지켜야 할 규칙을 함께 가진다.
규칙은 생성할 때(__post_init__) 한 번 검사하고, frozen=True 로 이후 재대입을 막는다.
(수업 2장: 생성자가 첫 관문, frozen dataclass + __post_init__)
"""
from dataclasses import dataclass
from typing import Optional, Tuple

MIN_YEAR = 2000
MAX_YEAR = 2100


def _require_text(value, field_name):
    """비어 있지 않은 문자열인지 검사한다. 공백만 있는 문자열도 거부."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"'{field_name}' 값이 비어 있습니다")


def _require_year(value, field_name):
    """MIN_YEAR~MAX_YEAR 사이의 정수인지 검사한다. True/False 는 정수로 치지 않는다."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"'{field_name}' 값은 정수여야 합니다: {value!r}")
    if not MIN_YEAR <= value <= MAX_YEAR:
        raise ValueError(f"'{field_name}' 값이 {MIN_YEAR}..{MAX_YEAR} 범위를 벗어났습니다: {value}")


@dataclass(frozen=True)
class Link:
    """프로젝트에 달린 링크 하나 (예: GitHub, Live)."""
    label: str
    url: str

    def __post_init__(self):
        _require_text(self.label, "링크 이름")
        # https 주소만 허용: javascript: 같은 주소가 페이지에 들어가는 것을 막는다.
        if not isinstance(self.url, str) or not self.url.startswith("https://"):
            raise ValueError(f"링크 주소는 https:// 로 시작해야 합니다: {self.url!r}")


@dataclass(frozen=True)
class Project:
    """프로젝트 하나. 화면에 어떻게 그릴지는 모르고, 정보와 규칙만 책임진다."""
    title: str
    year: int
    context: str                  # 예: "멋쟁이사자처럼 AX-TON", "개인"
    summary: str
    tags: Tuple[str, ...]          # list 가 아니라 tuple: frozen 이어도 list 는 안을 바꿀 수 있기 때문
    links: Tuple[Link, ...] = ()
    badge: Optional[str] = None    # 예: "팀장 · 개발 총괄" (없으면 표시 안 함)
    role: Optional[str] = None     # 맡은 역할을 설명하는 두 번째 문단 (선택)

    def __post_init__(self):
        _require_text(self.title, "프로젝트 제목")
        _require_year(self.year, "연도")
        _require_text(self.context, "진행 맥락")
        _require_text(self.summary, "프로젝트 설명")
        if len(self.tags) == 0:
            raise ValueError(f"'{self.title}': 태그가 최소 1개 필요합니다")
        seen = set()
        for tag in self.tags:
            _require_text(tag, "태그")
            if tag.lower() in seen:
                raise ValueError(f"'{self.title}': 태그가 중복되었습니다: {tag}")
            seen.add(tag.lower())

    @classmethod
    def from_dict(cls, data):
        """JSON 에서 읽은 dict 로 Project 를 만든다. 필수 항목이 없으면 ValueError."""
        for key in ("title", "year", "context", "summary", "tags"):
            if key not in data:
                raise ValueError(f"필수 항목이 없습니다: {key}")
        return cls(
            title=data["title"],
            year=data["year"],
            context=data["context"],
            summary=data["summary"],
            tags=tuple(data["tags"]),
            links=tuple(Link(l["label"], l["url"]) for l in data.get("links", [])),
            badge=data.get("badge"),
            role=data.get("role"),
        )


@dataclass(frozen=True)
class Activity:
    """교육·활동 이력 하나. 종료 연도가 시작 연도보다 빠르면 안 된다."""
    title: str
    detail: str
    start_year: int
    end_year: Optional[int] = None   # None 이면 아직 진행 중

    def __post_init__(self):
        _require_text(self.title, "활동 이름")
        _require_text(self.detail, "활동 설명")
        _require_year(self.start_year, "시작 연도")
        if self.end_year is not None:
            _require_year(self.end_year, "종료 연도")
            if self.end_year < self.start_year:
                raise ValueError(
                    f"'{self.title}': 종료 연도({self.end_year})가 시작 연도({self.start_year})보다 빠릅니다")

    def period_label(self):
        """기간을 사람이 읽는 글자로: 진행 중 '2023 –', 같은 해 '2026', 그 외 '2024 – 2025'."""
        if self.end_year is None:
            return f"{self.start_year} –"
        if self.end_year == self.start_year:
            return f"{self.start_year}"
        return f"{self.start_year} – {self.end_year}"

    @classmethod
    def from_dict(cls, data):
        for key in ("title", "detail", "start_year"):
            if key not in data:
                raise ValueError(f"필수 항목이 없습니다: {key}")
        return cls(data["title"], data["detail"], data["start_year"], data.get("end_year"))
