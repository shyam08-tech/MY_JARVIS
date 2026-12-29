# J.A.R.V.I.S. — Personal Voice Assistant for Windows

A sleek, floating **Arc-Reactor HUD** voice assistant built with Python, PyQt6, `sounddevice`, Google Speech Recognition, `edge-tts` British neural voice (with offline Windows SAPI fallback), and optional **Gemini AI** function calling & screen vision.

## Quick Start

1. **Double-click** `run_jarvis.bat` (or run `python main.py` in a terminal).
2. Say **"Hey Jarvis, what time is it?"**, press **`Ctrl+Space`**, or click the glowing orb!
3. **Double-click the orb** (or click `Console`) to open the glassmorphic chat drawer & typed command input.
4. *(Optional)* Click `⚙` (**Settings**) and paste a free `GEMINI_API_KEY` from [Google AI Studio](https://aistudio.google.com/) to unlock full conversational AI, natural multi-step commands, and screen vision!

### Launch Modes
- `python main.py` — Floating Arc-Reactor HUD + always-on wake word + global hotkey + system tray
- `python main.py --no-gui` — Lightweight terminal/voice mode
- `python main.py --self-test` — Run diagnostics across mic, STT, TTS, volume, brightness, hotkey, and brain

## Controls
- **Left-click orb**: Listen now (also interrupts Jarvis mid-sentence — *barge-in*)
- **Global hotkey `Ctrl+Space`**: Listen from anywhere on Windows
- **Double-click orb**: Expand / collapse command console
- **Drag orb**: Move anywhere on screen (position is remembered)
- **Right-click orb / Tray icon**: Quick menu (Listen, Wake toggle, Console, Settings, Hide, Quit)

## Voice Command Examples
| Category | Say... |
|---|---|
| **Apps & Folders** | `"Open VS Code"`, `"Open Chrome"`, `"Close Notepad"`, `"Open Downloads"` |
| **Web & YouTube** | `"Play Blinding Lights on YouTube"`, `"Search Google for Python tutorials"`, `"Open GitHub"` |
| **Volume & Brightness** | `"Set volume to 60"`, `"Volume up"`, `"Mute"`, `"Set brightness to 80"`, `"Dim the screen"` |
| **System & Power** | `"System status"`, `"Battery"`, `"Top processes"`, `"Lock PC"`, `"Sleep PC"`, `"Cancel shutdown"` |
| **Media & Windows** | `"Pause"`, `"Next song"`, `"Minimize window"`, `"Show desktop"`, `"Snap left"` |
| **Files & Clipboard** | `"Find file report"`, `"Read my clipboard"`, `"Copy hello world"` |
| **Notes & Memory** | `"Take a note buy groceries"`, `"Read my notes"`, `"Remember my exam is on Friday"` |
| **Timers & Reminders** | `"Set a timer for 5 minutes"`, `"Remind me in 30 seconds to stretch"`, `"Remind me at 7:30 pm to study"` |
| **Typing & Shortcuts** | `"Type hello everyone"`, `"New tab"`, `"Close tab"`, `"Refresh page"`, `"Scroll down"` |
| **Screen & Vision** | `"Take a screenshot"`, `"What's on my screen?"` *(Gemini key required for vision)* |
| **Info & Fun** | `"Weather in Delhi"`, `"What is 25 times 48"`, `"Who is Nikola Tesla?"`, `"Tell me a joke"` |
| **Jarvis Controls** | `"Open settings"`, `"Clear chat"`, `"Stop listening"`, `"Exit Jarvis"` |

## Privacy & Data
- All notes, reminders, memory, config, and screenshots are stored locally under `data/`.
- API keys are saved strictly in your local `.env` file and never sent anywhere except Google's Gemini API.
