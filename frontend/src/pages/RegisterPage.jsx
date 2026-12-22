import { Link } from 'react-router-dom'

const inputClass =
  'w-full rounded-lg border border-gray-300 bg-white px-3.5 py-2.5 text-[0.95rem] text-ink outline-none transition focus:border-brand focus:ring-2 focus:ring-brand/20'

export default function RegisterPage() {
  return (
    <div>
      <h1 className="mb-1.5 text-[1.6rem] font-bold leading-tight text-ink">Crear cuenta</h1>
      <p className="mb-6 text-muted">Registrate para crear tu tienda y empezar a vender.</p>

      <form className="flex flex-col gap-4" onSubmit={(event) => event.preventDefault()}>
        <label className="flex flex-col gap-1.5 text-sm font-medium text-ink">
          <span>Nombre</span>
          <input type="text" name="name" placeholder="Tu nombre" autoComplete="name" className={inputClass} />
        </label>
        <label className="flex flex-col gap-1.5 text-sm font-medium text-ink">
          <span>Email</span>
          <input type="email" name="email" placeholder="tu@email.com" autoComplete="email" className={inputClass} />
        </label>
        <label className="flex flex-col gap-1.5 text-sm font-medium text-ink">
          <span>Contraseña</span>
          <input
            type="password"
            name="password"
            placeholder="Mínimo 8 caracteres"
            autoComplete="new-password"
            className={inputClass}
          />
        </label>
        <button
          type="submit"
          className="mt-1 inline-flex items-center justify-center rounded-lg bg-brand px-5 py-3 text-[0.95rem] font-semibold text-white transition hover:bg-brand-dark"
        >
          Crear mi cuenta
        </button>
      </form>

      <p className="mt-5 text-center text-sm text-muted">
        ¿Ya tenés cuenta? <Link to="/login">Ingresar</Link>
      </p>
      <p className="mt-4 rounded-lg bg-surface-alt px-3.5 py-3 text-[0.82rem] leading-relaxed text-muted">
        Demo visual: el registro se conectará a la API en la etapa de autenticación.
      </p>
    </div>
  )
}
