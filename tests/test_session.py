import pytest

from caffeine_bar.consts import ICON_ON
from caffeine_bar.session import (
    DURATIONS,
    Duration,
    Session,
    bar_title,
    format_seconds,
    menu_label,
)

STARTED_AT = 1_000.0
FIVE_MINUTES = Duration("5 min", 300)
INDEFINITE = Duration("Indefinitely", 0)


@pytest.mark.parametrize(
    ("seconds", "expected"),
    [
        (0, "0m 00s"),
        (5, "0m 05s"),
        (59, "0m 59s"),
        (60, "1m 00s"),
        (65, "1m 05s"),
        (3599, "59m 59s"),
        (3600, "1h 00m"),
        (3725, "1h 02m"),
        (36_000, "10h 00m"),
    ],
)
def test_format_seconds(seconds: int, expected: str) -> None:
    assert format_seconds(seconds) == expected


def test_elapsed_truncates_to_whole_seconds() -> None:
    session = Session(started_at=STARTED_AT, duration=FIVE_MINUTES)
    assert session.elapsed(STARTED_AT + 65.9) == 65


def test_remaining_counts_down() -> None:
    session = Session(started_at=STARTED_AT, duration=FIVE_MINUTES)
    assert session.remaining(STARTED_AT) == 300
    assert session.remaining(STARTED_AT + 65) == 235


def test_remaining_never_goes_negative() -> None:
    session = Session(started_at=STARTED_AT, duration=FIVE_MINUTES)
    assert session.remaining(STARTED_AT + 1_000) == 0


def test_indefinite() -> None:
    assert Session(started_at=STARTED_AT, duration=INDEFINITE).indefinite
    assert not Session(started_at=STARTED_AT, duration=FIVE_MINUTES).indefinite


def test_durations_menu() -> None:
    labels = [duration.label for duration in DURATIONS]
    assert len(labels) == len(set(labels))
    assert DURATIONS[-1].seconds == 0
    assert all(duration.seconds > 0 for duration in DURATIONS[:-1])


def test_menu_label_timed() -> None:
    session = Session(started_at=STARTED_AT, duration=FIVE_MINUTES)
    assert menu_label(session, STARTED_AT + 65) == "⏱ 3m 55s remaining"


def test_menu_label_indefinite() -> None:
    session = Session(started_at=STARTED_AT, duration=INDEFINITE)
    assert menu_label(session, STARTED_AT + 65) == "∞  elapsed 1m 05s"


def test_bar_title_timed_with_time() -> None:
    session = Session(started_at=STARTED_AT, duration=FIVE_MINUTES)
    assert bar_title(session, STARTED_AT + 65, show_time=True) == f"{ICON_ON} 3m 55s"


def test_bar_title_indefinite_with_time() -> None:
    session = Session(started_at=STARTED_AT, duration=INDEFINITE)
    assert bar_title(session, STARTED_AT + 65, show_time=True) == f"{ICON_ON} ∞ 1m 05s"


@pytest.mark.parametrize("duration", [FIVE_MINUTES, INDEFINITE])
def test_bar_title_icon_only_without_time(duration: Duration) -> None:
    session = Session(started_at=STARTED_AT, duration=duration)
    assert bar_title(session, STARTED_AT + 65, show_time=False) == ICON_ON
