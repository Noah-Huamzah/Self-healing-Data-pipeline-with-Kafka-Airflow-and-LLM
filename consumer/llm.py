import requests
import json

OLLAMA_URL = "http://ollama:11434/api/generate"

def analyze_anomaly(event, errors):
    try:
        prompt = f"""
                    You are a data engineering expert.
                    Given:
                    Event: {event}
                    Errors: {errors}
                    Explain:
                    - Why this happened
                    - How to fix it
                    Keep it short 1-2 lines only."""

        '''
        Respond ONLY in valid JSON Format:
        {{
        "root_cause": "...",
        "fix_suggestion": "..."
        }}
        Rules:
        - No explanation
        - No extra text
        - No markdown
        - Only JSON response'''

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": "qwen:1.8b",#"tinyllama",
                "prompt": prompt,
                "stream": False
            },
            timeout=20
        )

        result = response.json().get("response", "")
        return {
                    "root_cause": errors[0] if errors else "UNKNOWN",
                    "fix_suggestion": result
                }
    
    except Exception as e:
        return f"LLM_ERROR: {str(e)}"