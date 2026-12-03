from dataclasses import dataclass

def format_number(value: float) -> str:
    return f"{round(value):,}".replace(",", ".")


def format_percent(ratio: float) -> str:
    return f"{ratio * 100:.1f}%".replace(".", ",")


def format_duration(seconds: float) -> str:
    minutes, secs = divmod(round(seconds), 60)
    if minutes:
        return f"{minutes}min {secs:02d}s"
    return f"{secs}s"

@dataclass
class Change:
    direction: str
    text: str


def compute_change(current: float, previous: float) -> Change | None:
    if previous == 0:
        return None
    ratio = (current - previous) / previous
    if abs(ratio) < 0.005:
        return Change("flat", "0%")
    if ratio > 0:
        return Change("up", f"+{format_percent(ratio)}")
    return Change("down", f"-{format_percent(abs(ratio))}")