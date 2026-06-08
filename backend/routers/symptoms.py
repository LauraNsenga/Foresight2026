"""
symptoms.py — Router for symptom questionnaire and risk scoring.

💡 LEARNING NOTE — Rule-based risk scoring
Before ML, doctors used scoring rubrics — assign points to symptoms,
sum them up, classify the total. We do the same here.
This is transparent, explainable, and easy to audit — important in healthcare.

The weights below are simplified for demo purposes.
In production, you'd derive weights from clinical literature or train a
logistic regression model on labeled patient data.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from services.llm_service import explain_symptom_result

router = APIRouter()


# 💡 LEARNING NOTE — Request models
# Just like response models, we define what we EXPECT to receive.
# FastAPI automatically validates incoming JSON against this schema.
# If the frontend sends wrong data, FastAPI returns a 422 error automatically.
class SymptomInput(BaseModel):
    cancer_type: str = Field(..., description="breast, cervical, or uterine")

    # --- Shared symptoms ---
    unexplained_weight_loss: bool = False
    fatigue: bool = False
    pain: bool = False

    # --- Breast cancer symptoms ---
    breast_lump: bool = False
    nipple_discharge: bool = False
    breast_skin_changes: bool = False
    breast_pain: bool = False

    # --- Cervical cancer symptoms ---
    abnormal_bleeding: bool = False          # between periods, after sex
    unusual_discharge: bool = False
    pelvic_pain: bool = False
    pain_during_intercourse: bool = False

    # --- Uterine cancer symptoms ---
    postmenopausal_bleeding: bool = False
    prolonged_periods: bool = False
    pelvic_pressure: bool = False

    # --- Risk factors (not symptoms, but increase score) ---
    family_history: bool = False
    age_over_50: bool = False
    smoker: bool = False


class SymptomAnalysisResponse(BaseModel):
    cancer_type: str
    risk_score: float          # 0.0 to 1.0
    risk_level: str            # "low", "moderate", "high"
    symptoms_present: list[str]
    symptoms_absent: list[str]
    explanation: str
    disclaimer: str


# 💡 LEARNING NOTE — Symptom weight tables
# Each symptom gets a weight based on how strongly it correlates with that cancer.
# Higher weight = stronger indicator. These are simplified for demo purposes.
BREAST_WEIGHTS = {
    "breast_lump": 0.35,
    "nipple_discharge": 0.20,
    "breast_skin_changes": 0.20,
    "breast_pain": 0.10,
    "unexplained_weight_loss": 0.10,
    "fatigue": 0.05,
    "family_history": 0.15,
    "age_over_50": 0.10,
}

CERVICAL_WEIGHTS = {
    "abnormal_bleeding": 0.35,
    "unusual_discharge": 0.20,
    "pelvic_pain": 0.20,
    "pain_during_intercourse": 0.20,
    "unexplained_weight_loss": 0.10,
    "smoker": 0.15,
    "family_history": 0.10,
}

UTERINE_WEIGHTS = {
    "postmenopausal_bleeding": 0.40,
    "prolonged_periods": 0.25,
    "pelvic_pressure": 0.20,
    "pelvic_pain": 0.15,
    "unexplained_weight_loss": 0.10,
    "age_over_50": 0.10,
    "family_history": 0.10,
}

WEIGHT_TABLES = {
    "breast": BREAST_WEIGHTS,
    "cervical": CERVICAL_WEIGHTS,
    "uterine": UTERINE_WEIGHTS,
}


def calculate_risk(symptoms: SymptomInput, cancer_type: str) -> tuple[float, list[str], list[str]]:
    """
    Calculate a risk score by summing weights of reported symptoms.

    Returns:
        (risk_score, symptoms_present, symptoms_absent)

    💡 LEARNING NOTE — Why cap at 1.0?
    Multiple symptoms can push the raw sum above 1.0 (e.g., 0.35 + 0.35 + 0.20 = 0.90).
    We cap it because our output range is 0–1 (representing 0%–100%).
    This is called "normalization" — keeping values in a consistent range.
    """
    weights = WEIGHT_TABLES[cancer_type]
    symptom_data = symptoms.model_dump()  # Convert Pydantic model to plain dict

    raw_score = 0.0
    present = []
    absent = []

    for symptom_name, weight in weights.items():
        if symptom_data.get(symptom_name, False):
            raw_score += weight
            # Convert snake_case to readable label
            present.append(symptom_name.replace("_", " ").title())
        else:
            absent.append(symptom_name.replace("_", " ").title())

    # Cap at 1.0 (100%)
    risk_score = min(raw_score, 1.0)
    return risk_score, present, absent


def classify_risk_level(score: float) -> str:
    """Map a numeric score to a human-readable risk tier."""
    if score < 0.25:
        return "low"
    elif score < 0.55:
        return "moderate"
    else:
        return "high"


@router.post("/analyze", response_model=SymptomAnalysisResponse)
async def analyze_symptoms(symptoms: SymptomInput):
    """
    Submit a symptom questionnaire and receive a risk assessment + Claude explanation.
    """
    valid_types = ["breast", "cervical", "uterine"]
    if symptoms.cancer_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"cancer_type must be one of: {valid_types}"
        )

    # Calculate risk score
    risk_score, symptoms_present, symptoms_absent = calculate_risk(
        symptoms, symptoms.cancer_type
    )
    risk_level = classify_risk_level(risk_score)

    # Get Claude's explanation
    explanation = await explain_symptom_result(
        cancer_type=symptoms.cancer_type,
        risk_score=risk_score,
        risk_level=risk_level,
        symptoms_present=symptoms_present,
        symptoms_absent=symptoms_absent
    )

    return SymptomAnalysisResponse(
        cancer_type=symptoms.cancer_type,
        risk_score=round(risk_score, 4),
        risk_level=risk_level,
        symptoms_present=symptoms_present,
        symptoms_absent=symptoms_absent,
        explanation=explanation,
        disclaimer="This tool is for informational purposes only and does not constitute medical advice. Always consult a licensed physician."
    )
