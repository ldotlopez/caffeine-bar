
import argparse
import os
import time
import subprocess
import rumps
from .consts import DURATIONS, ICON_ON, ICON_OFF   

class CaffeineApp(rumps.App):
    def __init__(self, show_time: bool = False):
        super().__init__(ICON_OFF, quit_button=None)
        self._show_time = show_time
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

    def _remaining_label(self) -> str:
        if self._start_time is None:
            raise ValueError()
        if self._duration is None:
            raise ValueError()
        
        """For the static (non-live) menu item."""
        if self._duration == 0:
            elapsed = int(time.time() - self._start_time)
            return f"∞  elapsed {self._fmt(elapsed)}"
        remaining = max(0, self._duration - int(time.time() - self._start_time))
        return f"⏱ {self._fmt(remaining)} remaining"

    def _bar_title(self) -> str:
        """Status bar title: icon only, or icon + live countdown if --show-time."""
        if not self._show_time:
            return ICON_ON
        if self._duration == 0:
            elapsed = int(time.time() - self._start_time)
            return f"{ICON_ON} ∞ {self._fmt(elapsed)}"
        remaining = max(0, self._duration - int(time.time() - self._start_time))
        return f"{ICON_ON} {self._fmt(remaining)}"

    @staticmethod
    def _fmt(seconds: int) -> str:
        if seconds >= 3600:
            h, m = divmod(seconds // 60, 60)
            return f"{h}h {m:02d}m"
        m, s = divmod(seconds, 60)
        return f"{m}m {s:02d}s"

    def _rebuild_menu(self):
        items = []

        if self.is_running:
            # 1. Static remaining time label (non-clickable)
            self._time_item.title = self._remaining_label()
            items.append(self._time_item)
            items.append(rumps.separator)
            # 2. Duration overrides
            for label, seconds in DURATIONS:
                def make_cb(secs=seconds):
                    def cb(_): self._start(secs)
                    return cb
                items.append(rumps.MenuItem(label, callback=make_cb()))
            items.append(rumps.separator)
            # 3. Cancel
            items.append(rumps.MenuItem("Cancel", callback=self._cancel))
        else:
            for label, seconds in DURATIONS:
                def make_cb(secs=seconds):
                    def cb(_): self._start(secs)
                    return cb
                items.append(rumps.MenuItem(label, callback=make_cb()))

        items.append(rumps.separator)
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

        # Always update the bar title (respects --show-time flag internally)
        self.title = self._bar_title()
        # Always keep the menu label fresh for when the menu opens
        self._time_item.title = self._remaining_label()
