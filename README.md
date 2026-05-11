# whisper-voice-typer

Aus Langeweile gebaut. Drücke eine Taste, red was du willst, Text erscheint wo dein Cursor ist.

## Was es macht

Globaler Hotkey → Mikrofon an → loslassen → Whisper transkribiert → Text wird ins aktive Fenster eingefügt. Funktioniert überall: Browser, Editor, Chat, egal.

## Installation

```bash
pip install -r requirements.txt
```

Dann `start.bat` ausführen (UAC-Dialog mit Ja bestätigen — Admin-Rechte sind für globale Hotkeys nötig).

## Konfiguration

`config.json`:

```json
{
  "shortcut": "alt+shift",
  "mode": "push_to_talk",
  "whisper_model": "base",
  "language": "de",
  "sample_rate": 16000,
  "type_delay_ms": 10
}
```

| Feld | Beschreibung |
|---|---|
| `shortcut` | Tastenkombination, z.B. `alt+shift`, `ctrl+alt+space`, `f9` |
| `mode` | `push_to_talk` (halten) oder `toggle` (einmal drücken = an, nochmal = aus) |
| `whisper_model` | `tiny`, `base`, `small`, `medium`, `large` — größer = genauer, aber langsamer |
| `language` | Sprachcode, z.B. `de`, `en`, `tr` |

## Hinweis

Falls `alt+shift` nicht reagiert: Windows nutzt diese Kombination standardmäßig zum Umschalten der Tastatursprache. In dem Fall einfach einen anderen Shortcut in `config.json` eintragen.
