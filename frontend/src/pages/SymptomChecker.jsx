// SymptomChecker.jsx — Multi-step symptom questionnaire
//
// 💡 LEARNING NOTE — Multi-step forms in React
// We use a "step" state variable to track which section of the form is visible.
// Each step renders different questions. All answers accumulate in one
// "answers" state object — we spread new answers in on each update.
//
// 💡 LEARNING NOTE — Spreading state
// When updating an object in state, NEVER mutate it directly.
// Instead, create a new object: { ...prevState, newKey: newValue }
// This tells React something changed and triggers a re-render.

import { useState } from "react";

const API_BASE = "http://localhost:8000/api";

// Each cancer type has its own set of questions
const QUESTION_SETS = {
  breast: [
    { key: "breast_lump", label: "Have you noticed a lump or thickening in your breast or armpit?" },
    { key: "nipple_discharge", label: "Have you experienced any nipple discharge (other than during pregnancy/breastfeeding)?" },
    { key: "breast_skin_changes", label: "Have you noticed any changes in breast skin (dimpling, redness, scaling)?" },
    { key: "breast_pain", label: "Do you experience persistent breast pain?" },
    { key: "unexplained_weight_loss", label: "Have you had unexplained weight loss recently?" },
    { key: "fatigue", label: "Do you experience unusual or persistent fatigue?" },
    { key: "family_history", label: "Do you have a family history of breast cancer?" },
    { key: "age_over_50", label: "Are you over 50 years old?" },
  ],
  cervical: [
    { key: "abnormal_bleeding", label: "Have you experienced unusual bleeding (between periods, after sex, or post-menopause)?" },
    { key: "unusual_discharge", label: "Have you noticed unusual vaginal discharge?" },
    { key: "pelvic_pain", label: "Do you experience pelvic pain unrelated to menstruation?" },
    { key: "pain_during_intercourse", label: "Do you experience pain during sexual intercourse?" },
    { key: "unexplained_weight_loss", label: "Have you had unexplained weight loss recently?" },
    { key: "smoker", label: "Are you a current or former smoker?" },
    { key: "family_history", label: "Do you have a family history of cervical cancer?" },
  ],
  uterine: [
    { key: "postmenopausal_bleeding", label: "Have you experienced bleeding after menopause?" },
    { key: "prolonged_periods", label: "Have your periods become unusually heavy or prolonged?" },
    { key: "pelvic_pressure", label: "Do you feel a persistent feeling of pressure or fullness in the pelvis?" },
    { key: "pelvic_pain", label: "Do you experience pelvic pain?" },
    { key: "unexplained_weight_loss", label: "Have you had unexplained weight loss recently?" },
    { key: "age_over_50", label: "Are you over 50 years old?" },
    { key: "family_history", label: "Do you have a family history of uterine cancer?" },
  ],
};

const CANCER_TYPES = [
  { value: "breast", label: "Breast Cancer", icon: "🎗️", color: "#e91e8c" },
  { value: "cervical", label: "Cervical Cancer", icon: "🔴", color: "#e53935" },
  { value: "uterine", label: "Uterine Cancer", icon: "🟣", color: "#7b1fa2" },
];

