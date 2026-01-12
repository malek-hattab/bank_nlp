def generate_safe_response(intent, emotion, risk_score):
    # Cas critique → HUMAIN
    if risk_score >= 80:
        return (
            "We understand your concern. "
            "Your request has been forwarded to a banking advisor "
            "who will contact you shortly."
        )

    # Intentions métier
    if intent == "complaint":
        if emotion in ["anger", "frustration"]:
            return (
                "We are sorry for the inconvenience. "
                "Could you please provide more details so we can assist you?"
            )
        return (
            "Thank you for your feedback. "
            "We are reviewing your request carefully."
        )

    if intent == "close_account":
        return (
            "We understand your request. "
            "An advisor can guide you through the account closure process."
        )

    if intent == "information":
        return (
            "Thank you for your message. "
            "Could you please clarify your request?"
        )

    # Fallback SAFE
    return (
        "Thank you for contacting us. "
        "How may we assist you today?"
    )
