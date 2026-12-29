"""Entry point for J.A.R.V.I.S. — Windows Voice Assistant."""

from __future__ import annotations

import argparse
import sys
import time
import traceback

from jarvis.config import DATA_DIR, JarvisConfig


def _install_crash_logger() -> None:
    log_path = DATA_DIR / "jarvis.log"

    def _hook(exc_type, exc_val, exc_tb):
        try:
            from jarvis.security import redact_secrets

            ts = time.strftime("%Y-%m-%d %H:%M:%S")
            text = "".join(traceback.format_exception(exc_type, exc_val, exc_tb))
            with log_path.open("a", encoding="utf-8") as f:
                f.write(f"\n[{ts}] UNCAUGHT EXCEPTION:\n{redact_secrets(text)}\n")
        except Exception:
            pass
        sys.__excepthook__(exc_type, exc_val, exc_tb)

    sys.excepthook = _hook


def run_self_test(config: JarvisConfig) -> int:
    print("=== J.A.R.V.I.S. Self-Test ===")
    ok_all = True

    # 1. Audio devices
    try:
        from jarvis.audio_io import AudioListener

        mics = AudioListener.list_input_devices()
        print(f"[PASS] Audio input devices detected: {len(mics)}")
    except Exception as exc:
        print(f"[FAIL] Audio devices: {exc}")
        ok_all = False

    # 2. SpeechRecognition
    try:
        import speech_recognition as sr

        print(f"[PASS] SpeechRecognition {sr.__version__} ready")
    except Exception as exc:
        print(f"[WARN] SpeechRecognition not ready yet: {exc}")
        ok_all = False

    # 3. edge-tts
    try:
        import edge_tts

        print(f"[PASS] edge-tts available (voice: {config.edge_voice})")
    except Exception as exc:
        print(f"[WARN] edge-tts unavailable (will use Windows SAPI fallback): {exc}")

    # 4. System tools
    try:
        from jarvis.system_tools import SystemTools

        tools = SystemTools()
        print(f"[PASS] Time: {tools.get_time()}")
        print(f"[PASS] {tools.get_system_status()}")
        vol = tools.get_volume()
        bri = tools.get_brightness()
        print(f"[PASS] Volume: {vol}% | Brightness: {bri}%")
    except Exception as exc:
        print(f"[FAIL] SystemTools: {exc}")
        ok_all = False

    # 5. Brain local routing (safe non-destructive checks)
    try:
        from jarvis.brain import JarvisBrain

        brain = JarvisBrain(config, tools)
        samples = [
            "what time is it",
            "what is 25 times 16",
            "system status",
            "tell me a joke",
        ]
        for s in samples:
            r = brain.process(s)
            print(f"[PASS] Brain('{s}') -> [{r.source}] {r.reply[:75]}")
    except Exception as exc:
        print(f"[FAIL] Brain: {exc}")
        ok_all = False

    # 6. Hotkey parser
    try:
        from jarvis.hotkey import parse_hotkey

        mods, vk = parse_hotkey(config.hotkey)
        print(f"[PASS] Hotkey '{config.hotkey}' parsed (mods={hex(mods)}, vk={hex(vk)})")
    except Exception as exc:
        print(f"[FAIL] Hotkey: {exc}")
        ok_all = False

    # 7. Gemini API key
    if config.gemini_api_key:
        print(f"[PASS] GEMINI_API_KEY configured (model: {config.gemini_model})")
    else:
        print("[INFO] GEMINI_API_KEY not set (optional). Add it in Settings or .env to enable AI chat & screen vision.")

    # 8. PyQt6
    try:
        from PyQt6.QtWidgets import QApplication  # noqa: F401

        print("[PASS] PyQt6 HUD ready")
    except Exception as exc:
        print(f"[FAIL] PyQt6: {exc}")
        ok_all = False

    print("=== Done ===")
    return 0 if ok_all else 1


def run_console(config: JarvisConfig) -> int:
    from jarvis.controller import JarvisController

    def on_msg(role: str, text: str, source: str) -> None:
        tag = "YOU" if role == "user" else f"JARVIS [{source.upper()}]"
        print(f"\n{tag}: {text}")

    done = {"flag": False}

    def on_action(action: str) -> None:
        if action == "quit":
            done["flag"] = True

    ctrl = JarvisController(
        config=config,
        on_message=on_msg,
        on_action=on_action,
        on_status_text=lambda s: print(f"[status] {s}"),
    )
    print("J.A.R.V.I.S. Console Mode. Speak after saying 'Jarvis', press", config.hotkey, "or type commands below.")
    print("Type 'quit' to exit.\n")
    ctrl.start(greet=True)
    try:
        while not done["flag"]:
            try:
                line = input("> ").strip()
            except EOFError:
                break
            if not line:
                continue
            if line.lower() in ("quit", "exit"):
                break
            ctrl.submit_text(line)
            time.sleep(0.2)
    except KeyboardInterrupt:
        pass
    finally:
        ctrl.stop()
    return 0


def main() -> int:
    _install_crash_logger()
    from jarvis.security import harden_local_permissions

    harden_local_permissions()
    parser = argparse.ArgumentParser(description="J.A.R.V.I.S. — Personal Voice Assistant for Windows")
    parser.add_argument("--no-gui", action="store_true", help="Run in terminal/console mode without the HUD")
    parser.add_argument("--standby", action="store_true", help="Start quietly as standby orb on desktop (no startup pop/greeting)")
    parser.add_argument("--self-test", action="store_true", help="Run diagnostics and exit")
    parser.add_argument("--install-autostart", action="store_true", help="Register Windows startup (standby) and create shortcuts")
    parser.add_argument("--remove-autostart", action="store_true", help="Remove Windows startup registration")
    args = parser.parse_args()

    config = JarvisConfig.load()

    if args.install_autostart:
        from jarvis.autostart import install_shortcuts, set_autostart

        ok = set_autostart(True)
        created = install_shortcuts()
        print(f"[{'PASS' if ok else 'FAIL'}] Windows startup (standby orb) enabled")
        for k, v in created.items():
            print(f"[PASS] Created {k}: {v}")
        return 0 if ok else 1

    if args.remove_autostart:
        from jarvis.autostart import set_autostart

        ok = set_autostart(False)
        print(f"[{'PASS' if ok else 'FAIL'}] Windows startup removed")
        return 0 if ok else 1

    if args.self_test:
        return run_self_test(config)

    from jarvis.autostart import acquire_single_instance, release_single_instance

    if not acquire_single_instance():
        return 0

    try:
        if args.no_gui:
            return run_console(config)

        from jarvis.hud import run_hud

        return run_hud(config, standby=args.standby)
    finally:
        release_single_instance()


if __name__ == "__main__":
    sys.exit(main())
