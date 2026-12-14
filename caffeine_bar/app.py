"""Menu bar UI: wires the rumps menu to the caffeinate adapter."""

import time
from dataclasses import replace
from pathlib import Path

import rumps

from .caffeinate import Caffeinate
from .consts import ICON_OFF
from .session import DURATIONS, Duration, Session, bar_title, menu_label
from .settings import Settings, save_settings


class CaffeineApp(rumps.App):
    def __init__(
        self, caffeinate: Caffeinate, settings: Settings, settings_path: Path
    ) -> None:
        super().__init__(ICON_OFF, quit_button=None)
        self._caffeinate = caffeinate
        self._settings = settings
        self._settings_path = settings_path
        self._session: Session | None = None
        self._time_item = rumps.MenuItem("")  # non-clickable label
        self._time_item.set_callback(None)
        self._rebuild_menu()

    # ------------------------------------------------------------------ #
    #  Menu                                                              #
    # ------------------------------------------------------------------ #

    def _duration_items(self) -> list[rumps.MenuItem]:
        return [
            rumps.MenuItem(
                duration.label,
                callback=lambda _sender, duration=duration: self._start(duration),
            )
            for duration in DURATIONS
        ]

    def _rebuild_menu(self) -> None:
        items: list[object] = []  # MenuItems and rumps.separator

        if self._session is not None:
            # 1. Static remaining time label (non-clickable)
            self._time_item.title = menu_label(self._session, time.time())
            items.append(self._time_item)
            items.append(rumps.separator)
            # 2. Duration overrides
            items.extend(self._duration_items())
            items.append(rumps.separator)
            # 3. Cancel
            items.append(rumps.MenuItem("Cancel", callback=self._cancel))
        else:
            items.extend(self._duration_items())

        items.append(rumps.separator)
        show_time_item = rumps.MenuItem(
            "Show time in menu bar", callback=self._toggle_show_time
        )
        show_time_item.state = self._settings.show_time
        items.append(show_time_item)
        items.append(rumps.MenuItem("Exit", callback=self._exit))

        self.menu.clear()
        self.menu = items

    def _refresh_title(self) -> None:
        if self._session is None:
            self.title = ICON_OFF
        else:
            self.title = bar_title(self._session, time.time(), self._settings.show_time)

    # ------------------------------------------------------------------ #
    #  Actions                                                           #
    # ------------------------------------------------------------------ #

    def _start(self, duration: Duration) -> None:
        self._caffeinate.start(duration.seconds)
        self._session = Session(started_at=time.time(), duration=duration)
        self._refresh_title()
        self._rebuild_menu()

    def _end_session(self) -> None:
        self._session = None
        self._refresh_title()
        self._rebuild_menu()

    def _cancel(self, _sender: rumps.MenuItem | None = None) -> None:
        self._caffeinate.stop()
        self._end_session()

    def _toggle_show_time(self, _sender: rumps.MenuItem | None = None) -> None:
        self._settings = replace(self._settings, show_time=not self._settings.show_time)
        save_settings(self._settings_path, self._settings)
        self._refresh_title()
        self._rebuild_menu()

    def _exit(self, _sender: rumps.MenuItem | None = None) -> None:
        self._caffeinate.stop()
        rumps.quit_application()

    # ------------------------------------------------------------------ #
    #  Periodic tick                                                     #
    # ------------------------------------------------------------------ #

    @rumps.timer(1)
    def _tick(self, _timer: rumps.Timer) -> None:
        if self._session is None:
            return
        if not self._caffeinate.running:
            # caffeinate finished on its own (-t elapsed or it was killed).
            self._end_session()
            return
        self._refresh_title()
        # Keep the menu label fresh for when the menu opens
        self._time_item.title = menu_label(self._session, time.time())
