export type ApiError = {
  code: string;
  message: string;
  details: Record<string, unknown>;
};

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL ?? "/api/v1";

function csrfToken() {
  return document.cookie
    .split("; ")
    .find((entry) => entry.startsWith("csrftoken="))
    ?.split("=")[1];
}

export async function apiRequest<T>(
  path: string,
  options: RequestInit = {},
  accessToken?: string | null,
): Promise<T> {
  const headers = new Headers(options.headers);
  headers.set("Content-Type", "application/json");
  const csrf = csrfToken();
  if (csrf && options.method && options.method !== "GET") {
    headers.set("X-CSRFToken", decodeURIComponent(csrf));
  }
  if (accessToken) {
    headers.set("Authorization", `Bearer ${accessToken}`);
  }

  const response = await fetch(`${apiBaseUrl}${path}`, {
    ...options,
    headers,
    credentials: "include",
  });
  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as {
      error?: ApiError;
    } | null;
    throw (
      body?.error ?? {
        code: "network_error",
        message: "Request failed.",
        details: {},
      }
    );
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}
