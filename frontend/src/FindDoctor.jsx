// src/FindDoctor.jsx
// Find a Doctor: opens Google Maps for nearby hospitals and clinics.

import { useState } from "react";

const SEARCHES = [
  { label: "Hospitals", query: "hospitals near me" },
  { label: "Clinics", query: "clinics near me" },
  { label: "Emergency rooms", query: "emergency room near me" },
  { label: "Government hospitals", query: "government hospital near me" },
];

export default function FindDoctor() {
  const [place, setPlace] = useState("");

  function openMaps(query) {
    const text = place.trim() ? `${query} in ${place.trim()}` : query;
    window.open(`https://www.google.com/maps/search/${encodeURIComponent(text)}`, "_blank");
  }

  return (
    <div className="page">
      <h1>Find a Doctor</h1>
      <p>Find hospitals and clinics near you. Enter your area (optional), then choose a search.</p>

      <div className="upload-box">
        <label>
          Your area or city (optional)
          <input
            value={place}
            onChange={(e) => setPlace(e.target.value)}
            placeholder="For example: Bengaluru, Jayanagar"
          />
        </label>

        <div className="doctor-buttons">
          {SEARCHES.map((s) => (
            <button key={s.label} onClick={() => openMaps(s.query)}>
              {s.label}
            </button>
          ))}
        </div>
      </div>

      <footer className="disclaimer">
        For a medical emergency, call 108 or 112 first. Google Maps opens in a new tab.
      </footer>
    </div>
  );
}
