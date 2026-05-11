import sounddevice as sd
import numpy as np
import threading
import wave
import os


class Recorder:
    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate
        self._frames = []
        self._recording = False
        self._stream = None
        self._lock = threading.Lock()

    def start(self):
        self._frames = []
        self._recording = True
        try:
            in_device = sd.default.device[0] if isinstance(sd.default.device, tuple) else sd.default.device
        except Exception:
            in_device = None
        try:
            dev_info = sd.query_devices(in_device, 'input') if in_device is not None else None
        except Exception:
            dev_info = None
        print(f"[Recorder] sample_rate={self.sample_rate} device_index={in_device} device_info={dev_info}")

        self._stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype="float32",
            callback=self._callback,
        )
        self._stream.start()

    def _callback(self, indata, _frames, _time, _status):
        if self._recording:
            with self._lock:
                self._frames.append(indata.copy())

    def stop(self):
        self._recording = False
        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None
        with self._lock:
            if not self._frames:
                return None
            audio = np.concatenate(self._frames, axis=0).flatten()
        # Diagnostics: RMS and peak
        try:
            rms = float(np.sqrt(np.mean(audio.astype('float64') ** 2)))
            peak = float(np.max(np.abs(audio)))
            print(f"[Recorder] RMS={rms:.6f} peak={peak:.6f}")
        except Exception:
            pass

        # Save a debug WAV to workspace for manual inspection
        try:
            out_path = os.path.join(os.path.dirname(__file__), "debug_recording.wav")
            # convert float32 (-1..1) to int16
            audio_int16 = np.int16(np.clip(audio, -1.0, 1.0) * 32767)
            with wave.open(out_path, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(self.sample_rate)
                wf.writeframes(audio_int16.tobytes())
            print(f"[Recorder] Debug WAV geschrieben: {out_path}")
        except Exception as e:
            print(f"[Recorder][Fehler] Debug WAV konnte nicht geschrieben werden: {e}")

        return audio

    def get_duration(self):
        with self._lock:
            total_frames = sum(len(f) for f in self._frames)
        return total_frames / self.sample_rate
