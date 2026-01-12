from fastapi import FastAPI
from pydantic import BaseModel

# NLP pipeline (sentiment, emotion, intent, risk)
from api.nlp_engine import analyze_message

# Chatbot SAFE (rule-based, banking compliant)
from api.chatbot_engine import generate_safe_response


app = FastAPI(
    title="Bank NLP Risk Analysis API",
    description="API for sentiment, emotion, intent and risk analysis",
    version="1.0.0"
)


# =========================
# REQUEST SCHEMA
# =========================
class MessageRequest(BaseModel):
    text: str


# =========================
# HEALTH CHECK
# =========================
@app.get("/health")
def health_check():
    return {"status": "ok"}


# =========================
# MAIN ANALYSIS ENDPOINT
# =========================
@app.post("/analyze")
def analyze(request: MessageRequest):
    """
    1. Run NLP analysis (sentiment, emotion, intent, risk)
    2. Generate a SAFE banking response based on the analysis
    3. Return a unified JSON response
    """

    # 1 NLP ANALYSIS
    result = analyze_message(request.text)

    # Expected keys inside result:
    # sentiment, sentiment_confidence
    # emotion, emotion_confidence
    # intent, intent_confidence
    # risk_score

    # 2 SAFE CHATBOT RESPONSE (DECISION LAYER)
    response_text = generate_safe_response(
        intent=result.get("intent"),
        emotion=result.get("emotion"),
        risk_score=result.get("risk_score"),
    )

    # 3 ATTACH RESPONSE TO RESULT
    result["response"] = response_text

    return result
