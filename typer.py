import pyperclip
import pyautogui
import time
import ctypes


def _set_foreground(hwnd: int) -> bool:
    try:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        cur_thread = kernel32.GetCurrentThreadId()
        fg_hwnd = user32.GetForegroundWindow()
        fg_thread = user32.GetWindowThreadProcessId(fg_hwnd, None)
        if fg_thread and fg_thread != cur_thread:
            user32.AttachThreadInput(fg_thread, cur_thread, True)
            user32.SetForegroundWindow(hwnd)
            user32.BringWindowToTop(hwnd)
            user32.AttachThreadInput(fg_thread, cur_thread, False)
        else:
            user32.SetForegroundWindow(hwnd)
        return True
    except Exception:
        return False


def type_text(text: str, delay_ms: int = 10, hwnd: int = None):
    if not text:
        return

    # Wenn ein Fensterhandle übergeben wurde, versuchen wir, dieses Fenster
    # wieder in den Vordergrund zu bringen, bevor wir einfügen.
    if hwnd is not None:
        _set_foreground(hwnd)
        time.sleep(0.15)

    # Clipboard-Methode: zuverlässiger für Sonderzeichen und Umlaute
    previous = pyperclip.paste()
    pyperclip.copy(text)
    time.sleep(0.05)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(delay_ms / 1000)
    pyperclip.copy(previous)
