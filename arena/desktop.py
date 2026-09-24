"""Keeping the human at the computer and the game window out of each other's way (Windows).

- The game window is moved to a screen corner as soon as it appears.
- Focus goes back to whatever window was active before the game stole it.
- During a run the window's input is disabled (EnableWindow(FALSE)): it keeps rendering and
  can be watched, but mouse and keyboard never reach it, so a person cannot disturb the run.
  The Player does not need input: its tools act through the mod, not through the OS.

On other platforms every function is a no-op.
"""

import ctypes
import os
import subprocess
from ctypes import wintypes

WINDOWS = os.name == "nt"
JAVA_NAMES = {"java.exe", "javaw.exe"}

if WINDOWS:
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    try:
        user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))  # per-monitor v2: real pixels
    except (AttributeError, OSError):
        pass
    EnumWindowsProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
SW_SHOWNOACTIVATE = 4
SPI_GETWORKAREA = 0x0030
VK_MENU = 0x12
KEYEVENTF_KEYUP = 0x0002


def _pid_of(hwnd) -> int:
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value


def _process_name(pid: int) -> str:
    handle = kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(1024)
        size = wintypes.DWORD(len(buf))
        if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
            return os.path.basename(buf.value).lower()
        return ""
    finally:
        kernel32.CloseHandle(handle)


def java_windows(pid: int | None = None) -> set[int]:
    """Visible top-level windows owned by Java processes (or by one pid)."""
    if not WINDOWS:
        return set()
    found: set[int] = set()

    def visit(hwnd, _):
        if user32.IsWindowVisible(hwnd) and user32.GetWindowTextLengthW(hwnd) > 0:
            owner = _pid_of(hwnd)
            if (pid is not None and owner == pid) or (pid is None and _process_name(owner) in JAVA_NAMES):
                found.add(hwnd)
        return True

    user32.EnumWindows(EnumWindowsProc(visit), 0)
    return found


def listener_pid(port: int) -> int | None:
    """The process listening on 127.0.0.1:<port> (the game client)."""
    out = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True).stdout
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 5 and parts[1] == f"127.0.0.1:{port}" and parts[3] == "LISTENING":
            return int(parts[4])
    return None


def foreground() -> int | None:
    return user32.GetForegroundWindow() if WINDOWS else None


def restore_focus(hwnd: int | None):
    """Gives focus back. A synthetic Alt tap lifts Windows' foreground lock for this call."""
    if not WINDOWS or not hwnd or not user32.IsWindow(hwnd):
        return
    user32.keybd_event(VK_MENU, 0, 0, 0)
    user32.SetForegroundWindow(hwnd)
    user32.keybd_event(VK_MENU, 0, KEYEVENTF_KEYUP, 0)


def place(hwnd: int, corner: str = "top-right", width: int = 1280, height: int = 720):
    """Moves the window into a corner of the primary monitor's work area without activating it.

    width/height are the size of the game picture (client area), e.g. 1280x720 for 720p recordings;
    the window frame is added around it.
    """
    if not WINDOWS:
        return
    area = wintypes.RECT()
    user32.SystemParametersInfoW(SPI_GETWORKAREA, 0, ctypes.byref(area), 0)
    if user32.IsZoomed(hwnd):
        user32.ShowWindow(hwnd, SW_SHOWNOACTIVATE)
    frame = wintypes.RECT(0, 0, width, height)
    style = user32.GetWindowLongW(hwnd, -16)     # GWL_STYLE
    exstyle = user32.GetWindowLongW(hwnd, -20)   # GWL_EXSTYLE
    user32.AdjustWindowRectEx(ctypes.byref(frame), style, False, exstyle)
    width, height = frame.right - frame.left, frame.bottom - frame.top
    x = area.right - width if "right" in corner else area.left
    y = area.bottom - height if "bottom" in corner else area.top
    user32.SetWindowPos(hwnd, None, x, y, width, height, SWP_NOZORDER | SWP_NOACTIVATE)


def lock_input(hwnd: int, locked: bool = True):
    """Disabled windows receive no mouse or keyboard input but keep rendering."""
    if WINDOWS and hwnd and user32.IsWindow(hwnd):
        user32.EnableWindow(hwnd, not locked)
