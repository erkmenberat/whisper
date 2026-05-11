import threading
from PIL import Image, ImageDraw
import pystray


def _make_icon(color: str) -> Image.Image:
    img = Image.new("RGB", (64, 64), color="black")
    draw = ImageDraw.Draw(img)
    draw.ellipse([8, 8, 56, 56], fill=color)
    return img


class TrayIcon:
    def __init__(self, on_quit):
        self._on_quit = on_quit
        self._icon = pystray.Icon(
            "voice-tool",
            _make_icon("green"),
            "Voice Tool — Bereit",
            menu=pystray.Menu(
                pystray.MenuItem("Beenden", self._quit)
            ),
        )
        self._thread = threading.Thread(target=self._icon.run, daemon=True)

    def start(self):
        self._thread.start()

    def set_recording(self, recording: bool):
        if recording:
            self._icon.icon = _make_icon("red")
            self._icon.title = "Voice Tool — Nimmt auf..."
        else:
            self._icon.icon = _make_icon("green")
            self._icon.title = "Voice Tool — Bereit"

    def set_processing(self):
        self._icon.icon = _make_icon("orange")
        self._icon.title = "Voice Tool — Transkribiert..."

    def _quit(self, icon, item):
        icon.stop()
        self._on_quit()
