# layer3_inference/llm.py
import os
import re
import json
import google.generativeai as genai
from layer3_inference.prompts import SYSTEM_PROMPT, build_user_prompt
from layer3_inference.proxy import InferenceTimer, log_inference
from layer2_semantic.train import get_trained_vanna
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

_vanna_instance = None

def get_vanna():
    global _vanna_instance
    if _vanna_instance is None:
        _vanna_instance = get_trained_vanna()
    return _vanna_instance

def generate_sql_and_viz(question: str) -> dict:
    """
    Returns:
      {
        "sql": "SELECT ...",
        "viz": { "chart_type": ..., "x_axis": ..., "y_axis": ..., "title": ... },
        "raw_response": "...",
        "metrics": { "latency_ms": ..., "tokens": ... }
      }
    """
    vn = get_vanna()

    # Gather context from vector store
    context = {
        "ddl": "\n".join(vn.get_related_ddl(question)),
        "docs": "\n".join(vn.get_related_documentation(question)),
        "similar_sql": str(vn.get_similar_question_sql(question)[:2]),
    }

    user_prompt = build_user_prompt(question, context)
    model = genai.GenerativeModel(
        model_name="gemini-3.1-flash-lite",
        system_instruction=SYSTEM_PROMPT,
    )

    with InferenceTimer(question) as timer:
        try:
            response = model.generate_content(user_prompt)
            raw_text = response.text
        except Exception as e:
            log_inference(question, 0, 0, 0, "", error=str(e))
            raise RuntimeError(f"Gemini API error: {e}")

    # Count tokens (approximate)
    prompt_tokens = len(user_prompt.split()) * 1.3  # rough estimate
    response_tokens = len(raw_text.split()) * 1.3

    metrics = log_inference(
        question=question,
        prompt_tokens=int(prompt_tokens),
        response_tokens=int(response_tokens),
        latency_ms=timer.elapsed_ms,
        raw_response=raw_text,
    )

    return {
        "sql": _extract_sql(raw_text),
        "viz": _extract_viz(raw_text),
        "raw_response": raw_text,
        "metrics": metrics,
    }

def _extract_sql(text: str) -> str:
    match = re.search(r"<sql>(.*?)</sql>", text, re.DOTALL | re.IGNORECASE)
    if not match:
        raise ValueError("No <sql>...</sql> block found in LLM response.")
    sql = match.group(1).strip()
    # Strip any accidental markdown wrappers
    sql = re.sub(r"^```sql\s*|^```\s*|```$", "", sql, flags=re.MULTILINE).strip()
    return sql

def _extract_viz(text: str) -> dict:
    match = re.search(r"<viz>(.*?)</viz>", text, re.DOTALL | re.IGNORECASE)
    if not match:
        return {"chart_type": "table", "x_axis": None, "y_axis": None, "title": "Query Results", "color_by": None}
    try:
        return json.loads(match.group(1).strip())
    except json.JSONDecodeError:
        return {"chart_type": "table", "x_axis": None, "y_axis": None, "title": "Query Results", "color_by": None}