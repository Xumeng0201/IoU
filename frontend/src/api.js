const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000/api/v1";
const DEFAULT_TIMEOUT_MS = 30000;
const UPLOAD_TIMEOUT_MS = 180000;

let currentUserId = null;

export function setCurrentUserId(userId) {
  currentUserId = userId ? Number(userId) : null;
}

export function getCurrentUserId() {
  return currentUserId;
}

async function request(path, options = {}, { timeoutMs = DEFAULT_TIMEOUT_MS } = {}) {
  const headers = options.body instanceof FormData ? {} : { "Content-Type": "application/json" };
  if (currentUserId) {
    headers["X-User-Id"] = String(currentUserId);
  }

  const controller = timeoutMs > 0 ? new AbortController() : null;
  const timeoutId = controller ? setTimeout(() => controller.abort(), timeoutMs) : null;
  try {
    const response = await fetch(`${API_BASE}${path}`, {
      headers,
      ...options,
      signal: options.signal ?? controller?.signal,
    });
    if (!response.ok) {
      const message = await response.text();
      throw new Error(message || `HTTP ${response.status}`);
    }
    return response.json();
  } catch (err) {
    if (err?.name === "AbortError") {
      throw new Error("请求超时，请稍后重试");
    }
    throw err;
  } finally {
    if (timeoutId) clearTimeout(timeoutId);
  }
}

export const api = {
  login: (payload) => request("/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  me: () => request("/auth/me"),
  updateProfile: (payload) => request("/auth/me", { method: "PATCH", body: JSON.stringify(payload) }),
  uploadAvatar: (file) => {
    const form = new FormData();
    form.append("file", file);
    return request("/auth/me/avatar", { method: "POST", body: form });
  },
  users: () => request("/users"),
  createUser: (payload) => request("/users", { method: "POST", body: JSON.stringify(payload) }),
  updateUser: (id, payload) => request(`/users/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  createVendor: (payload) => request("/vendors", { method: "POST", body: JSON.stringify(payload) }),
  updateVendor: (id, payload) => request(`/vendors/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  deleteVendor: (id) => request(`/vendors/${id}`, { method: "DELETE" }),
  vendors: () => request("/vendors"),
  scenarios: () => request("/scenarios"),
  categories: (scenarioId) => request(`/categories${scenarioId ? `?scenario_id=${scenarioId}` : ""}`),
  tasks: (type) => request(`/tasks${type ? `?task_type=${type}` : ""}`),
  task: (id) => request(`/tasks/${id}`),
  createTask: (payload) => request("/tasks", { method: "POST", body: JSON.stringify(payload) }),
  updateTask: (id, payload) => request(`/tasks/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  deleteTask: (id) => request(`/tasks/${id}`, { method: "DELETE" }),
  createPair: (taskId, payload) => request(`/tasks/${taskId}/pairs`, { method: "POST", body: JSON.stringify(payload) }),
  updatePair: (pairId, payload) => request(`/pairs/${pairId}`, { method: "PATCH", body: JSON.stringify(payload) }),
  createPairs: (taskId, payload) => request(`/tasks/${taskId}/pairs/bulk`, { method: "POST", body: JSON.stringify(payload) }),
  saveAnnotations: (taskId, payload) =>
    request(`/tasks/${taskId}/annotations`, { method: "POST", body: JSON.stringify(payload) }),
  ocrStatus: () => request("/ocr/status"),
  extractTimestamp: (file, { timeoutMs = 90000 } = {}) => {
    const form = new FormData();
    form.append("file", file);
    return request("/ocr/timestamp", { method: "POST", body: form }, { timeoutMs });
  },
  detectDebugTargets: (formData) => request("/debug/target-detection", { method: "POST", body: formData }),
  detectPairTargets: (pairId) => request(`/pairs/${pairId}/target-detection`, { method: "POST" }),
  evaluatePair: (pairId) => request(`/pairs/${pairId}/evaluate`, { method: "POST" }),
  submitTask: (id) => request(`/tasks/${id}/submit`, { method: "POST" }),
  reviewPair: (pairId, payload) => request(`/pairs/${pairId}/review`, { method: "POST", body: JSON.stringify(payload) }),
  uploadFile: (taskId, role, file, pairId, timeKey) => {
    const form = new FormData();
    form.append("task_id", taskId);
    form.append("role", role);
    if (pairId) form.append("pair_id", pairId);
    if (timeKey) form.append("time_key", timeKey);
    form.append("file", file);
    return request("/uploads/file", { method: "POST", body: form }, { timeoutMs: UPLOAD_TIMEOUT_MS });
  },
};
