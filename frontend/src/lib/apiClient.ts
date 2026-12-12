const RAW_BASE_URL = import.meta.env.VITE_API_BASE_URL as string | undefined
export const API_BASE_URL = (
  RAW_BASE_URL ?? (import.meta.env.DEV ? '/api' : 'http://127.0.0.1:8000')
).replace(/\/+$/, '')

export class ApiError extends Error {
  status: number
  detail: string

  constructor(status: number, detail: string) {
    super(detail)
    this.name = 'ApiError'
    this.status = status
    this.detail = detail
  }
}

async function parseErrorDetail(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: unknown }
    if (typeof body.detail === 'string' && body.detail.trim().length > 0) {
      return body.detail
    }
    if (Array.isArray(body.detail) && body.detail.length > 0) {
      const first = body.detail[0] as { msg?: unknown }
      if (typeof first?.msg === 'string') {
        return first.msg
      }
    }
  } catch {
    // Fallback to HTTP status text when body is not JSON.
  }
  return `Errore HTTP ${response.status}`
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const headers: Record<string, string> = {
    ...(init?.headers as Record<string, string> | undefined),
  }
  if (init?.body !== undefined && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json'
  }

  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers,
    })
  } catch {
    throw new ApiError(
      0,
      `Impossibile contattare il server backend (${API_BASE_URL}). Verifica che il backend FastAPI sia avviato sulla porta 8000.`,
    )
  }

  if (!response.ok) {
    const detail = await parseErrorDetail(response)
    throw new ApiError(response.status, detail)
  }

  if (response.status === 204) {
    return undefined as T
  }

  return (await response.json()) as T
}

export const apiClient = {
  get: <T>(path: string): Promise<T> => request<T>(path, { method: 'GET' }),
  post: <TResponse, TBody>(path: string, body: TBody): Promise<TResponse> =>
    request<TResponse>(path, {
      method: 'POST',
      body: JSON.stringify(body),
    }),
  delete: <T = void>(path: string): Promise<T> =>
    request<T>(path, { method: 'DELETE' }),
}
