// All REST calls go through Vite proxy (/api)
// All WebSocket calls go through Vite proxy (/ws)

const API_BASE = "/api";
const WS_BASE = `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.host}/ws`;

/* -------------------- REST APIs -------------------- */

export async function fetchPosts(limit = 50, offset = 0) {
  const res = await fetch(`${API_BASE}/posts?limit=${limit}&offset=${offset}`);
  if (!res.ok) throw new Error("Failed to fetch posts");
  return res.json();
}

export async function fetchDistribution(hours = 24) {
  const res = await fetch(`${API_BASE}/sentiment/distribution?hours=${hours}`);
  if (!res.ok) throw new Error("Failed to fetch distribution");
  return res.json();
}

export async function fetchAggregate() {
  const res = await fetch(`${API_BASE}/sentiment/aggregate?period=hour`);
  if (!res.ok) throw new Error("Failed to fetch aggregate");
  return res.json();
}

/* -------------------- WebSocket -------------------- */

export function connectWebSocket(onMessage, onStatus) {
  const ws = new WebSocket(`${WS_BASE}/sentiment`);

  ws.onopen = () => {
    console.log("WebSocket connected");
    onStatus?.(true);
  };

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);

      // Backend sends:
      // { post_id, content, sentiment, confidence, created_at }
      onMessage(data);
    } catch (e) {
      console.error("Bad WS message", e, event.data);
    }
  };

  ws.onerror = (err) => {
    console.error("WebSocket error", err);
    onStatus?.(false);
  };

  ws.onclose = () => {
    console.warn("WebSocket closed");
    onStatus?.(false);

    //  Auto reconnect
    setTimeout(() => {
      connectWebSocket(onMessage, onStatus);
    }, 3000);
  };

  return ws;
}
