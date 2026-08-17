import json
import sys
from pathlib import Path

from llm import run_llm


def main():

    if len(sys.argv) != 3:
        print(
            "Usage: python llm_analyze.py "
            "<speaker_transcript.json> "
            "<output.json>"
        )
        sys.exit(1)

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    with open(input_path) as f:
        transcript = json.load(f)

    prompt = f"""
Analyze the following meeting transcript.

Return ONLY valid JSON.

Use exactly this structure:

{{
  "summary": "string",
  "topics": [],
  "key_points": [],
  "questions": [],
  "action_items": [],
  "decisions": [],
  "follow_ups": []
}}

Rules:

- summary must be a concise summary of the conversation
- topics should contain the main topics discussed
- key_points should contain important information
- questions should contain meaningful questions asked
- action_items should contain explicit tasks
- decisions should contain decisions actually made
- follow_ups should contain things that need to be discussed later
- Do not invent information
- If a field has no information, return an empty array
- Return ONLY JSON

Meeting transcript:

{json.dumps(transcript, indent=2)}
"""

    print("Running local LLM...")

    result = run_llm(prompt)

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

    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()

