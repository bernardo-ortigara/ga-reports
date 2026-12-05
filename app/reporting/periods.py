import calendar
from dataclasses import dataclass
from datetime import date


MONTH_NAMES_PT = [
    "janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
]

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

    @property
    def month_name(self) -> str:
        return MONTH_NAMES_PT[self.month - 1]

    @property
    def label(self) -> str:
        return f"{self.month_name} de {self.year}"

    @classmethod
    def parse(cls, value: str) -> "Period":
        year, month = value.split("-")
        return cls(year=int(year), month=int(month))