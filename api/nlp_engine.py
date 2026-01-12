from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
import os

# Global lazy-loaded objects
_sentiment_pipeline = None
_emotion_classifier = None
_intent_classifier = None

EMOTION_LABELS = ["anger", "frustration", "anxiety", "satisfaction", "neutral"]
INTENT_LABELS = ["account_closure", "complaint", "information_request", "praise", "other"]

RAW_TO_BUSINESS = {
    "NEG": "negative",
    "NEU": "neutral",
    "POS": "positive"
}

def load_models():
    global _sentiment_pipeline, _emotion_classifier, _intent_classifier

    if _sentiment_pipeline is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        model_path = os.path.join(base_dir, "..", "models", "sentiment_model")

        tokenizer = AutoTokenizer.from_pretrained(model_path)
        model = AutoModelForSequenceClassification.from_pretrained(model_path)

        _sentiment_pipeline = pipeline(
            "sentiment-analysis",
            model=model,
            tokenizer=tokenizer,
            top_k=None
        )

    if _emotion_classifier is None:
        _emotion_classifier = pipeline(
            "zero-shot-classification",
            model="facebook/bart-large-mnli"
        )

    if _intent_classifier is None:
        _intent_classifier = pipeline(
            "zero-shot-classification",
            model="facebook/bart-large-mnli"
        )

def analyze_message(text: str) -> dict:
    load_models()

    # Sentiment
    sentiment_scores = _sentiment_pipeline(text)[0]
    top_sent = max(sentiment_scores, key=lambda x: x["score"])

    sentiment_raw = top_sent["label"]
    sentiment_conf = round(top_sent["score"], 3)
    sentiment = RAW_TO_BUSINESS.get(sentiment_raw, sentiment_raw.lower())

    # Emotion
    emo = _emotion_classifier(text, EMOTION_LABELS)
    emotion = emo["labels"][0]
    emotion_conf = round(emo["scores"][0], 3)

    # Intent
    intent = _intent_classifier(text, INTENT_LABELS)
    intent_label = intent["labels"][0]
    intent_conf = round(intent["scores"][0], 3)

    # Risk score
    risk_score = 0
    if sentiment_raw == "NEG":
        risk_score += 40
    if intent_label == "account_closure":
        risk_score += 60
    if emotion in ["anger", "frustration"]:
        risk_score += 20

    risk_score = min(risk_score, 100)

    response = (
        "For security reasons, a banking advisor will assist you shortly."
        if intent_label == "account_closure"
        else "Thank you for your message. How can we assist you further?"
    )

    return {
        "sentiment_raw": sentiment_raw,
        "sentiment": sentiment,
        "sentiment_confidence": sentiment_conf,
        "emotion": emotion,
        "emotion_confidence": emotion_conf,
        "intent": intent_label,
        "intent_confidence": intent_conf,
        "risk_score": risk_score,
        "response": response
    }
