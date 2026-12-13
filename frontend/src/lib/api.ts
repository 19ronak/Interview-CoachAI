export const API_BASE = (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000").trim().replace(/\/$/, "");

export class ApiError extends Error {
  constructor(message: string, public status?: number, public kind: "http" | "network" | "timeout" = "http") {
    super(message);
    this.name = "ApiError";
  }
}

export async function apiRequest<T>(path: string, init: RequestInit = {}, timeoutMs = 60_000): Promise<T> {
  const headers = new Headers(init.headers);
  const isFormData = typeof FormData !== "undefined" && init.body instanceof FormData;
  if (init.body && !isFormData && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(new DOMException("Request timed out", "TimeoutError")), timeoutMs);
  try {
    const response = await fetch(`${API_BASE}${path}`, { ...init, headers, cache: "no-store", signal: controller.signal });
    const raw = await response.text();
    let result: unknown = {};
    try { result = raw ? JSON.parse(raw) : {}; } catch { result = { detail: raw }; }
    if (!response.ok) {
      const body = result as Record<string, unknown>;
      throw new ApiError(String(body.error ?? body.detail ?? body.message ?? `Request failed (${response.status})`), response.status);
    }
    return result as T;
  } catch (reason) {
    if (reason instanceof ApiError) throw reason;
    if (reason instanceof DOMException && (reason.name === "TimeoutError" || reason.name === "AbortError")) {
      throw new ApiError("This request took too long. Your submitted information remains available; retry when ready.", undefined, "timeout");
    }
    if (reason instanceof TypeError) {
      throw new ApiError(`Could not reach the Interview Coach backend at ${API_BASE}. Check that the backend is running and NEXT_PUBLIC_API_URL is configured correctly.`, undefined, "network");
    }
    throw reason;
  } finally {
    clearTimeout(timeout);
  }
}

export function questionText(value: unknown): string {
  if (typeof value === "string") return value;
  if (value && typeof value === "object") {
    const record = value as Record<string, unknown>;
    return String(record.question ?? record.text ?? "");
  }
  return "";
}

export function asRecord(value: unknown): Record<string, unknown> {
  return value && typeof value === "object" && !Array.isArray(value) ? value as Record<string, unknown> : {};
}

export function displayText(value: unknown): string {
  if (Array.isArray(value)) return value.map(displayText).join(" · ");
  if (value === null || value === undefined || value === "") return "—";
  if (typeof value === "object") return JSON.stringify(value);
  return String(value);
}
