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

def split_text(text: str, chunk_size=2000) -> list[str]:
    return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]

async def extract_structured_from_text(text: str) -> dict:
    chunks = split_text(text)
    
    # Store aggregated results
    combined = {
        "title": [],
        "hypothesis": [],
        "method_technique": [],
        "method_model": [],
        "sample_size": [],
        "findings": [],
        "conclusion": [],
        "keywords": []
    }

    # Process chunks (max 5 to avoid enormous API bills/rates)
    for chunk in chunks[:5]:
        # Safety truncation
        safe_chunk = chunk[:3000]
        
        try:
            completion = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": safe_chunk},
                ],
                temperature=0.0,
                response_format={"type": "json_object"},  # Force JSON
            )

            raw_output = completion.choices[0].message.content.strip()
            cleaned = raw_output.replace("```json", "").replace("```", "").strip()
            chunk_data = json.loads(cleaned)
            
            # Merge JSON output into our combined struct
            for key in combined.keys():
                val = chunk_data.get(key, "")
                if isinstance(combined[key], list) and key == "keywords":
                    if isinstance(val, list):
                        combined[key].extend(val)
                elif val and isinstance(val, str) and val.strip():
                    combined[key].append(val.strip())

        except Exception as e:
            # Skip failed chunks and continue extracting from the rest
            print(f"Skipping failed chunk extraction: {e}")
            continue

    # Flatten aggregated lists into merged strings, wiping duplicates
    final_output: dict[str, str | list[str]] = {}
    for key, values in combined.items():
        if key == "keywords":
            # Flatten lists safely and remove duplicates via set
            unique_keywords = list(set([str(k).strip() for k in values if str(k).strip()]))
            final_output[key] = unique_keywords
        else:
            unique_vals = list(dict.fromkeys([str(v) for v in values])) # Preserve order while removing duplicates
            final_output[key] = " | ".join(unique_vals) if unique_vals else ""
            
    return final_output
    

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