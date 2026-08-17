import json
import sys
from pathlib import Path


def normalize(parakeet_file: str, output_file: str, meeting_id: str):
    with open(parakeet_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    words = data.get("words", [])

    if not words:
        raise ValueError("No words found in Parakeet output")

    segments = []

    current_words = [words[0]]
    segment_start = words[0]["start"]

    for previous, current in zip(words, words[1:]):
        pause = current["start"] - previous["start"]

        if pause >= 1.5:
            segments.append(
                create_segment(current_words)
            )

            current_words = [current]
            segment_start = current["start"]
        else:
            current_words.append(current)

    if current_words:
        segments.append(
            create_segment(current_words)
        )

    result = {
        "meeting_id": meeting_id,
        "source": "parakeet",
        "segments": segments
    }

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"Meeting:  {meeting_id}")
    print(f"Words:    {len(words)}")
    print(f"Segments: {len(segments)}")
    print(f"Output:   {output_file}")


def create_segment(words):
    start = words[0]["start"]
    end = words[-1]["start"]

    text = " ".join(word["w"] for word in words)

    confidence = sum(
        word.get("conf", 0.0)
        for word in words
    ) / len(words)

    return {
        "start": start,
        "end": end,
        "speaker": None,
        "confidence": round(confidence, 4),
        "text": text
    }


def main():
    if len(sys.argv) != 4:
        print(
            "Usage: python3 normalize.py "
            "<input.json> <output.json> <meeting_id>"
        )
        sys.exit(1)

    normalize(
        sys.argv[1],
        sys.argv[2],
        sys.argv[3]
    )


if __name__ == "__main__":
    main()
