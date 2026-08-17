from llm import run_llm


prompt = """
You are a meeting intelligence system.

Return ONLY valid JSON.

Do not use markdown.
Do not explain anything.

Return exactly:

{
  "status": "ok",
  "message": "LLM is working"
}
"""


result = run_llm(prompt)

print(result)
