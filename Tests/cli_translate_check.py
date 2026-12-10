"""Checks that BetterWisprCLI refuses --translate for the right reason, before any model loads.

Run after `swift build`; it uses the debug CLI and needs no model, audio or network.
"""
import pathlib
import subprocess
import sys

CLI = pathlib.Path(__file__).resolve().parent.parent / ".build" / "debug" / "BetterWisprCLI"


def refusal(*arguments: str) -> str:
    result = subprocess.run([str(CLI), *arguments], capture_output=True, text=True, timeout=60)
    assert result.returncode != 0, f"{arguments} should fail, got exit 0 and {result.stdout!r}"
    return result.stderr + result.stdout


def main() -> None:
    if not CLI.exists():
        sys.exit(f"Build the CLI first: {CLI} is missing.")
    # Only English is a Whisper translate target.
    message = refusal("--media", "missing.wav", "--model", "whisper-small", "--translate", "fr")
    assert "--translate only supports en (English)." in message, message
    # Translation is a pass over media chunks, so it needs --media.
    message = refusal("--transcribe-file", "missing.wav", "--model", "whisper-small", "--translate", "en")
    assert "--translate works with --media." in message, message
    # Parakeet and Whisper Turbo were not trained to translate.
    for model in ("parakeet-v3", "whisper-turbo"):
        message = refusal("--media", "missing.wav", "--model", model, "--translate", "en")
        assert "This model can’t translate. Pick Whisper Large v3 or Whisper Small" in message, (model, message)
    print("CLI translate checks passed (language, command and model refusals).")


if __name__ == "__main__":
    main()
