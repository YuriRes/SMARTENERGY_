// Cliente HTTP fino sobre fetch. Em dev, o base é vazio e o Vite faz proxy de /v1.
const BASE = import.meta.env.VITE_API_BASE ?? ''

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

type Detail = string | Array<{ msg?: string }> | undefined

function mensagemDeErro(status: number, detail: Detail): string {
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) return detail.map((d) => d.msg ?? '').filter(Boolean).join('; ')
  return `Erro ${status}`
}

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method,
    headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
  })

  if (res.status === 204) return undefined as T

  const text = await res.text()
  const data: unknown = text ? JSON.parse(text) : null

  if (!res.ok) {
    const detail = (data as { detail?: Detail } | null)?.detail
    throw new ApiError(res.status, mensagemDeErro(res.status, detail))
  }
  return data as T
}

export const api = {
  get: <T>(path: string) => request<T>('GET', path),
  post: <T>(path: string, body: unknown) => request<T>('POST', path, body),
  del: (path: string) => request<void>('DELETE', path),
}

// Baixa um arquivo binário (ex.: Parquet). O `api` acima é JSON-only, por isso um
// caminho próprio: valida a resposta e dispara o download via <a download> temporário.
export async function downloadBlob(path: string, filename: string): Promise<void> {
  const res = await fetch(`${BASE}${path}`)
  if (!res.ok) {
    const text = await res.text()
    const data = text ? (JSON.parse(text) as { detail?: Detail } | null) : null
    throw new ApiError(res.status, mensagemDeErro(res.status, data?.detail))
  }
  const url = URL.createObjectURL(await res.blob())
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  a.remove()
  URL.revokeObjectURL(url)
}
