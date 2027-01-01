import { useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";
const EXAMPLE_PROMPT = "What is 789 × 56?";

function formatToolResult(result) {
  if (!result) return "No tool was required for this response.";
  return JSON.stringify(result, null, 2);
}

function App() {
  const [message, setMessage] = useState(EXAMPLE_PROMPT);
  const [documentFile, setDocumentFile] = useState(null);
  const [response, setResponse] = useState(null);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    const trimmedMessage = message.trim();
    if (!trimmedMessage || isLoading) return;

    setIsLoading(true);
    setError("");

    try {
      const requestOptions = documentFile
        ? {
            method: "POST",
            body: (() => {
              const formData = new FormData();
              formData.append("message", trimmedMessage);
              formData.append("user_id", "portfolio_user");
              formData.append("file", documentFile);
              return formData;
            })(),
          }
        : {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: trimmedMessage, user_id: "portfolio_user" }),
          };

      const apiResponse = await fetch(
        `${API_URL}${documentFile ? "/chat/document" : "/chat"}`,
        requestOptions
      );

      if (!apiResponse.ok) {
        const details = await apiResponse.json().catch(() => null);
        throw new Error(details?.detail || `The agent returned ${apiResponse.status}.`);
      }

      setResponse(await apiResponse.json());
    } catch (requestError) {
      setResponse(null);
      setError(requestError.message || "I couldn't reach the local agent. Start the FastAPI server on port 8000 and try again.");
      console.error(requestError);
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <main className="app-shell">
      <section className="hero" aria-labelledby="page-title">
        <div className="eyebrow"><span className="status-dot" /> Live learning loop</div>
        <h1 id="page-title">Self-Learning<br />AI Agent</h1>
        <p>
          An experience-driven assistant that plans, uses tools, evaluates its work,
          and records useful lessons.
        </p>
        <div className="hero-stats" aria-label="Agent capabilities">
          <span>Memory</span><span>Tools</span><span>Evaluation</span>
        </div>
      </section>

      <section className="workspace" aria-label="Agent workspace">
        <header className="workspace-header">
          <div>
            <p className="section-label">Portfolio demo</p>
            <h2>Ask the agent</h2>
          </div>
          <div className="api-status"><span className="status-dot" /> Local API</div>
        </header>

        <form className="composer" onSubmit={handleSubmit}>
          <label htmlFor="message">Your question</label>
          <div className="input-row">
            <input
              id="message"
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder="Ask a question or give the agent a task..."
              autoComplete="off"
            />
            <button type="submit" disabled={isLoading || !message.trim()}>
              {isLoading ? "Thinking..." : "Send"}
              <span aria-hidden="true">↗</span>
            </button>
          </div>
          <div className="document-upload">
            <label htmlFor="document">Optional PDF</label>
            <input
              id="document"
              className="file-input"
              type="file"
              accept="application/pdf,.pdf"
              onChange={(event) => setDocumentFile(event.target.files?.[0] ?? null)}
            />
            <span>{documentFile ? documentFile.name : "Text-based PDF, up to 10 MB"}</span>
          </div>
        </form>

        {error && <p className="error-message" role="alert">{error}</p>}

        {!response && !error && (
          <section className="empty-state" aria-live="polite">
            <div className="empty-icon">✦</div>
            <h3>Ready to learn</h3>
            <p>Send a prompt to see the agent's answer, tool trace, evaluation, and lesson.</p>
          </section>
        )}

        {response && (
          <section className="response-panel" aria-live="polite">
            <div className="answer-card">
              <div className="card-kicker">Agent response</div>
              <p>{response.answer || "The agent did not return an answer."}</p>
            </div>

            <div className="insights-grid">
              <article className="insight-card score-card">
                <div className="card-kicker">Evaluation score</div>
                <div className="score-value">{Number(response.evaluation_score ?? 0).toFixed(1)}</div>
                <div className="score-scale"><span style={{ width: `${Math.min(Math.max(Number(response.evaluation_score ?? 0), 0), 1) * 100}%` }} /></div>
              </article>

              <article className="insight-card">
                <div className="card-kicker">Tool used</div>
                <strong>{response.tool_used || "No tool used"}</strong>
                {response.tool_input && <code>{response.tool_input}</code>}
              </article>
            </div>

            <article className="detail-card">
              <div className="card-kicker">Tool result</div>
              <pre>{formatToolResult(response.tool_result)}</pre>
            </article>

            <article className="lesson-card">
              <span className="lesson-icon" aria-hidden="true">✦</span>
              <div>
                <div className="card-kicker">What the agent learned</div>
                <p>{response.learned_lesson || "No new lesson was recorded for this interaction."}</p>
              </div>
            </article>
          </section>
        )}
      </section>
    </main>
  );
}

createRoot(document.getElementById("root")).render(<App />);
