import calendar
from dataclasses import dataclass
from datetime import date

@dataclass(frozen=True)
class Period:
    year: int
    month: int

    @classmethod
    def previous_month(cls, today: date) -> "Period":
        if today.month == 1:
            return cls(year = today.year - 1, month = 12)
        return cls(year = today.year, month = today.month - 1)

    def previous(self) -> "Period":
        return Period.previous_month(self.start)

    @property
    def start(self) -> date:
        return date(self.year, self.month, 1)

    @property
    def end(self) -> date:
        last_day = calendar.monthrange(self.year, self.month)[1]
        return date(self.year, self.month, last_day)

    @property
    def key(self) -> str:
        return f"{self.year}-{self.month:02d}"