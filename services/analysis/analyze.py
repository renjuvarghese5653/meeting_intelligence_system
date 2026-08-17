import json
import sys
from pathlib import Path


def analyze_meeting(transcript):
    segments = transcript.get("segments", [])

    if not segments:
        return {
            "meeting_id": transcript.get("meeting_id", "unknown"),
            "source": transcript.get("source"),
            "statistics": {},
            "speakers": {},
        }

    speakers = {}

    for segment in segments:
        speaker = segment.get("speaker", "UNKNOWN")
        start = float(segment.get("start", 0))
        end = float(segment.get("end", start))
        duration = max(0.0, end - start)

        if speaker not in speakers:
            speakers[speaker] = {
                "speaking_time": 0.0,
                "segments": 0,
            }

        speakers[speaker]["speaking_time"] += duration
        speakers[speaker]["segments"] += 1

    total_speaking_time = sum(
        speaker["speaking_time"]
        for speaker in speakers.values()
    )

    for speaker in speakers.values():
        if total_speaking_time > 0:
            speaker["speaking_percentage"] = round(
                speaker["speaking_time"]
                / total_speaking_time
                * 100,
                2,
            )
        else:
            speaker["speaking_percentage"] = 0.0

        speaker["speaking_time"] = round(
            speaker["speaking_time"],
            2,
        )

    meeting_start = min(
        float(segment["start"])
        for segment in segments
    )

    meeting_end = max(
        float(segment["end"])
        for segment in segments
    )

    duration = meeting_end - meeting_start

    questions = []

    for segment in segments:
        text = segment.get("text", "").strip()

        if "?" in text:
            questions.append({
                "speaker": segment.get("speaker"),
                "start": segment.get("start"),
                "end": segment.get("end"),
                "text": text,
            })

    return {
        "meeting_id": transcript.get(
            "meeting_id",
            "unknown",
        ),
        "source": transcript.get(
            "source",
            "unknown",
        ),

        "statistics": {
            "duration_seconds": round(duration, 2),
            "total_segments": len(segments),
            "total_speakers": len(speakers),
            "total_speaking_time": round(
                total_speaking_time,
                2,
            ),
        },

        "speakers": speakers,

        "questions": questions,
    }


def main():

    if len(sys.argv) != 3:
        print(
            "Usage: python analyze.py "
            "<speaker_transcript.json> "
            "<output.json>"
        )
        sys.exit(1)

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    with open(input_path) as f:
        transcript = json.load(f)

    analysis = analyze_meeting(transcript)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(output_path, "w") as f:
        json.dump(
            analysis,
            f,
            indent=2,
        )

    print(
        f"Meeting:  {analysis['meeting_id']}"
    )

    print(
        f"Duration:  "
        f"{analysis['statistics']['duration_seconds']}s"
    )

    print(
        f"Speakers:  "
        f"{analysis['statistics']['total_speakers']}"
    )

    print(
        f"Segments:  "
        f"{analysis['statistics']['total_segments']}"
    )

    print(
        f"Questions:  "
        f"{len(analysis['questions'])}"
    )

    print(
        f"Output:    {output_path}"
    )


if __name__ == "__main__":
    main()
