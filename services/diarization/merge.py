import json
import sys
from pathlib import Path


def overlap(a_start, a_end, b_start, b_end):
    """
    Calculate the duration of overlap between two time intervals.
    """
    return max(0.0, min(a_end, b_end) - max(a_start, b_start))


def assign_speaker(word, diarization_segments):
    """
    Assign a word to the speaker with the greatest temporal overlap.
    """

    word_start = word["start"]
    word_end = word["end"]

    best_speaker = None
    best_overlap = 0.0

    for segment in diarization_segments:
        score = overlap(
            word_start,
            word_end,
            segment["start"],
            segment["end"],
        )

        if score > best_overlap:
            best_overlap = score
            best_speaker = segment["speaker"]

    return best_speaker


def build_speaker_segments(
    words,
    diarization_segments,
    max_gap=1.5,
):
    """
    Convert word-level transcription into speaker segments.

    A new segment is created when:
    - the speaker changes, or
    - the gap between words exceeds max_gap seconds.
    """

    speaker_segments = []

    current_speaker = None
    current_words = []
    current_start = None
    current_end = None

    for word in words:

        speaker = assign_speaker(
            word,
            diarization_segments,
        )

        if speaker is None:
            continue

        word_start = word["start"]
        word_end = word["end"]

        speaker_changed = (
            current_speaker is not None
            and speaker != current_speaker
        )

        gap_too_large = (
            current_end is not None
            and word_start - current_end > max_gap
        )

        if speaker_changed or gap_too_large:

            if current_words:
                speaker_segments.append(
                    {
                        "start": current_start,
                        "end": current_end,
                        "speaker": current_speaker,
                        "text": " ".join(current_words),
                    }
                )

            current_speaker = speaker
            current_words = [word["w"]]
            current_start = word_start
            current_end = word_end

        else:

            if current_speaker is None:
                current_speaker = speaker
                current_start = word_start

            current_words.append(word["w"])
            current_end = word_end

    if current_words:
        speaker_segments.append(
            {
                "start": current_start,
                "end": current_end,
                "speaker": current_speaker,
                "text": " ".join(current_words),
            }
        )

    return speaker_segments


def main():

    if len(sys.argv) != 4:
        print(
            "Usage: python merge.py "
            "<transcript.json> "
            "<diarization.json> "
            "<output.json>"
        )
        sys.exit(1)

    transcript_path = Path(sys.argv[1])
    diarization_path = Path(sys.argv[2])
    output_path = Path(sys.argv[3])

    with open(transcript_path) as f:
        transcript = json.load(f)

    with open(diarization_path) as f:
        diarization = json.load(f)

    words = transcript["words"]
    diarization_segments = diarization["segments"]

    speaker_segments = build_speaker_segments(
        words,
        diarization_segments,
    )

    # Derive meeting ID from filename.
    # Example:
    # test.parakeet.json -> test
    meeting_id = transcript_path.stem.replace(".parakeet", "")

    result = {
        "meeting_id": meeting_id,
        "source": "parakeet+pyannote",
        "speakers": diarization.get("speakers", []),
        "segments": speaker_segments,
    }

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(output_path, "w") as f:
        json.dump(
            result,
            f,
            indent=2,
        )

    print(f"Words:            {len(words)}")
    print(f"Speaker segments: {len(speaker_segments)}")
    print(f"Speakers:          {len(result['speakers'])}")
    print(f"Output:            {output_path}")


if __name__ == "__main__":
    main()