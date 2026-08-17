import json
import sys
from pathlib import Path

from llm import run_llm


def is_question(text):
    text = text.strip().lower()

    # Must actually contain a question mark,
    # OR begin with a conventional question structure.
    question_words = (
        "what ",
        "who ",
        "where ",
        "when ",
        "why ",
        "how ",
        "which ",
        "did ",
        "do ",
        "does ",
        "is ",
        "are ",
        "was ",
        "were ",
        "can ",
        "could ",
        "would ",
        "should ",
    )

    # Reject obvious tag-question / confirmation patterns.
    tag_patterns = (
        "weren't they",
        "wasn't it",
        "isn't it",
        "aren't they",
        "didn't they",
        "don't they",
        "doesn't it",
        "wouldn't it",
        "couldn't it",
    )

    if any(
        text.startswith(pattern)
        for pattern in tag_patterns
    ):
        return False

    if "?" in text:
        return True

    return text.startswith(question_words)


def build_context(segments, question_index, window=6):
    """
    Give the LLM the question plus the following
    transcript segments.

    Each segment gets an explicit index so the LLM
    can select the source of the answer.
    """

    end = min(
        len(segments),
        question_index + window + 1,
    )

    context = []

    for index in range(question_index, end):
        segment = segments[index]

        context.append(
            {
                "index": index,
                "speaker": segment["speaker"],
                "start": segment["start"],
                "end": segment["end"],
                "text": segment["text"],
            }
        )

    return context


def answer_question(question, context):
    """
    Ask the local LLM to identify the answer and
    the exact transcript segment containing it.
    """

    prompt = f"""
You are a meeting question-answering system.

Answer the question using ONLY the transcript context.

Do not invent information.

Select the transcript segment that contains the
answer.

Return ONLY valid JSON.

Required format:

{{
  "answer": "short answer",
  "segment_index": 0
}}

Rules:

- "answer" must contain only the answer.
- "segment_index" MUST be one of the indexes provided.
- Choose the segment that actually contains the answer.
- Do not choose the question segment.
- Do not choose a segment containing only "yes", "yeah",
  "um", or another filler.
- If the answer cannot be found, use:
  "answer": ""
  and "segment_index": -1
- Do not explain your reasoning.
- Do not use markdown.

Question:

{json.dumps(question, ensure_ascii=False)}

Transcript context:

{json.dumps(context, indent=2, ensure_ascii=False)}
"""

    return run_llm(prompt)


def extract_questions_answers(segments):

    results = []

    for i, segment in enumerate(segments):

        question_text = segment["text"]

        if not is_question(question_text):
            continue

        context = build_context(
            segments,
            i,
            window=6,
        )

        try:
            llm_result = answer_question(
                question_text,
                context,
            )

        except Exception as e:

            print(
                f"LLM error for question: {question_text}"
            )
            print(e)

            llm_result = {
                "answer": "",
                "segment_index": -1,
            }

        answer_text = llm_result.get(
            "answer",
            "",
        )

        segment_index = llm_result.get(
            "segment_index",
            -1,
        )

        # Validate segment index.
        if (
            not isinstance(segment_index, int)
            or segment_index < 0
            or segment_index >= len(segments)
        ):
            answer = None

        else:
            answer_segment = segments[segment_index]

            answer = {
                "speaker": answer_segment["speaker"],
                "start": answer_segment["start"],
                "end": answer_segment["end"],
                "text": answer_text,
            }

        results.append(
            {
                "question": {
                    "speaker": segment["speaker"],
                    "start": segment["start"],
                    "end": segment["end"],
                    "text": question_text,
                },
                "answer": answer,
            }
        )

    return results


def main():

    if len(sys.argv) != 3:
        print(
            "Usage: python qa.py "
            "<speaker_transcript.json> "
            "<output.json>"
        )
        sys.exit(1)

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    with open(input_path) as f:
        transcript = json.load(f)

    segments = transcript["segments"]

    questions_answers = extract_questions_answers(
        segments
    )

    result = {
        "meeting_id": transcript.get(
            "meeting_id",
            "unknown",
        ),
        "source": "llm",
        "questions_answers": questions_answers,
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
            ensure_ascii=False,
        )

    print(
        f"Questions found: {len(questions_answers)}"
    )

    print(
        f"Output: {output_path}"
    )


if __name__ == "__main__":
    main()