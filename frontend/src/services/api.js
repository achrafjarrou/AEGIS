/**
 * AEGIS Frontend API Client
 * Connects to the FastAPI backend for authenticated requests
 * and SSE streaming.
 */

const BASE_URL = window.AEGIS_API_URL || "http://localhost:8000/api/v1";

// ── Auth token management ────────────────────────────────────
const getToken = () => localStorage.getItem("aegis_token");
const setToken = (t) => localStorage.setItem("aegis_token", t);
const clearToken = () => localStorage.removeItem("aegis_token");

function authHeaders() {
  const token = getToken();
  return {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };
}

// ── Generic request ───────────────────────────────────────────
async function request(method, path, body = null) {
  const res = await fetch(`${BASE_URL}${path}`, {
    method,
    headers: authHeaders(),
    body: body ? JSON.stringify(body) : null,
  });

  if (res.status === 401) {
    clearToken();
    window.dispatchEvent(new Event("aegis:unauthorized"));
    throw new Error("Non authentifié");
  }

  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Erreur API");
  return data;
}

// ── Auth ──────────────────────────────────────────────────────
export const api = {
  auth: {
    register: (payload) => request("POST", "/auth/register", payload),
    login: (payload) => request("POST", "/auth/login", payload),
  },

  sessions: {
    create: (payload) => request("POST", "/sessions/", payload),
    list: () => request("GET", "/sessions/"),
    get: (id) => request("GET", `/sessions/${id}`),
    end: (id, payload) => request("POST", `/sessions/${id}/end`, payload),
  },

  analytics: {
    dashboard: () => request("GET", "/analytics/dashboard"),
  },

  questions: {
    list: (type = null, difficulty = null) => {
      const params = new URLSearchParams();
      if (type) params.append("type", type);
      if (difficulty) params.append("difficulty", difficulty);
      return request("GET", `/questions/?${params}`);
    },
  },

  // ── SSE Streaming ─────────────────────────────────────────
  /**
   * Stream AI response token-by-token.
   * onToken(token: string) called for each token.
   * onDone() called when stream ends.
   */
  async streamChat({ messages, interviewType, company, role, difficulty, onToken, onDone, onError }) {
    try {
      const res = await fetch(`${BASE_URL}/stream/chat`, {
        method: "POST",
        headers: authHeaders(),
        body: JSON.stringify({
          messages,
          interview_type: interviewType,
          company,
          role,
          difficulty,
        }),
      });

      if (!res.ok) throw new Error("Streaming error");

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() || "";

        for (const line of lines) {
          if (!line.startsWith("data: ")) continue;
          const raw = line.slice(6).trim();
          if (raw === "[DONE]") continue;
          try {
            const evt = JSON.parse(raw);
            if (evt.type === "token") onToken(evt.content);
            else if (evt.type === "done") onDone?.();
            else if (evt.type === "error") onError?.(evt.message);
          } catch {}
        }
      }
      onDone?.();
    } catch (e) {
      onError?.(e.message);
    }
  },

  // ── Score via backend (with ML calibration) ───────────────
  async scoreSession({ messages, interviewType, company, role, integrityScore }) {
    return request("POST", "/stream/score", {
      messages,
      interview_type: interviewType,
      company,
      role,
      integrity_score: integrityScore ?? 100,
    });
  },

  // ── AI text detection ─────────────────────────────────────
  async detectAI(text) {
    return request("POST", "/stream/detect-ai", { text });
  },

  // ── Hint generation ───────────────────────────────────────
  async getHint({ messages, hintLevel, interviewType }) {
    return request("POST", "/stream/hint", {
      messages,
      hint_level: hintLevel,
      interview_type: interviewType,
    });
  },
};

export { setToken, getToken, clearToken };
