import os
import subprocess
import time
from dataclasses import replace
from pathlib import Path

import rumps

from .consts import DURATIONS, ICON_OFF, ICON_ON
from .settings import Settings, save_settings


class CaffeineApp(rumps.App):
    def __init__(self, settings: Settings, settings_path: Path) -> None:
        super().__init__(ICON_OFF, quit_button=None)
        self._settings = settings
        self._settings_path = settings_path
        self._proc: subprocess.Popen | None = None
        self._start_time: float | None = None
        self._duration: int | None = None   # 0 = indefinite
        self._time_item = rumps.MenuItem("")  # non-clickable label
        self._time_item.set_callback(None)
        self._rebuild_menu()

    @property
    def is_running(self) -> bool:
        return self._proc is not None and self._proc.poll() is None

    # ------------------------------------------------------------------ #
    #  Helpers                                                           #
    # ------------------------------------------------------------------ #

    def _seconds(self) -> int:
        """Elapsed seconds for an indefinite session, remaining seconds otherwise."""
        if self._start_time is None or self._duration is None:
            raise RuntimeError("no caffeinate session is active")
        elapsed = int(time.time() - self._start_time)
        if self._duration == 0:
            return elapsed
        return max(0, self._duration - elapsed)

    def _remaining_label(self) -> str:
        """Text for the non-clickable time item in the menu."""
        if self._duration == 0:
            return f"∞  elapsed {self._fmt(self._seconds())}"
        return f"⏱ {self._fmt(self._seconds())} remaining"

    def _bar_title(self) -> str:
        """Status bar title: icon only, or icon + live time if show_time is on."""
        if not self._settings.show_time:
            return ICON_ON
        if self._duration == 0:
            return f"{ICON_ON} ∞ {self._fmt(self._seconds())}"
        return f"{ICON_ON} {self._fmt(self._seconds())}"

    @staticmethod
    def _fmt(seconds: int) -> str:
        if seconds >= 3600:
            h, m = divmod(seconds // 60, 60)
            return f"{h}h {m:02d}m"
        m, s = divmod(seconds, 60)
        return f"{m}m {s:02d}s"

    def _duration_items(self) -> list[rumps.MenuItem]:
        return [
            rumps.MenuItem(label, callback=lambda _, secs=seconds: self._start(secs))
            for label, seconds in DURATIONS
        ]

    def _rebuild_menu(self) -> None:
        items = []

        if self.is_running:
            # 1. Static remaining time label (non-clickable)
            self._time_item.title = self._remaining_label()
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

    # ------------------------------------------------------------------ #
    #  Actions                                                             #
    # ------------------------------------------------------------------ #

    def _start(self, seconds: int):
        self._stop_process()
        # -w ties caffeinate to this process, so it exits if the app dies.
        cmd = ["caffeinate", "-d", "-i", "-s", "-w", str(os.getpid())]
        if seconds > 0:
            cmd += ["-t", str(seconds)]
        self._proc = subprocess.Popen(cmd)
        self._start_time = time.time()
        self._duration = seconds
        self.title = self._bar_title()
        self._rebuild_menu()

    def _cancel(self, _=None):
        self._stop_process()
        self.title = ICON_OFF
        self._rebuild_menu()

    def _stop_process(self):
        if self._proc and self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self._proc.kill()
        self._proc = None
        self._start_time = None
        self._duration = None

    def _toggle_show_time(self, _=None) -> None:
        self._settings = replace(self._settings, show_time=not self._settings.show_time)
        save_settings(self._settings_path, self._settings)
        if self.is_running:
            self.title = self._bar_title()
        self._rebuild_menu()

    def _exit(self, _=None):
        self._stop_process()
        rumps.quit_application()

    # ------------------------------------------------------------------ #
    #  Periodic tick                                                       #
    # ------------------------------------------------------------------ #

    @rumps.timer(1)
    def _tick(self, _):
        if not self.is_running:
            if self._proc is not None:
                self._proc = None
                self._start_time = None
                self._duration = None
                self.title = ICON_OFF
                self._rebuild_menu()
            return

        # Always update the bar title (respects the show_time setting)
        self.title = self._bar_title()
        # Always keep the menu label fresh for when the menu opens
        self._time_item.title = self._remaining_label()
