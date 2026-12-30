import { useState } from "react";

function App() {
  const [status, setStatus] = useState("checking...");

  const checkHealth = async () => {
    try {
      const res = await fetch("http://localhost:8000/health");
      const data = await res.json();
      setStatus(data.status || "unknown");
    } catch (e) {
      setStatus("backend unreachable");
    }
  };

  return (
    <div style={{ padding: "2rem", fontFamily: "system-ui, sans-serif" }}>
      <h1>Quant Research Platform</h1>
      <p>Backend status: <strong>{status}</strong></p>
      <button onClick={checkHealth}>Check Health</button>
      <p>
        <small>
          Scaffolded from the FastAPI full-stack template. Connect React to the
          FastAPI backend at http://localhost:8000
        </small>
      </p>
    </div>
  );
}

export default App;