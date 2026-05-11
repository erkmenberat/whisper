import numpy as np
from faster_whisper import WhisperModel


class Transcriber:
    def __init__(self, model_name="base", language="de"):
        self.language = language
        try:
            print(f"[Transcriber] Lade Whisper-Modell '{model_name}'...")
            self.model = WhisperModel(model_name, device="cpu", compute_type="int8")
            print("[Transcriber] Modell geladen.")
        except Exception as e:
            print(f"[Transcriber][Fehler] Modell konnte nicht geladen werden: {e}")
            self.model = None

    def transcribe(self, audio: np.ndarray) -> str:
        if self.model is None:
            print("[Transcriber][Fehler] Kein Modell verfügbar.")
            return ""
        try:
            # Für Debugging: VAD temporär ausschalten, falls Audio sehr leise ist
            segments, _ = self.model.transcribe(
                audio,
                language=self.language,
                beam_size=5,
                vad_filter=True,
            )
            seg_texts = [seg.text.strip() for seg in segments if getattr(seg, "text", None)]
            print(f"[Transcriber] Gefundene Segmente: {len(seg_texts)}")
            for i, s in enumerate(seg_texts, 1):
                print(f"[Transcriber] Segment {i}: {s}")
            text = " ".join(seg_texts)
            return text.strip()
        except Exception as e:
            print(f"[Transcriber][Fehler] Transkription schlug fehl: {e}")
            return ""
