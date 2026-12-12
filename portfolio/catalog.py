"""여러 프로젝트를 모아 관리하는 객체.

Project 는 '항목 하나'의 규칙을, ProjectCatalog 는 '목록 전체'의 규칙을 책임진다.
(수업 2장의 Task 와 StudyPlan 의 관계와 같다)
"""


class ProjectCatalog:
    def __init__(self):
        self._projects = []   # 밖에서 직접 건드리지 않는다는 뜻의 _ (수업 2장)

    def add(self, project):
        """프로젝트를 추가한다. 같은 제목이 이미 있으면 거부하고, 목록은 그대로 둔다."""
        for existing in self._projects:
            if existing.title == project.title:
                raise ValueError(f"이미 등록된 프로젝트입니다: {project.title}")
        self._projects.append(project)   # 모든 검사를 통과한 뒤에만 바꾼다 (guard → commit)

    def count(self):
        return len(self._projects)

    def newest_first(self):
        """연도가 최신인 것부터. 같은 연도끼리는 등록한 순서를 유지한다 (안정 정렬).

        내부 list 를 그대로 주지 않고 tuple 복사본을 돌려준다 (수업 2장 'Snapshot Out').
        받은 쪽이 무엇을 해도 카탈로그 안의 목록은 바뀌지 않는다.
        """
        return tuple(sorted(self._projects, key=lambda p: p.year, reverse=True))
