from __future__ import annotations

import json
import os
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, Optional


class OpenHarmonyController:
    """Owns PC-side OpenHarmony control for the CSDI_HW project."""

    def __init__(self, device_id: Optional[str] = None):
        self.device_id = device_id
        self._display_size: Optional[tuple[int, int]] = None

    def _hdc_base(self) -> list[str]:
        base = ["hdc"]
        if self.device_id:
            base.extend(["-t", self.device_id])
        return base

    def _run(self, args: list[str], timeout: int = 30, check: bool = True) -> str:
        result = subprocess.run(
            self._hdc_base() + args,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
        if check and result.returncode != 0:
            raise RuntimeError(
                f"Command failed ({result.returncode}): {' '.join(self._hdc_base() + args)}\n"
                f"stdout: {result.stdout}\nstderr: {result.stderr}"
            )
        return (result.stdout or result.stderr).strip()

    def shell(self, command: str, timeout: int = 30, check: bool = True) -> str:
        return self._run(["shell", command], timeout=timeout, check=check)

    def recv(self, remote_path: str, local_path: str):
        target = os.path.abspath(local_path)
        Path(target).parent.mkdir(parents=True, exist_ok=True)
        self._run(["file", "recv", remote_path, target], timeout=60)

    def get_display_size(self) -> tuple[int, int]:
        if self._display_size is not None:
            return self._display_size

        output = self.shell("hidumper -s RenderService -a screen", check=False)
        width = 720
        height = 1280
        for line in output.splitlines():
            if "activeMode:" not in line:
                continue
            parts = line.replace(",", " ").split()
            for index, part in enumerate(parts):
                if "width=" in part:
                    width = int(part.split("=")[-1])
                if "height=" in part:
                    height = int(part.split("=")[-1])
                if part == "width" and index + 2 < len(parts):
                    width = int(parts[index + 2])
                if part == "height" and index + 2 < len(parts):
                    height = int(parts[index + 2])
        self._display_size = (width, height)
        return self._display_size

    def screenshot(self, path: str) -> str:
        path = os.path.abspath(path)
        remote_path = f"/data/local/tmp/csdi_{int(time.time() * 1000)}.png"
        self.shell(f"uitest screenCap -p {remote_path}")
        time.sleep(1)
        self.recv(remote_path, path)
        return path

    def screenshot_base64(self) -> str:
        with tempfile.TemporaryDirectory() as tmpdir:
            image_path = os.path.join(tmpdir, "screen.png")
            self.screenshot(image_path)
            return Path(image_path).read_bytes().hex()

    def click(self, x: int, y: int, timeout: int = 8):
        self.shell(f"uitest uiInput click {int(x)} {int(y)}", timeout=timeout)

    def long_click(self, x: int, y: int, timeout: int = 8):
        self.shell(f"uitest uiInput longClick {int(x)} {int(y)}", timeout=timeout)

    def double_click(self, x: int, y: int):
        self.click(x, y)
        time.sleep(0.15)
        self.click(x, y)

    def input_text(self, text: str):
        escaped = json.dumps(text, ensure_ascii=False)
        self.shell(f"uitest uiInput inputText 0 0 {escaped}")

    def swipe_with_coords(self, x1: int, y1: int, x2: int, y2: int, velocity: int = 2000, timeout: int = 12):
        self.shell(f"uitest uiInput swipe {int(x1)} {int(y1)} {int(x2)} {int(y2)} {int(velocity)}", timeout=timeout)

    def swipe(self, direction: str, scale: float = 0.55):
        width, height = self.get_display_size()
        center_x = width // 2
        center_y = height // 2
        if direction == "up":
            self.swipe_with_coords(center_x, int(height * 0.75), center_x, int(height * (0.75 - scale * 0.45)))
            return
        if direction == "down":
            self.swipe_with_coords(center_x, int(height * 0.35), center_x, int(height * (0.35 + scale * 0.45)))
            return
        if direction == "left":
            self.swipe_with_coords(int(width * 0.75), center_y, int(width * (0.75 - scale * 0.45)), center_y)
            return
        if direction == "right":
            self.swipe_with_coords(int(width * 0.25), center_y, int(width * (0.25 + scale * 0.45)), center_y)
            return
        raise ValueError(f"Unsupported direction: {direction}")

    def keyevent(self, key: str):
        if key.lower() == "home":
            self.shell("uitest uiInput keyEvent Home")
            return
        if key.lower() == "back":
            self.shell("uitest uiInput keyEvent Back")
            return
        if key.lower() == "power":
            self.shell("uitest uiInput keyEvent Power")
            return
        self.shell(f"uitest uiInput keyEvent {key}")

    def home(self):
        self.keyevent("Home")

    def back(self):
        self.keyevent("Back")

    def power(self):
        self.keyevent("Power")

    def wakeup(self):
        self.shell("power-shell wakeup", check=False)

    def ensure_awake_and_unlock(self):
        self.wakeup()
        time.sleep(0.5)
        try:
            self.swipe_with_coords(360, 1180, 360, 140, 4000, timeout=5)
        except Exception:
            # Some devices already stay unlocked, while lock-screen swipe can hang.
            pass
        time.sleep(1)

    def stabilize_foreground(self):
        # On the current device image, Back + Power + Wakeup tends to drop
        # ScreenLockWindow below the app window more reliably than swipe alone.
        try:
            self.back()
        except Exception:
            pass
        time.sleep(0.5)
        try:
            self.power()
        except Exception:
            pass
        time.sleep(0.8)
        self.wakeup()
        time.sleep(1)

    def dismiss_known_popup(self):
        # Known dialog buttons observed on the current course device image.
        self.click(215, 725)
        time.sleep(0.8)

    def dismiss_info_popup(self):
        self.click(360, 703)
        time.sleep(0.8)

    def start_ability(self, bundle_name: str, ability_name: str):
        self._run(["shell", "aa", "start", "-a", ability_name, "-b", bundle_name], timeout=30)

    def stop_app(self, bundle_name: str):
        self._run(["shell", "aa", "force-stop", bundle_name], timeout=30)

    def dump_window_state(self) -> str:
        return self.shell("hidumper -s WindowManagerService -a -a", timeout=8, check=False)

    def current_state(self) -> Dict[str, Any]:
        width, height = self.get_display_size()
        try:
            window_dump = self.dump_window_state()
        except Exception as exc:
            window_dump = f"<window_dump_unavailable: {exc}>"
        return {
            "device_id": self.device_id,
            "display": {"width": width, "height": height},
            "window_dump": window_dump,
        }

    def get_focus_window_id(self) -> Optional[int]:
        dump = self.dump_window_state()
        for line in dump.splitlines():
            if line.startswith("Focus window:"):
                try:
                    return int(line.split(":", 1)[1].strip())
                except ValueError:
                    return None
        return None

    def is_screen_locked(self) -> bool:
        focus_id = self.get_focus_window_id()
        if focus_id == 1:
            return True
        dump = self.dump_window_state()
        return "ScreenLockWindow" in dump and "Focus window: 1" in dump

    def ensure_interactive_foreground(self, retries: int = 5):
        for _ in range(retries):
            try:
                if not self.is_screen_locked():
                    return
            except Exception:
                pass
            self.stabilize_foreground()
            time.sleep(1)
            try:
                if not self.is_screen_locked():
                    return
            except Exception:
                pass
            self.ensure_awake_and_unlock()
            time.sleep(1)
        raise RuntimeError("Device stayed on ScreenLockWindow after retries")
