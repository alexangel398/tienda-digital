import { Link } from 'react-router-dom'
import { useState } from 'react'
import { registerOwner } from '../lib/api.js'

const inputClass =
  'w-full rounded-lg border border-gray-300 bg-white px-3.5 py-2.5 text-[0.95rem] text-ink outline-none transition focus:border-brand focus:ring-2 focus:ring-brand/20'

export default function RegisterPage() {
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  async function handleSubmit(event) {
    event.preventDefault()
    const form = event.currentTarget
    const formData = new FormData(form)

    setError('')
    setSuccess('')
    setIsSubmitting(true)

    try {
      await registerOwner({
        nombre: formData.get('nombre').trim(),
        email: formData.get('email').trim(),
        password: formData.get('password'),
        codigoInvitacion: formData.get('codigo_invitacion').trim(),
        aceptaTerminos: formData.get('acepta_terminos') === 'on',
      })
      form.reset()
      setSuccess(
        'Cuenta creada. Ya puedes iniciar sesión. En desarrollo, el correo de verificación aparece en la terminal de Django.',
      )
    } catch (requestError) {
      setError(requestError.message || 'No se pudo crear la cuenta. Inténtalo de nuevo.')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div>
      <h1 className="mb-1.5 text-[1.6rem] font-bold leading-tight text-ink">Crear cuenta</h1>
      <p className="mb-6 text-muted">Registrate para crear tu cuenta de dueño.</p>

      <form className="flex flex-col gap-4" onSubmit={handleSubmit}>
        <label className="flex flex-col gap-1.5 text-sm font-medium text-ink">
          <span>Nombre</span>
          <input
            type="text"
            name="nombre"
            placeholder="Tu nombre"
            autoComplete="name"
            maxLength={120}
            required
            className={inputClass}
          />
        </label>
        <label className="flex flex-col gap-1.5 text-sm font-medium text-ink">
          <span>Email</span>
          <input
            type="email"
            name="email"
            placeholder="tu@email.com"
            autoComplete="email"
            required
            className={inputClass}
          />
        </label>
        <label className="flex flex-col gap-1.5 text-sm font-medium text-ink">
          <span>Contraseña</span>
          <input
            type="password"
            name="password"
            placeholder="Mínimo 8 caracteres"
            autoComplete="new-password"
            minLength={8}
            required
            className={inputClass}
          />
        </label>

        <label className="flex items-start gap-2 text-sm text-ink">
          <input type="checkbox" name="acepta_terminos" required className="mt-1 accent-brand" />
          <span>Acepto los términos y condiciones del servicio.</span>
        </label>

        {error && (
          <p role="alert" className="rounded-lg bg-red-50 px-3.5 py-3 text-sm text-red-700">
            {error}
          </p>
        )}
        {success && (
          <p role="status" className="rounded-lg bg-green-50 px-3.5 py-3 text-sm text-green-800">
            {success}
          </p>
        )}

        <button
          type="submit"
          disabled={isSubmitting}
          className="mt-1 inline-flex items-center justify-center rounded-lg bg-brand px-5 py-3 text-[0.95rem] font-semibold text-white transition hover:bg-brand-dark"
        >
          {isSubmitting ? 'Creando cuenta…' : 'Crear mi cuenta'}
        </button>
      </form>

      <p className="mt-5 text-center text-sm text-muted">
        ¿Ya tenés cuenta? <Link to="/login">Ingresar</Link>
      </p>
    </div>
  )
}
