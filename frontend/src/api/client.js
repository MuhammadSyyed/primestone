import { API_BASE } from "../constants/site";

function authHeaders(token) {
  const headers = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  return headers;
}

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, options);
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = data.detail;
    const message = Array.isArray(detail)
      ? detail.map((d) => d.msg).join(", ")
      : detail || res.statusText;
    throw new Error(message);
  }
  return data;
}

export const api = {
  get: (path, token) =>
    request(path, { headers: authHeaders(token) }),

  post: (path, body, token) =>
    request(path, {
      method: "POST",
      headers: authHeaders(token),
      body: JSON.stringify(body),
    }),

  put: (path, body, token) =>
    request(path, {
      method: "PUT",
      headers: authHeaders(token),
      body: JSON.stringify(body),
    }),

  patch: (path, body, token) =>
    request(path, {
      method: "PATCH",
      headers: authHeaders(token),
      body: JSON.stringify(body),
    }),

  delete: (path, token) =>
    request(path, {
      method: "DELETE",
      headers: authHeaders(token),
    }),

  login: async (email, password) => {
    const form = new URLSearchParams();
    form.set("username", email);
    form.set("password", password);
    const res = await fetch(`${API_BASE}/api/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: form,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || "Login failed");
    return data;
  },
};

export function formatPrice(value, listingType) {
  if (value == null) return "—";
  const formatted = new Intl.NumberFormat("en-GB", {
    style: "currency",
    currency: "GBP",
    maximumFractionDigits: 0,
  }).format(value);
  return listingType === "rent" ? `${formatted} pcm` : formatted;
}
