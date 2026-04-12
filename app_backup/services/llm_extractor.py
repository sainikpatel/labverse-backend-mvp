from groq import Groq
from app.config import settings
import json
import re

# Initialize Groq client
client = Groq(api_key=settings.GROQ_API_KEY)

# Cleaning function for PDF text
def clean_pdf_text(text: str) -> str:
    """
    Cleans weird unicode, control characters, and invisible junk
    that breaks JSON parsing or regex.
    """
    # Remove ASCII control characters (except newline)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", text)

    # Remove any invalid UTF-8 characters
    text = text.encode("utf-8", "ignore").decode("utf-8", "ignore")

    # Collapse repeated whitespace into single spaces
    text = re.sub(r"\s+", " ", text)

    return text.strip()


SYSTEM_PROMPT = """
You are an expert research paper interpreter.
Extract the following fields from the given scientific text.

Return ONLY a strict JSON object with EXACTLY these keys:

{
  "title": "",
  "hypothesis": "",
  "method_technique": "",
  "method_model": "",
  "sample_size": "",
  "findings": "",
  "conclusion": "",
  "keywords": []
}

Rules:
- All keys must always exist.
- Do NOT add any new keys.
- keywords must always be a list.
- If unknown, return empty string for that field.
- Output MUST be valid JSON only. No explanations.
"""

async def extract_structured_from_text(text: str):
    try:
        # Call Groq LLM
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
            temperature=0.0,
            response_format={"type": "json_object"},  # Force JSON
        )

        raw_output = completion.choices[0].message.content.strip()

        # Clean out accidental markdown fences
        cleaned = raw_output.replace("```json", "").replace("```", "").strip()

        return json.loads(cleaned)

    except Exception as e:
        raise Exception(f"LLM extraction error: {e}")
    

async def ask_llm_with_context(question: str, context: str) -> str:
    prompt = f"""
You are a research assistant. Use only the provided context to answer.

Context:
{context}

Question:
{question}

Give a concise, factual answer. Cite the paper titles when relevant.
"""

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are a precise scientific assistant."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )

    return completion.choices[0].message.content