// Small fetch wrapper shared by all API modules.
// - sends the session cookie
// - adds the CSRF header Spring Security expects on POST/PUT/DELETE
// - turns the backend ErrorResponse JSON into an ApiError with status, message and field errors

export const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8080';
export const GOOGLE_LOGIN_URL = `${BACKEND_URL}/oauth2/authorization/google`;

export class ApiError extends Error {
  constructor(status, message, fieldErrors = {}) {
    super(message);
    this.status = status;
    this.fieldErrors = fieldErrors;
  }
}

function readCookie(name) {
  const match = document.cookie.split('; ').find((c) => c.startsWith(`${name}=`));
  return match ? decodeURIComponent(match.split('=')[1]) : null;
}

/** Listeners notified on 401 so the app can send the user back to the login page. */
const unauthorizedListeners = new Set();
export function onUnauthorized(listener) {
  unauthorizedListeners.add(listener);
  return () => unauthorizedListeners.delete(listener);
}

export async function request(path, { method = 'GET', body, params } = {}) {
  let url = path;
  if (params) {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') query.append(key, value);
    });
    if ([...query].length) url += `?${query}`;
  }

  const headers = { Accept: 'application/json' };
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  if (method !== 'GET') {
    const csrf = readCookie('XSRF-TOKEN');
    if (csrf) headers['X-XSRF-TOKEN'] = csrf;
  }

  let response;
  try {
    response = await fetch(url, {
      method,
      headers,
      credentials: 'include',
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiError(0, 'Cannot reach the server. Is the backend running?');
  }

  const isJson = (response.headers.get('content-type') || '').includes('application/json');
  const data = isJson ? await response.json().catch(() => null) : null;

  if (!response.ok) {
    if (response.status === 401) unauthorizedListeners.forEach((l) => l());
    const message =
      data?.message ||
      (response.status === 403
        ? 'You do not have permission to perform this action (or your session expired, please reload).'
        : `Request failed (${response.status})`);
    throw new ApiError(response.status, message, data?.fieldErrors || {});
  }
  return data;
}