export default function SymptomChecker({ onResults }) {
  const [step, setStep] = useState(1);              // 1 = select type, 2 = questions
  const [cancerType, setCancerType] = useState(null);
  const [answers, setAnswers] = useState({});       // { symptom_key: true/false }
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const questions = cancerType ? QUESTION_SETS[cancerType] : [];

  const handleAnswer = (key, value) => {
    // 💡 Spread operator creates a new object (immutable update pattern)
    setAnswers(prev => ({ ...prev, [key]: value }));
  };

  const answeredCount = Object.keys(answers).length;
  const totalQuestions = questions.length;
  const progress = totalQuestions > 0 ? (answeredCount / totalQuestions) * 100 : 0;

  const handleSubmit = async () => {
    if (answeredCount < totalQuestions) {
      setError("Please answer all questions before submitting.");
      return;
    }

    setLoading(true);
    setError(null);

    // Build the request body — matches SymptomInput Pydantic model in FastAPI
    const requestBody = {
      cancer_type: cancerType,
      // Default all symptom fields to false, then override with answers
      unexplained_weight_loss: false,
      fatigue: false,
      pain: false,
      breast_lump: false,
      nipple_discharge: false,
      breast_skin_changes: false,
      breast_pain: false,
      abnormal_bleeding: false,
      unusual_discharge: false,
      pelvic_pain: false,
      pain_during_intercourse: false,
      postmenopausal_bleeding: false,
      prolonged_periods: false,
      pelvic_pressure: false,
      family_history: false,
      age_over_50: false,
      smoker: false,
      ...answers,  // Override defaults with actual answers
    };

    try {
      // 💡 LEARNING NOTE — JSON vs FormData
      // For symptom data (plain key/value pairs), we send JSON.
      // For files, we use FormData. Know which to use when!
      const response = await fetch(`${API_BASE}/symptoms/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(requestBody),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || "Analysis failed");
      }

      const data = await response.json();
      onResults({ ...data, mode: "symptoms" });

    } catch (err) {
      setError(err.message || "Something went wrong. Is the backend running?");
    } finally {
      setLoading(false);
    }
  };

  // Step 1: Select cancer type
  if (step === 1) {
    return (
      <div className="page-container">
        <div className="page-header">
          <h2>Symptom Checker</h2>
          <p>Select the type of cancer you'd like to screen for.</p>
        </div>
        <div className="type-selector vertical">
          {CANCER_TYPES.map((type) => (
            <button
              key={type.value}
              className={`type-btn large ${cancerType === type.value ? "selected" : ""}`}
              onClick={() => setCancerType(type.value)}
            >
              <span className="type-icon">{type.icon}</span>
              <div>
                <strong>{type.label}</strong>
                <p>Answer questions about common {type.label.toLowerCase()} risk indicators</p>
              </div>
            </button>
          ))}
        </div>
        <button
          className="submit-btn"
          disabled={!cancerType}
          onClick={() => setStep(2)}
        >
          Start Questionnaire →
        </button>
      </div>
    );
  }

  // Step 2: Answer questions
  return (
    <div className="page-container">
      <div className="page-header">
        <button className="back-btn" onClick={() => { setStep(1); setAnswers({}); }}>
          ← Back
        </button>
        <h2>{CANCER_TYPES.find(t => t.value === cancerType)?.label} Questionnaire</h2>
        <p>Please answer honestly. All responses are private.</p>
      </div>

      {/* Progress bar */}
      <div className="progress-bar-container">
        <div className="progress-bar" style={{ width: `${progress}%` }} />
        <span className="progress-label">{answeredCount} / {totalQuestions} answered</span>
      </div>

      {/* Questions */}
      <div className="questions-list">
        {questions.map((q, index) => (
          <div key={q.key} className="question-card">
            <p className="question-text">
              <span className="question-num">{index + 1}</span>
              {q.label}
            </p>
            <div className="answer-buttons">
              <button
                className={`answer-btn yes ${answers[q.key] === true ? "selected" : ""}`}
                onClick={() => handleAnswer(q.key, true)}
              >
                Yes
              </button>
              <button
                className={`answer-btn no ${answers[q.key] === false ? "selected" : ""}`}
                onClick={() => handleAnswer(q.key, false)}
              >
                No
              </button>
            </div>
          </div>
        ))}
      </div>

      {error && <div className="error-banner">⚠️ {error}</div>}

      <button
        className="submit-btn"
        onClick={handleSubmit}
        disabled={loading || answeredCount < totalQuestions}
      >
        {loading ? (
          <span className="loading-text"><span className="spinner" /> Analyzing with AI...</span>
        ) : (
          `Submit (${answeredCount}/${totalQuestions} answered)`
        )}
      </button>
    </div>
  );
}
