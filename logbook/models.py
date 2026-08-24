from dataclasses import dataclass
from datetime import date


STATUSES = ("Planned", "In Progress", "Completed", "Blocked")
CATEGORIES = ("Development", "Testing", "Research", "Meeting", "Documentation", "Other")


@dataclass(frozen=True)
class EntryInput:
    entry_date: date
    title: str
    category: str
    description: str
    activities: str
    observations: str
    status: str
    hours: float
    tags: str

    def validate(self) -> None:
        if not self.title.strip():
            raise ValueError("Title is required.")
        if not self.description.strip():
            raise ValueError("Description is required.")
        if self.status not in STATUSES:
            raise ValueError("Choose a valid status.")
        if self.hours < 0 or self.hours > 24:
            raise ValueError("Hours must be between 0 and 24.")


@dataclass(frozen=True)
class LogbookEntry:
    id: int
    entry_date: date
    title: str
    category: str
    description: str
    activities: str
    observations: str
    status: str
    hours: float
    tags: str
    created_at: str
    updated_at: str
