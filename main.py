import json
import os
import sys
import threading
import time
import winsound

import keyboard
import ctypes

from recorder import Recorder
from transcriber import Transcriber
from tray import TrayIcon
from typer import type_text

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Wenn kein Konsolenfenster vorhanden (pythonw.exe), stdout/stderr in Logdatei umleiten
if sys.stdout is None or sys.stderr is None:
    log_path = os.path.join(BASE_DIR, "voice-tool.log")
    log_file = open(log_path, "a", encoding="utf-8", buffering=1)
    sys.stdout = log_file
    sys.stderr = log_file


def load_config():
    path = os.path.join(BASE_DIR, "config.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def beep_start():
    winsound.Beep(880, 80)


def beep_stop():
    winsound.Beep(660, 80)


def main():
    config = load_config()
    shortcut = config["shortcut"]
    mode = config["mode"]
    sample_rate = config["sample_rate"]
    delay_ms = config["type_delay_ms"]

    recorder = Recorder(sample_rate=sample_rate)
    transcriber = Transcriber(
        model_name=config["whisper_model"],
        language=config["language"],
    )

    stop_event = threading.Event()
    tray = TrayIcon(on_quit=stop_event.set)
    tray.start()

    def process_audio():
        audio = recorder.stop()
        duration = recorder.get_duration()
        print(f"[Recorder] Aufnahmedauer: {duration:.2f}s")
        if audio is not None:
            try:
                print(f"[Recorder] Audio: len={len(audio)} dtype={audio.dtype} min={audio.min()} max={audio.max()}")
            except Exception:
                print(f"[Recorder] Audio: len={len(audio)}")
        beep_stop()
        tray.set_processing()
        if audio is not None and len(audio) > 0 and recorder.get_duration() >= 0.3:
            # Normalisiere/skalieren bei sehr kleinem Pegel, damit VAD/ASR etwas zu erkennen hat
            try:
                peak = float(max(abs(audio.min()), abs(audio.max())))
            except Exception:
                peak = 0.0
            scale = 1.0
            if peak > 0 and peak < 0.01:
                scale = 0.8 / peak
                print(f"[Main] Sehr leiser Pegel erkannt (peak={peak:.6f}), skaliere Audio mit Faktor {scale:.1f}")
                audio = audio * scale
            else:
                print(f"[Main] Pegel: {peak:.6f}, keine Skalierung")

            # Transkription (VAD evtl. deaktiviert im Transcriber für Tests)
            text = transcriber.transcribe(audio)
            if text:
                print(f"[Transkription] {text}")
            else:
                print("[Transkription] (leer)")
            if text:
                    # Versuche, in das Fenster zu tippen, das vor der Aufnahme aktiv war
                    try:
                        type_text(text, delay_ms=delay_ms, hwnd=process_audio._target_hwnd)
                    except Exception:
                        type_text(text, delay_ms=delay_ms)
        tray.set_recording(False)

    if mode == "push_to_talk":
        print(f"[Push-to-Talk] Shortcut: {shortcut}  |  Gedrückt halten zum Sprechen.")

        def on_press(_):
            if not recorder._recording:
                # Aktives Fenster vor der Aufnahme merken
                try:
                    process_audio._target_hwnd = ctypes.windll.user32.GetForegroundWindow()
                except Exception:
                    process_audio._target_hwnd = None
                recorder.start()
                beep_start()
                tray.set_recording(True)

        def on_release(_):
            if recorder._recording:
                threading.Thread(target=process_audio, daemon=True).start()

        key = shortcut.split("+")[-1]
        modifiers = shortcut.split("+")[:-1]

        def on_press_filtered(e):
            if all(keyboard.is_pressed(mod) for mod in modifiers):
                on_press(e)

        keyboard.on_press_key(key, on_press_filtered)
        keyboard.on_release_key(key, on_release)

    elif mode == "toggle":
        print(f"[Toggle] Shortcut: {shortcut}  |  Einmal drücken = Start, nochmal = Stop.")

        def on_toggle(_):
            if not recorder._recording:
                try:
                    process_audio._target_hwnd = ctypes.windll.user32.GetForegroundWindow()
                except Exception:
                    process_audio._target_hwnd = None
                recorder.start()
                beep_start()
                tray.set_recording(True)
            else:
                threading.Thread(target=process_audio, daemon=True).start()

        keyboard.add_hotkey(shortcut, on_toggle)

    else:
        print(f"[Fehler] Unbekannter Modus: {mode}")
        sys.exit(1)

    print("Voice Tool läuft. Strg+C zum Beenden.")
    try:
        while not stop_event.is_set():
            time.sleep(0.1)
    except KeyboardInterrupt:
        pass

    print("Beende...")
    keyboard.unhook_all()


if __name__ == "__main__":
    main()
