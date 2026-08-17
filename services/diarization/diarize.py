import sys
import json
from pathlib import Path

from pyannote.audio import Pipeline


def main():
    if len(sys.argv) != 3:
        print(
            "Usage: python diarize.py <audio.wav> <output.json>"
        )
        sys.exit(1)

    audio_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    print(f"Audio:  {audio_path}")
    print(f"Output: {output_path}")

    pipeline = Pipeline.from_pretrained(
        "pyannote/speaker-diarization-community-1"
    )

    print("Running speaker diarization...")

    output = pipeline(str(audio_path))

    diarization = output.speaker_diarization

    segments = []

    for turn, _, speaker in diarization.itertracks(yield_label=True):
        segments.append(
            {
                "start": round(turn.start, 3),
                "end": round(turn.end, 3),
                "speaker": speaker,
            }
        )

    result = {
        "audio": str(audio_path),
        "speakers": sorted(
            list(set(segment["speaker"] for segment in segments))
        ),
        "segments": segments,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w") as f:
        json.dump(result, f, indent=2)

    print()
    print(f"Speakers: {len(result['speakers'])}")
    print(f"Segments: {len(segments)}")
    print(f"Output:   {output_path}")


if __name__ == "__main__":
    main()
