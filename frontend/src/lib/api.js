const API_BASE_URL = import.meta.env.DEV
  ? '/api/v1'
  : `${(import.meta.env.VITE_API_URL || '/api').replace(/\/$/, '')}/v1`

function collectMessages(value) {
  if (typeof value === 'string') return [value]
  if (Array.isArray(value)) return value.flatMap(collectMessages)
  if (value && typeof value === 'object') return Object.values(value).flatMap(collectMessages)
  return []
}

async function postJson(path, body) {
  let response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      method: 'POST',
      credentials: 'include',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    })
  } catch {
    throw new Error('No se pudo conectar con Django. Confirma que el backend esté ejecutándose.')
  }

  const data = await response.json().catch(() => null)
  if (!response.ok) {
    const details = collectMessages(data?.error?.details).join(' ')
    throw new Error(details || data?.error?.message || 'No se pudo completar la solicitud.')
  }

  return data
}

export function registerOwner({ nombre, email, password, codigoInvitacion, aceptaTerminos }) {
  const body = { nombre, email, password, acepta_terminos: aceptaTerminos }
  if (codigoInvitacion) body.codigo_invitacion = codigoInvitacion

  return postJson('/auth/registro/', body)
}
