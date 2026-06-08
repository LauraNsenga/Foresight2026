// Results.jsx — Displays the AI analysis results
//
// 💡 LEARNING NOTE — Conditional rendering
// In React, you conditionally show UI using ternaries or && operators.
// { condition && <Component /> } renders Component only if condition is truthy.
// { condition ? <A /> : <B /> } renders A or B based on condition.

export default function Results({ results, onReset }) {
  if (!results) return null;

  const isHighRisk = results.risk_level === "high" || results.risk_score >= 0.55;
  const isLowConfidence = results.confidence !== undefined && !results.is_high_confidence;

  const riskColors = {
    low: "#22c55e",
    moderate: "#f59e0b",
    high: "#ef4444",
  };

  // For image analysis, derive a display risk level from confidence + label
  const displayRiskLevel = results.risk_level || (
    results.is_high_confidence ? "moderate" : "low"
  );

  return (
    <div className="page-container results-page">
      <div className="page-header">
        <h2>Analysis Results</h2>
        <p>
          {results.cancer_type.charAt(0).toUpperCase() + results.cancer_type.slice(1)} cancer{" "}
          {results.mode === "image" ? "image analysis" : "symptom assessment"}
        </p>
      </div>

      {/* Risk Level Badge */}
      <div className="result-card">
        <div
          className="risk-badge"
          style={{ backgroundColor: riskColors[displayRiskLevel] || riskColors.moderate }}
        >
          <span className="risk-icon">
            {displayRiskLevel === "low" ? "✓" : displayRiskLevel === "high" ? "!" : "~"}
          </span>
          <div>
            <div className="risk-level-label">Risk Level</div>
            <div className="risk-level-value">
              {displayRiskLevel.toUpperCase()}
            </div>
          </div>
        </div>

        {/* Score bar for symptoms */}
        {results.risk_score !== undefined && (
          <div className="score-section">
            <div className="score-label">
              Risk Score: <strong>{(results.risk_score * 100).toFixed(0)}%</strong>
            </div>
            <div className="score-bar-track">
              <div
                className="score-bar-fill"
                style={{
                  width: `${results.risk_score * 100}%`,
                  backgroundColor: riskColors[displayRiskLevel],
                }}
              />
            </div>
          </div>
        )}

        {/* Confidence for image analysis */}
        {results.confidence !== undefined && (
          <div className="score-section">
            <div className="score-label">
              Model Confidence: <strong>{(results.confidence * 100).toFixed(1)}%</strong>
              {isLowConfidence && (
                <span className="low-confidence-tag"> ⚠️ Low confidence</span>
              )}
            </div>
            <div className="score-bar-track">
              <div
                className="score-bar-fill"
                style={{ width: `${results.confidence * 100}%`, backgroundColor: "#6366f1" }}
              />
            </div>
          </div>
        )}

        {/* Model label for image mode */}
        {results.interpreted_label && (
          <div className="label-section">
            <span className="label-tag">Model finding:</span>
            <span className="label-value">{results.interpreted_label}</span>
          </div>
        )}
      </div>

      {/* Claude's Explanation */}
      <div className="result-card explanation-card">
        <h3>
          <span className="ai-badge">AI</span>
          Plain-Language Explanation
        </h3>
        <p className="explanation-text">{results.explanation}</p>
      </div>

      {/* Symptoms summary (symptom mode only) */}
      {results.symptoms_present?.length > 0 && (
        <div className="result-card">
          <h3>Reported Symptoms</h3>
          <div className="symptoms-grid">
            {results.symptoms_present.map((s) => (
              <div key={s} className="symptom-chip present">✓ {s}</div>
            ))}
          </div>
        </div>
      )}

      {/* Disclaimer */}
      <div className="disclaimer-card">
        <strong>⚕️ Medical Disclaimer</strong>
        <p>{results.disclaimer}</p>
      </div>

      <div className="result-actions">
        <button className="submit-btn secondary" onClick={onReset}>
          Start New Assessment
        </button>
      </div>
    </div>
  );
}
