// src/App.jsx
// Main page: report upload, emergency help, and the symptom checker.

import { useState } from "react";
import { uploadReport } from "./api";
import Symptoms from "./Symptoms";
import FindDoctor from "./FindDoctor";
import "./App.css";

const STATUS_STYLE = {
  HIGH: "card card-red",
  LOW: "card card-red",
  NORMAL: "card card-green",
  UNKNOWN: "card card-grey",
};

export default function App() {
  const [page, setPage] = useState("report");
  const [file, setFile] = useState(null);
  const [language, setLanguage] = useState("en");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [report, setReport] = useState(null);

  async function handleUpload(e) {
    e.preventDefault();
    if (!file) {
      setError("Please choose a report file first.");
      return;
    }
    setLoading(true);
    setError("");
    setReport(null);
    try {
      const data = await uploadReport(file, language);
      setReport(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }
  if (page === "doctor") {
    return (
      <div>
        <div className="page">
          <button onClick={() => setPage("report")}>← Back to report</button>
        </div>
        <FindDoctor />
      </div>
    );
  }
  if (page === "symptoms") {
    return (
      <div>
        <div className="page">
          <button onClick={() => setPage("report")}>← Back to report</button>
        </div>
        <Symptoms />
      </div>
    );
  }

  const needsAttention = report
    ? report.results.filter((r) => r.status === "HIGH" || r.status === "LOW").length
    : 0;

  return (
    <div className="page">
      <header>
        <h1>Arogya Mitra</h1>
        <p>Understand your medical report in simple words</p>
      </header>

      <section className="emergency">
        <h3>Emergency</h3>
        <p>If someone has chest pain, trouble breathing, or is unconscious, call now:</p>
        <div className="emergency-buttons">
          <a href="tel:112" className="emergency-btn">Call 112</a>
          <a href="tel:108" className="emergency-btn">Call 108 (Ambulance)</a>
        </div>
      </section>

      <div style={{ marginTop: 16 }}>
        <button onClick={() => setPage("symptoms")}>I Don't Feel Well</button>
        <button onClick={() => setPage("doctor")} style={{ marginLeft: 8 }}>Find a Doctor</button>
      </div>

      <form className="upload-box" onSubmit={handleUpload}>
        <label>
          Medical report (PDF, PNG or JPG)
          <input
            type="file"
            accept=".pdf,.png,.jpg,.jpeg"
            onChange={(e) => setFile(e.target.files[0] || null)}
          />
        </label>

        <label>
          Explanation language
          <select value={language} onChange={(e) => setLanguage(e.target.value)}>
            <option value="en">English</option>
            <option value="kn">Kannada</option>
            <option value="both">English + Kannada</option>
          </select>
        </label>

        <button type="submit" disabled={loading}>
          {loading ? "Reading your report..." : "Explain my report"}
        </button>
      </form>

      {error && <div className="error">{error}</div>}

      {report && (
        <section>
          <h2>
            {needsAttention === 0
              ? "All values are within the normal range"
              : `${needsAttention} value(s) need attention`}
          </h2>

          <div className="grid">
            {report.results.map((item, index) => (
              <div key={index} className={STATUS_STYLE[item.status] || "card card-grey"}>
                <div className="card-top">
                  <strong>{item.test}</strong>
                  <span className="badge">{item.status}</span>
                </div>
                <p className="value">
                  {item.value} {item.unit}
                </p>
                <p className="range">Normal: {item.normal_range}</p>
                <p>{item.explanation}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      <footer className="disclaimer">
        {report ? report.disclaimer : "This is guidance only, not a diagnosis. Please consult a qualified doctor."}
      </footer>
    </div>
  );
}
