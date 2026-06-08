import { useState, useRef } from "react";

const API_BASE = "http://localhost:8000/api";

const CANCER_TYPES = [
  { value: "breast", label: "Breast Cancer", icon: "🎗️" },
  { value: "cervical", label: "Cervical Cancer", icon: "🔴" },
  { value: "uterine", label: "Uterine Cancer", icon: "🟣" },
];

export default function ImageAnalysis({ onResults }) {
  const [cancerType, setCancerType] = useState("breast");
  const [selectedFile, setSelectedFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const fileInputRef = useRef(null);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setSelectedFile(file);
    setError(null);
    setPreview(URL.createObjectURL(file));
  };

  const handleSubmit = async () => {
    if (!selectedFile) { setError("Please select an image first."); return; }
    setLoading(true);
    setError(null);
    const formData = new FormData();
    formData.append("file", selectedFile);
    formData.append("cancer_type", cancerType);
    try {
      const response = await fetch(`${API_BASE}/image/analyze`, { method: "POST", body: formData });
      if (!response.ok) { const e = await response.json(); throw new Error(e.detail || "Analysis failed"); }
      const data = await response.json();
      onResults({ ...data, mode: "image" });
    } catch (err) {
      setError(err.message || "Something went wrong. Is the backend running?");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <h2>Medical Image Analysis</h2>
        <p>Upload a medical image for AI-powered cancer risk screening.</p>
      </div>
      <div className="form-section">
        <label className="form-label">Select Cancer Type</label>
        <div className="type-selector">
          {CANCER_TYPES.map((type) => (
            <button key={type.value} className={`type-btn ${cancerType === type.value ? "selected" : ""}`} onClick={() => setCancerType(type.value)}>
              <span>{type.icon}</span><span>{type.label}</span>
            </button>
          ))}
        </div>
      </div>
      <div className="form-section">
        <label className="form-label">Upload Image</label>
        <div className={`upload-zone ${preview ? "has-preview" : ""}`} onClick={() => fileInputRef.current?.click()}>
          {preview ? <img src={preview} alt="Preview" className="image-preview" /> : (
            <div className="upload-placeholder">
              <span className="upload-icon">📁</span>
              <p>Click to upload or drag & drop</p>
              <p className="upload-hint">JPG, PNG, or TIFF · Max 10MB</p>
            </div>
          )}
        </div>
        <input ref={fileInputRef} type="file" accept="image/jpeg,image/png,image/tiff" onChange={handleFileChange} style={{ display: "none" }} />
        {selectedFile && <p className="file-name">Selected: {selectedFile.name}</p>}
      </div>
      {error && <div className="error-banner">⚠️ {error}</div>}
      <button className="submit-btn" onClick={handleSubmit} disabled={loading || !selectedFile}>
        {loading ? <span className="loading-text"><span className="spinner" /> Analyzing with AI...</span> : "Analyze Image"}
      </button>
      <p className="form-disclaimer">Images are processed locally and not stored.</p>
    </div>
  );
}
