import os
import json
import requests

# Ensure this matches your environment variable name
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# ---------------- RULE-BASED SCORING ----------------

def calculate_fluency(transcript, filler_count, duration_sec):
    words = len(transcript.split())
    # Avoid division by zero
    wpm = (words / max(duration_sec, 1)) * 60
    filler_density = filler_count / max(words, 1)

    score = 100
    if wpm < 90:
        score -= 20
    if wpm > 180:
        score -= 10
    
    # Penalize filler words
    score -= filler_density * 50

    return max(0, min(100, int(score)))


def calculate_confidence(transcript):
    CONF = ["clearly", "definitely", "i am confident", "surely", "certainly"]
    HES = ["maybe", "i think", "not sure", "probably", "perhaps", "um", "uh"]

    t = transcript.lower()
    score = 60

    score += sum(10 for w in CONF if w in t)
    score -= sum(5 for w in HES if w in t)

    return max(0, min(100, score))


def calculate_final_score(tech, depth, fluency, confidence):
    return round(
        0.4 * tech +
        0.2 * depth +
        0.2 * fluency +
        0.2 * confidence,
        2
    )

# ---------------- AI EVALUATION (Gemini) ----------------

def ai_check_answer(question, answer):
    try:
        # Use the correct endpoint for Gemini 2.5 Flash
        ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
        
        if not GEMINI_API_KEY:
            # Fallback if key is missing
            return {
                "technical_score": 50,
                "depth_score": 50,
                "strengths": ["API Key Missing"],
                "improvements": ["Set GEMINI_API_KEY"]
            }

        payload = {
            "contents": [{
                "role": "user",
                "parts": [{
                    "text": f"""
                    You are a technical interviewer. Evaluate this answer.
                    
                    Question: {question}
                    Answer: {answer}
                    
                    Return STRICT JSON with no markdown formatting:
                    {{
                        "technical_score": (0-100 integer),
                        "depth_score": (0-100 integer),
                        "strengths": ["point 1", "point 2"],
                        "improvements": ["point 1", "point 2"]
                    }}
                    """
                }]
            }],
            "generationConfig": {
                "response_mime_type": "application/json"
            }
        }

        response = requests.post(
            f"{ENDPOINT}?key={GEMINI_API_KEY}",
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=10
        )

        if response.status_code != 200:
            print(f"Gemini API Error: {response.text}")
            raise Exception("API request failed")

        data = response.json()
        raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
        
        # Clean up if any markdown remains
        clean_json = raw_text.replace("```json", "").replace("```", "").strip()
        return json.loads(clean_json)

    except Exception as e:
        print(f"⚠️ AI Evaluation Failed: {e}")
        return {
            "technical_score": 60,
            "depth_score": 60,
            "strengths": ["Could not connect to AI"],
            "improvements": ["Check internet or API Key"]
        }