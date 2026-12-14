"""Caffeinate session timing and the text shown for it. No I/O."""

from dataclasses import dataclass

from .consts import ICON_ON


@dataclass(frozen=True, slots=True)
class Duration:
    label: str
    seconds: int  # 0 = indefinite


@dataclass(frozen=True, slots=True)
class Session:
    started_at: float
    duration: Duration

    @property
    def indefinite(self) -> bool:
        return self.duration.seconds == 0

    def elapsed(self, now: float) -> int:
        return int(now - self.started_at)

    def remaining(self, now: float) -> int:
        return max(0, self.duration.seconds - self.elapsed(now))


DURATIONS: tuple[Duration, ...] = (
    Duration("5 min", 5 * 60),
    Duration("15 min", 15 * 60),
    Duration("30 min", 30 * 60),
    Duration("1 hour", 60 * 60),
    Duration("Indefinitely", 0),
)


def format_seconds(seconds: int) -> str:
    if seconds >= 3600:
        hours, minutes = divmod(seconds // 60, 60)
        return f"{hours}h {minutes:02d}m"
    minutes, secs = divmod(seconds, 60)
    return f"{minutes}m {secs:02d}s"


def menu_label(session: Session, now: float) -> str:
    """Text for the non-clickable time item in the menu."""
    if session.indefinite:
        return f"∞  elapsed {format_seconds(session.elapsed(now))}"
    return f"⏱ {format_seconds(session.remaining(now))} remaining"


def bar_title(session: Session, now: float, show_time: bool) -> str:
    """Status bar title: icon only, or icon plus live time."""
    if not show_time:
        return ICON_ON
    if session.indefinite:
        return f"{ICON_ON} ∞ {format_seconds(session.elapsed(now))}"
    return f"{ICON_ON} {format_seconds(session.remaining(now))}"
