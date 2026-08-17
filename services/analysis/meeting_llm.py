import json
import sys
from pathlib import Path

from llm import run_llm


def build_prompt(transcript):
    segments = transcript["segments"]

    conversation = "\n".join(
        f'[{s["start"]:.2f}-{s["end"]:.2f}] '
        f'{s["speaker"]}: {s["text"]}'
        for s in segments
    )

    return f"""
You are a highly accurate meeting intelligence system.

You will analyze a speaker-attributed transcript.

Your job is to extract structured information from the transcript.
You MUST distinguish between information explicitly stated in the transcript
and information that would require guessing.

IMPORTANT:
- Never invent facts.
- Never invent names, dates, deadlines, decisions, responsibilities, or intentions.
- Do not "complete" unclear speech using assumptions.
- If something is unclear, preserve the uncertainty or omit it.
- Use the transcript as the only source of truth.
- Speaker IDs must come directly from the transcript.
- Timestamps must come directly from the transcript.
- Ignore filler words such as "um", "uh", "er", repetitions, and false starts when determining meaning.
- Do not treat a question as an answer.
- Do not treat a speaker's question/continuation as the other speaker's answer.
- Prefer concise answers.
- Return ONLY valid JSON.
- Do not use markdown.
- Do not explain your reasoning.

Return exactly this structure:

{{
  "summary": "string",

  "topics": [
    "string"
  ],

  "key_points": [
    {{
      "text": "string",
      "speaker": "string",
      "start": 0.0,
      "end": 0.0
    }}
  ],

  "questions_answers": [
    {{
      "question": "string",
      "answer": "string",
      "question_speaker": "string",
      "answer_speaker": "string",
      "question_start": 0.0,
      "question_end": 0.0,
      "answer_start": 0.0,
      "answer_end": 0.0
    }}
  ],

  "action_items": [
    {{
      "task": "string",
      "owner": "string",
      "deadline": "string",
      "speaker": "string",
      "start": 0.0,
      "end": 0.0
    }}
  ],

  "decisions": [
    {{
      "decision": "string",
      "speaker": "string",
      "start": 0.0,
      "end": 0.0
    }}
  ],

  "follow_ups": [
    {{
      "item": "string",
      "speaker": "string",
      "start": 0.0,
      "end": 0.0
    }}
  ],

  "risks": [
    {{
      "risk": "string",
      "speaker": "string",
      "start": 0.0,
      "end": 0.0
    }}
  ]
}}

RULES FOR EACH FIELD:

SUMMARY:
- Give a concise factual summary.
- Do not add interpretation that is not supported by the transcript.

TOPICS:
- Extract the main subjects discussed.
- Do not create topics that are not present.

KEY_POINTS:
- Extract important factual statements.
- Include the speaker and exact timestamp range supporting the statement.

QUESTIONS_ANSWERS:
- Identify genuine questions.
- Find the actual response to each question.
- The answer may occur several transcript segments after the question.
- Do not automatically choose the next segment.
- Do not use a questioner's own continuation as the answer.
- If there is no meaningful answer, omit the Q&A.
- Preserve the meaning of uncertain speech without inventing details.
- Include timestamps for both question and answer.

ACTION_ITEMS:
- Include only explicit tasks or commitments.
- Do not infer tasks.
- If no explicit action items exist, return [].
- Only assign an owner when the transcript supports it.
- Only provide a deadline when explicitly stated.

DECISIONS:
- Include only decisions that were actually made or explicitly agreed upon.
- Do not convert suggestions or questions into decisions.
- If there are no decisions, return [].

FOLLOW_UPS:
- Include only explicit future follow-up actions or topics.
- Do not invent follow-ups.
- If there are no follow-ups, return [].

RISKS:
- Include only explicitly mentioned risks, blockers, problems, or concerns.
- Do not invent risks.
- If there are no risks, return [].

TRANSCRIPT:

{conversation}
"""


def main():
    if len(sys.argv) != 3:
        print(
            "Usage: python meeting_llm.py "
            "<speaker_transcript.json> <output.json>"
        )
        sys.exit(1)

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    with open(input_path) as f:
        transcript = json.load(f)

    prompt = build_prompt(transcript)

    analysis = run_llm(prompt)

    result = {
        "meeting_id": transcript.get("meeting_id", "unknown"),
        "source": "parakeet+pyannote+qwen",
        **analysis,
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

    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()
