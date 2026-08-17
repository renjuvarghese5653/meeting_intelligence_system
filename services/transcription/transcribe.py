import json
import subprocess
import sys
from pathlib import Path


PARAKEET_CLI = (
    Path.home()
    / "parakeet.cpp/build/examples/cli/parakeet-cli"
)

MODEL = (
    Path.home()
    / "parakeet.cpp/models/tdt-0.6b-v3-q8_0.gguf"
)


def main():

    if len(sys.argv) != 3:
        print(
            "Usage: python transcribe.py "
            "<audio.wav> "
            "<output.json>"
        )
        sys.exit(1)

    audio_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    if not audio_path.exists():
        raise FileNotFoundError(
            f"Audio file not found: {audio_path}"
        )

    if not PARAKEET_CLI.exists():
        raise FileNotFoundError(
            f"Parakeet CLI not found: {PARAKEET_CLI}"
        )

    if not MODEL.exists():
        raise FileNotFoundError(
            f"Parakeet model not found: {MODEL}"
        )

    command = [
        str(PARAKEET_CLI),
        "transcribe",
        "--model",
        str(MODEL),
        "--input",
        str(audio_path),
        "--decoder",
        "tdt",
        "--timestamps",
        "--json",
    ]

    print("Running Parakeet...")

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=3600,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Parakeet failed:\n{result.stderr}"
        )

    output = result.stdout.strip()

    if not output:
        raise RuntimeError(
            "Parakeet returned empty output."
        )

    try:
        transcript = json.loads(output)
    except json.JSONDecodeError as e:
        raise RuntimeError(
            f"Could not parse Parakeet JSON:\n{output}"
        ) from e

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(output_path, "w") as f:
        json.dump(
            transcript,
            f,
            indent=2,
        )

    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()