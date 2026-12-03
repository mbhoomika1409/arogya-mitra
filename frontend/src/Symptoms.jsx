// src/Symptoms.jsx
// "I Don't Feel Well" chat page: one follow-up question at a time.

import { useState } from "react";
import { askSymptoms } from "./api";

export default function Symptoms() {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState([]);
  const [language, setLanguage] = useState("en");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSend(e) {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage = { role: "user", content: input };
    const updated = [...messages, userMessage];
    setMessages(updated);
    setInput("");
    setLoading(true);
    setError("");

    try {
      const data = await askSymptoms(input, messages, language);
      const botText = data.follow_up
        ? `${data.reply}\n\n${data.follow_up}`
        : data.reply;
      setMessages([...updated, { role: "assistant", content: botText, warning: data.warning }]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page">
      <h1>I Don't Feel Well</h1>
      <p>Describe your symptoms. I'll ask a few questions to help you understand them.</p>

      <div className="upload-box">
        <label>
          Reply language
          <select value={language} onChange={(e) => setLanguage(e.target.value)}>
            <option value="en">English</option>
            <option value="kn">Kannada</option>
            <option value="both">English + Kannada</option>
          </select>
        </label>

        <div className="chat">
          {messages.map((m, i) => (
            <div key={i} className={m.role === "user" ? "bubble user" : "bubble bot"}>
              {m.warning && <strong>Urgent: </strong>}
              {m.content}
            </div>
          ))}
          {loading && <div className="bubble bot">Thinking...</div>}
        </div>

        <form onSubmit={handleSend} className="chat-form">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="For example: I have a headache for 2 days"
          />
          <button type="submit" disabled={loading}>Send</button>
        </form>
      </div>

      {error && <div className="error">{error}</div>}

      <footer className="disclaimer">
        This is guidance only, not a diagnosis. In an emergency, call 108 or 112.
      </footer>
    </div>
  );
}
