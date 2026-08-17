import json
import urllib.request
import urllib.error


LLAMA_SERVER = "http://127.0.0.1:8081"


def run_llm(prompt: str) -> dict:
    payload = {
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a meeting intelligence system. "
                    "Return ONLY valid JSON. "
                    "Do not use markdown. "
                    "Do not explain anything."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        "temperature": 0,
        "max_tokens": 4096,
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        f"{LLAMA_SERVER}/v1/chat/completions",
        data=data,
        headers={
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            result = json.loads(response.read().decode("utf-8"))

    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")

        raise RuntimeError(
            f"LLM server error {e.code}:\n{body}"
        )

    except urllib.error.URLError as e:
        raise RuntimeError(
            f"Could not connect to llama-server:\n{e}"
        )

    content = result["choices"][0]["message"]["content"]

    return parse_json(content)


def parse_json(output: str) -> dict:
    """
    Extract the first valid JSON object from the LLM response.
    """

    output = output.strip()

    # Direct JSON
    try:
        return json.loads(output)
    except json.JSONDecodeError:
        pass

    # Remove markdown fences
    cleaned = (
        output
        .replace("```json", "")
        .replace("```", "")
        .strip()
    )

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Find embedded JSON object
    start = cleaned.find("{")

    while start != -1:

        depth = 0
        in_string = False
        escape = False

        for i in range(start, len(cleaned)):

            char = cleaned[i]

            if in_string:

                if escape:
                    escape = False

                elif char == "\\":
                    escape = True

                elif char == '"':
                    in_string = False

                continue

            if char == '"':
                in_string = True

            elif char == "{":
                depth += 1

            elif char == "}":
                depth -= 1

                if depth == 0:

                    candidate = cleaned[start:i + 1]

                    try:
                        return json.loads(candidate)
                    except json.JSONDecodeError:
                        break

        start = cleaned.find("{", start + 1)

    raise ValueError(
        "Could not parse JSON from LLM output:\n"
        + output
    )