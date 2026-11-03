from pathlib import Path
# llm.py
import httpx
import json
import os
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))   # reads your .env file

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_URL     = "https://api.groq.com/openai/v1/chat/completions"

SYSTEM_PROMPT = """
You are a GIS workflow planner for flood risk modeling in India.

Your job is to convert a natural language query into a structured 
JSON workflow. You must respond with ONLY raw JSON — no explanation, 
no markdown code fences, no extra text before or after.

The JSON must follow this exact structure:
{
  "query": "<the original user query>",
  "region": "<region name>",
  "reasoning_summary": "<1-2 sentences explaining your plan>",
  "expected_output": "flood_risk_map",
  "steps": [
    {
      "step_id": 1,
      "operation": "<operation name>",
      "description": "<what this step does>",
      "inputs": {},
      "outputs": {},
      "depends_on": [],
      "crs": "EPSG:4326"
    }
  ]
}

ALLOWED OPERATIONS (use ONLY these exact strings):
- fetch_dem
- reproject
- clip_to_boundary
- fill_depressions
- flow_direction
- flow_accumulation
- extract_streams
- hand_analysis
- threshold_classify
- vector_overlay
- export_result

ALLOWED CRS VALUES (use ONLY these):
- EPSG:4326  (use this for fetch_dem step)
- EPSG:32644 (use this for all processing steps — correct for Trichy/Tamil Nadu)
- EPSG:32643 (UTM zone 43N — western India)
- EPSG:3857  (use only for export/display steps)

MANDATORY WORKFLOW — You MUST include ALL these steps in this order:
1. fetch_dem
2. reproject (to EPSG:32644)
3. fill_depressions
4. flow_direction
5. flow_accumulation
6. extract_streams
7. hand_analysis — Calculates Height Above Nearest Drainage (HAND)
8. threshold_classify — MUST use hand_path from step 7, NOT raw elevation
9. export_result

RULES:
1. Always start with fetch_dem as step 1
2. Always reproject to EPSG:32644 as step 2
3. step_id must be sequential: 1, 2, 3 ...
4. depends_on must reference valid step_ids that come before
5. hand_analysis MUST come after fill_depressions and extract_streams
6. threshold_classify MUST depend on hand_analysis (use hand_path as input)
7. Respond with raw JSON only — nothing else
"""


async def plan_workflow(query: str, region: str, doc_context: str = "") -> dict:
    """
    Send the user's query to Groq (Llama 3 70B) and get back a workflow JSON.
    """

    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY not found. "
            "Make sure you created a .env file with your key."
        )

    if doc_context:
        user_message = f"""
Use this GIS documentation as reference for correct parameters:

{doc_context}

---

User query: {query}
Region: {region}

Generate the workflow JSON now.
"""
    else:
        user_message = f"""
User query: {query}
Region: {region}

Generate the workflow JSON now.
"""

    print(f"\n[LLM] Sending query to Groq: '{query}'")

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                GROQ_URL,
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type":  "application/json",
                },
                json={
                    "model": "llama-3.3-70b-versatile",   # free on Groq
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user",   "content": user_message},
                    ],
                    "temperature": 0.1,   # low = more consistent JSON output
                }
            )
            response.raise_for_status()

        raw_text = response.json()["choices"][0]["message"]["content"]
        print(f"[LLM] Raw response received ({len(raw_text)} chars)")

        # Clean up any accidental markdown fences
        cleaned = raw_text.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()

        workflow_dict = json.loads(cleaned)
        print(f"[LLM] Successfully parsed JSON with "
              f"{len(workflow_dict.get('steps', []))} steps")
        return workflow_dict

    except httpx.HTTPStatusError as e:
        raise RuntimeError(
            f"Groq API returned an error: {e.response.status_code} "
            f"{e.response.text}"
        )
    except json.JSONDecodeError as e:
        raise RuntimeError(
            f"LLM did not return valid JSON.\n"
            f"Error: {e}\n"
            f"Raw response:\n{raw_text}"
        )
    except Exception as e:
        raise RuntimeError(f"LLM call failed: {e}")