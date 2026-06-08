// App.jsx — Root component. Sets up page routing.
//
// 💡 LEARNING NOTE — What is a React component?
// A component is a reusable piece of UI. It's a function that returns JSX
// (HTML-like syntax). React builds your whole UI from a tree of components.
//
// 💡 LEARNING NOTE — State management with useState
// useState lets a component "remember" values between renders.
// When state changes, React re-renders that component automatically.
// Think of state as the component's memory.

import { useState } from "react";
import ImageAnalysis from "./pages/ImageAnalysis";
import SymptomChecker from "./pages/SymptomChecker";
import Results from "./pages/Results";
import "./index.css";

export default function App() {
  // activePage controls which page we show (simple client-side routing)
  const [activePage, setActivePage] = useState("home");

  // results stores the API response so Results page can display it
  const [results, setResults] = useState(null);

  const handleResults = (data) => {
    setResults(data);
    setActivePage("results");
  };

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-inner">
          <div className="logo" onClick={() => setActivePage("home")}>
            <span className="logo-icon">⬡</span>
            <span className="logo-text">CancerGuard<em>AI</em></span>
          </div>
          <nav>
            <button
              className={`nav-btn ${activePage === "image" ? "active" : ""}`}
              onClick={() => setActivePage("image")}
            >
              Image Analysis
            </button>
            <button
              className={`nav-btn ${activePage === "symptoms" ? "active" : ""}`}
              onClick={() => setActivePage("symptoms")}
            >
              Symptom Checker
            </button>
          </nav>
        </div>
      </header>

      <main className="app-main">
        {activePage === "home" && <HomePage setActivePage={setActivePage} />}
        {activePage === "image" && <ImageAnalysis onResults={handleResults} />}
        {activePage === "symptoms" && <SymptomChecker onResults={handleResults} />}
        {activePage === "results" && (
          <Results results={results} onReset={() => setActivePage("home")} />
        )}
      </main>

      <footer className="app-footer">
        <p>
          ⚠️ For informational purposes only. Not a substitute for medical advice.
          Always consult a licensed physician.
        </p>
      </footer>
    </div>
  );
}

function HomePage({ setActivePage }) {
  return (
    <div className="home">
      <div className="home-hero">
        <h1>Early Detection<br /><em>Saves Lives</em></h1>
        <p className="home-sub">
          AI-powered screening for breast, cervical, and uterine cancer risks.
          Upload a medical image or answer a symptom questionnaire.
        </p>
        <div className="home-cards">
          <button className="home-card" onClick={() => setActivePage("image")}>
            <span className="card-icon">🔬</span>
            <h3>Image Analysis</h3>
            <p>Upload a mammogram, histology slide, or ultrasound image for AI analysis.</p>
            <span className="card-cta">Upload Image →</span>
          </button>
          <button className="home-card" onClick={() => setActivePage("symptoms")}>
            <span className="card-icon">📋</span>
            <h3>Symptom Checker</h3>
            <p>Answer a short questionnaire about symptoms and risk factors.</p>
            <span className="card-cta">Start Questionnaire →</span>
          </button>
        </div>
      </div>
      <div className="disclaimer-banner">
        <strong>Medical Disclaimer:</strong> This application is a portfolio/demo tool.
        It does not provide medical diagnoses. Always seek professional medical advice.
      </div>
    </div>
  );
}
