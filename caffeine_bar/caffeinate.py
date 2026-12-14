"""Adapter for the macOS `caffeinate` command."""

import os
import subprocess

STOP_TIMEOUT_SECONDS = 2


class Caffeinate:
    """Runs one `caffeinate` process at a time."""

    def __init__(self) -> None:
        self._proc: subprocess.Popen[bytes] | None = None

    @property
    def running(self) -> bool:
        return self._proc is not None and self._proc.poll() is None

    def start(self, seconds: int) -> None:
        """Start caffeinate for seconds (0 = indefinitely), replacing any run."""
        self.stop()
        # -w ties caffeinate to this process, so it exits if the app dies.
        cmd = ["caffeinate", "-d", "-i", "-s", "-w", str(os.getpid())]
        if seconds > 0:
            cmd += ["-t", str(seconds)]
        self._proc = subprocess.Popen(cmd)

    def stop(self) -> None:
        if self._proc is not None and self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=STOP_TIMEOUT_SECONDS)
            except subprocess.TimeoutExpired:
                self._proc.kill()
        self._proc = None
