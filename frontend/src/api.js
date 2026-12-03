// src/api.js
// Sends requests to the FastAPI backend.

const API_BASE = "http://localhost:8000";

export async function uploadReport(file, language) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("language", language);

  const response = await fetch(`${API_BASE}/api/report/upload`, {
    method: "POST",
    body: formData,
  });

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || "Upload failed");
  }
  return data;
}
export async function askSymptoms(message, history, language) {
  const response = await fetch("http://localhost:8000/api/symptoms/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, history, language }),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || "Could not get a reply");
  }
  return data;
}
