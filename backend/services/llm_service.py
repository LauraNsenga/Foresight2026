"""
llm_service.py — Handles all communication with the Claude API.

💡 LEARNING NOTE — Why a separate service file?
We isolate Claude API calls here so our router files stay clean.
If we ever switch from Claude to GPT-4 or Gemini, we only change THIS file.
That's the "single responsibility" principle in software design.

💡 LEARNING NOTE — What is prompt engineering?
Prompt engineering is how you "talk" to an LLM to get useful, reliable output.
Key techniques used here:
  1. System prompt: Tells Claude its role and constraints upfront
  2. Structured input: We format the data clearly so Claude can reason about it
  3. Guardrails: We tell Claude what NOT to do (e.g., don't diagnose)
  4. Confidence thresholds: We change Claude's tone based on model certainty
"""

import os
import anthropic

# Initialize the Anthropic client once (reused across requests)
# 💡 It reads ANTHROPIC_API_KEY from your .env automatically
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are a compassionate medical AI assistant specializing in women's health.
Your role is to explain cancer risk assessment results in plain, non-alarmist language.

Rules you MUST follow:
- NEVER diagnose. You explain risk indicators, not diagnoses.
- Always recommend consulting a licensed physician for definitive assessment.
- If confidence is below 70%, explicitly say the result is inconclusive.
- Use empathetic, calm language. This is a sensitive topic.
- Keep explanations under 200 words — clear and digestible.
- End every response with: "Please consult a healthcare professional for a proper evaluation."
"""


async def explain_image_result(
    cancer_type: str,
    model_label: str,
    confidence: float,
    image_filename: str
) -> str:
    """
    Ask Claude to explain what the image model's prediction means.

    Args:
        cancer_type: "breast", "cervical", or "uterine"
        model_label: The raw label the model returned (e.g. "malignant", "benign")
        confidence: Model confidence score (0.0 to 1.0)
        image_filename: Original filename (for context)

    Returns:
        A plain-language explanation string from Claude
    """

    # 💡 LEARNING NOTE — Confidence thresholds
    # We use 0.70 as our cutoff. Below that, the model isn't certain enough
    # to make a meaningful claim, so we tell Claude to be more cautious.
    confidence_note = (
        "The model confidence is HIGH — explain the result clearly."
        if confidence >= 0.70
        else "The model confidence is LOW (below 70%) — emphasize that this result is INCONCLUSIVE and the image should be reviewed by a radiologist."
    )

    user_message = f"""
A medical image analysis was performed on a {cancer_type} cancer screening image.

Image file: {image_filename}
Model prediction: {model_label}
Confidence score: {confidence:.1%}
Note: {confidence_note}

Please explain what this result means to a patient in plain language.
Include what the prediction label means, what they should do next, and appropriate caveats.
"""

    # 💡 LEARNING NOTE — The messages API
    # Claude (like most LLMs) uses a "chat" format: an alternating list of
    # user/assistant messages. We always send at least one user message.
    # The system prompt sets Claude's persona and rules separately.
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=400,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": user_message}
        ]
    )

    return response.content[0].text


async def explain_symptom_result(
    cancer_type: str,
    risk_score: float,
    risk_level: str,
    symptoms_present: list[str],
    symptoms_absent: list[str]
) -> str:
    """
    Ask Claude to explain the symptom-based risk assessment.

    Args:
        cancer_type: "breast", "cervical", or "uterine"
        risk_score: Numeric score from 0.0 to 1.0
        risk_level: "low", "moderate", or "high"
        symptoms_present: List of symptoms the user reported having
        symptoms_absent: List of symptoms the user reported not having
    """

    user_message = f"""
A symptom-based risk assessment was completed for {cancer_type} cancer.

Risk score: {risk_score:.1%}
Risk level: {risk_level.upper()}
Symptoms reported: {", ".join(symptoms_present) if symptoms_present else "None"}
Symptoms not present: {", ".join(symptoms_absent) if symptoms_absent else "N/A"}

Explain what this risk level means, why these symptoms matter, and what steps the patient should take.
Be empathetic and avoid causing unnecessary alarm.
"""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=400,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": user_message}
        ]
    )

    return response.content[0].text
