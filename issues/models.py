from abc import ABC, abstractmethod


STATUSES = ("open", "in_progress", "resolved", "closed")
PRIORITIES = ("low", "medium", "high", "critical")


class BaseEntity(ABC):
    @abstractmethod
    def validate(self):
        pass

    def to_dict(self):
        return dict(self.__dict__)


class Reporter(BaseEntity):
    def __init__(self, id, name, email, team):
        self.id = id
        self.name = name
        self.email = email
        self.team = team

    def validate(self):
        if type(self.id) is not int or self.id < 1:
            raise ValueError("ID must be a positive integer")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Name cannot be empty")
        if not isinstance(self.email, str) or "@" not in self.email:
            raise ValueError("Invalid email")
        if not isinstance(self.team, str) or not self.team.strip():
            raise ValueError("Team cannot be empty")


class Issue(BaseEntity):
    def __init__(
        self,
        id,
        title,
        description,
        status,
        priority,
        reporter_id,
        created_at=None,
    ):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.priority = priority
        self.reporter_id = reporter_id
        if created_at is not None:
            self.created_at = created_at

    def validate(self):
        if type(self.id) is not int or self.id < 1:
            raise ValueError("ID must be a positive integer")
        if not isinstance(self.title, str) or not self.title.strip():
            raise ValueError("Title cannot be empty")
        if not isinstance(self.description, str):
            raise ValueError("Description must be a string")
        if not isinstance(self.status, str) or self.status not in STATUSES:
            raise ValueError("Invalid status")
        if not isinstance(self.priority, str) or self.priority not in PRIORITIES:
            raise ValueError("Invalid priority")
        if type(self.reporter_id) is not int or self.reporter_id < 1:
            raise ValueError("Reporter ID must be a positive integer")

    def describe(self):
        return f"{self.title} [{self.priority}]"


class CriticalIssue(Issue):
    def describe(self):
        return f"[URGENT] {self.title} — needs immediate attention"


class LowPriorityIssue(Issue):
    def describe(self):
        return f"{self.title} — low priority, handle when free"
