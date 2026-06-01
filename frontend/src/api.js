const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000/api/v1";

let currentUserId = null;

export function setCurrentUserId(userId) {
  currentUserId = userId ? Number(userId) : null;
}

export function getCurrentUserId() {
  return currentUserId;
}

async function request(path, options = {}) {
  const headers = options.body instanceof FormData ? {} : { "Content-Type": "application/json" };
  if (currentUserId) {
    headers["X-User-Id"] = String(currentUserId);
  }

  const response = await fetch(`${API_BASE}${path}`, {
    headers,
    ...options,
  });
  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `HTTP ${response.status}`);
  }
  return response.json();
}

export const api = {
  login: (payload) => request("/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  me: () => request("/auth/me"),
  users: () => request("/users"),
  createUser: (payload) => request("/users", { method: "POST", body: JSON.stringify(payload) }),
  updateUser: (id, payload) => request(`/users/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  vendors: () => request("/vendors"),
  scenarios: () => request("/scenarios"),
  categories: (scenarioId) => request(`/categories${scenarioId ? `?scenario_id=${scenarioId}` : ""}`),
  tasks: (type) => request(`/tasks${type ? `?task_type=${type}` : ""}`),
  task: (id) => request(`/tasks/${id}`),
  createTask: (payload) => request("/tasks", { method: "POST", body: JSON.stringify(payload) }),
  updateTask: (id, payload) => request(`/tasks/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  deleteTask: (id) => request(`/tasks/${id}`, { method: "DELETE" }),
  createPair: (taskId, payload) => request(`/tasks/${taskId}/pairs`, { method: "POST", body: JSON.stringify(payload) }),
  saveAnnotations: (taskId, payload) =>
    request(`/tasks/${taskId}/annotations`, { method: "POST", body: JSON.stringify(payload) }),
  detectDebugTargets: (formData) => request("/debug/target-detection", { method: "POST", body: formData }),
  detectPairTargets: (pairId) => request(`/pairs/${pairId}/target-detection`, { method: "POST" }),
  submitTask: (id) => request(`/tasks/${id}/submit`, { method: "POST" }),
  reviewPair: (pairId, payload) => request(`/pairs/${pairId}/review`, { method: "POST", body: JSON.stringify(payload) }),
  uploadFile: (taskId, role, file, pairId, timeKey) => {
    const form = new FormData();
    form.append("task_id", taskId);
    form.append("role", role);
    if (pairId) form.append("pair_id", pairId);
    if (timeKey) form.append("time_key", timeKey);
    form.append("file", file);
    return request("/uploads/file", { method: "POST", body: form });
  },
};
