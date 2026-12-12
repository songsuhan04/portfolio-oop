"""JSON 데이터 파일을 읽어 객체로 바꾼다.

상태를 가질 필요가 없는 '한 번 하고 끝나는 일'이라 클래스 대신 함수로 두었다.
"""
import json

from .catalog import ProjectCatalog
from .models import Activity, Project


def load_portfolio(path):
    """데이터 파일을 읽어 (ProjectCatalog, Activity 튜플)을 돌려준다.

    규칙을 어긴 항목이 하나라도 있으면 ValueError 를 내고, 몇 번째 항목인지 알려 준다.
    """
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    catalog = ProjectCatalog()
    for i, raw in enumerate(data.get("projects", [])):
        try:
            catalog.add(Project.from_dict(raw))
        except (ValueError, KeyError, TypeError) as e:
            raise ValueError(f"projects[{i}] {raw.get('title', '(제목 없음)')!r}: {e}") from e

    activities = []
    for i, raw in enumerate(data.get("activities", [])):
        try:
            activities.append(Activity.from_dict(raw))
        except (ValueError, KeyError, TypeError) as e:
            raise ValueError(f"activities[{i}] {raw.get('title', '(제목 없음)')!r}: {e}") from e

    return catalog, tuple(activities)
