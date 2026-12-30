import { useState } from "react";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

function App() {
  const [status, setStatus] = useState("not checked");

  const checkHealth = async () => {
    setStatus("checking...");
    try {
      const res = await fetch(`${API_URL}/health`);
      const data = await res.json();
      setStatus(data.status || "unknown");
    } catch (e) {
      setStatus("backend unreachable");
    }
  };

  return (
    <div>
      <h1>Quant Research Platform</h1>
      <p>
        API base: <code>{API_URL}</code>
      </p>
      <p>
        Backend status: <strong>{status}</strong>
      </p>
      <button onClick={checkHealth}>Check Health</button>
      <p>
        <small>
          Lightweight research portal scaffold. Full dashboard (Phase 2) will
          consume the quant-core backtest and risk endpoints.
        </small>
      </p>
    </div>
  );
}

export default App;
