import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent

AUDIO_DIR = PROJECT_ROOT / "data/audio"
TRANSCRIPT_DIR = PROJECT_ROOT / "data/transcripts"
ANALYSIS_DIR = PROJECT_ROOT / "data/analyses"


def run_command(command):
    print("\n>>>", " ".join(map(str, command)))

    result = subprocess.run(command)

    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed with exit code {result.returncode}"
        )


def main():

    if len(sys.argv) != 2:
        print("Usage: python pipeline.py <audio.wav>")
        sys.exit(1)

    audio_path = Path(sys.argv[1]).resolve()

    if not audio_path.exists():
        print(f"Audio file not found: {audio_path}")
        sys.exit(1)

    meeting_id = audio_path.stem

    TRANSCRIPT_DIR.mkdir(parents=True, exist_ok=True)
    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

    parakeet_json = (
        TRANSCRIPT_DIR / f"{meeting_id}.parakeet.json"
    )

    diarization_json = (
        TRANSCRIPT_DIR / f"{meeting_id}.diarization.json"
    )

    speaker_json = (
        TRANSCRIPT_DIR / f"{meeting_id}.speaker.json"
    )

    meeting_json = (
        ANALYSIS_DIR / f"{meeting_id}.meeting.json"
    )

    print("\n================================")
    print(" MEETING INTELLIGENCE PIPELINE")
    print("================================")
    print(f"Audio:      {audio_path}")
    print(f"Meeting ID: {meeting_id}")

    # --------------------------------------------------
    # 1. Parakeet transcription
    # --------------------------------------------------

    run_command([
        sys.executable,
        "services/transcription/transcribe.py",
        str(audio_path),
        str(parakeet_json),
    ])

    # --------------------------------------------------
    # 2. Speaker diarization
    # --------------------------------------------------

    run_command([
        sys.executable,
        "services/diarization/diarize.py",
        str(audio_path),
        str(diarization_json),
    ])

    # --------------------------------------------------
    # 3. Merge transcription + speakers
    # --------------------------------------------------

    run_command([
        sys.executable,
        "services/diarization/merge.py",
        str(parakeet_json),
        str(diarization_json),
        str(speaker_json),
    ])

    # --------------------------------------------------
    # 4. LLM meeting intelligence
    # --------------------------------------------------

    run_command([
        sys.executable,
        "services/analysis/meeting_llm.py",
        str(speaker_json),
        str(meeting_json),
    ])

    print("\n================================")
    print(" PIPELINE COMPLETE")
    print("================================")

    print(f"\nFinal meeting analysis:")
    print(meeting_json)


if __name__ == "__main__":
    main()
