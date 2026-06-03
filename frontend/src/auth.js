const SESSION_KEY = "iou_session";

export function getSession() {
  try {
    const raw = localStorage.getItem(SESSION_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function setSession(user) {
  localStorage.setItem(
    SESSION_KEY,
    JSON.stringify({
      id: user.id,
      username: user.username,
      display_name: user.display_name,
      avatar_url: user.avatar_url || null,
      role: user.role,
      is_active: user.is_active,
    }),
  );
}

export function clearSession() {
  localStorage.removeItem(SESSION_KEY);
}

export function parseApiError(err) {
  const message = err?.message || "请求失败";
  try {
    const data = JSON.parse(message);
    if (typeof data.detail === "string") return data.detail;
    if (Array.isArray(data.detail)) return data.detail.map((item) => item.msg).join("；");
  } catch {
    // ignore
  }
  return message;
}
