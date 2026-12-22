import { Link } from 'react-router-dom'

const inputClass =
  'w-full rounded-lg border border-gray-300 bg-white px-3.5 py-2.5 text-[0.95rem] text-ink outline-none transition focus:border-brand focus:ring-2 focus:ring-brand/20'

export default function LoginPage() {
  return (
    <div>
      <h1 className="mb-1.5 text-[1.6rem] font-bold leading-tight text-ink">Ingresar</h1>
      <p className="mb-6 text-muted">Accedé al panel para administrar tu tienda.</p>

      <form className="flex flex-col gap-4" onSubmit={(event) => event.preventDefault()}>
        <label className="flex flex-col gap-1.5 text-sm font-medium text-ink">
          <span>Email</span>
          <input type="email" name="email" placeholder="tu@email.com" autoComplete="email" className={inputClass} />
        </label>
        <label className="flex flex-col gap-1.5 text-sm font-medium text-ink">
          <span>Contraseña</span>
          <input
            type="password"
            name="password"
            placeholder="••••••••"
            autoComplete="current-password"
            className={inputClass}
          />
        </label>
        <button
          type="submit"
          className="mt-1 inline-flex items-center justify-center rounded-lg bg-brand px-5 py-3 text-[0.95rem] font-semibold text-white transition hover:bg-brand-dark"
        >
          Entrar al panel
        </button>
      </form>

      <p className="mt-5 text-center text-sm text-muted">
        ¿Todavía no tenés cuenta? <Link to="/registro">Crear cuenta</Link>
      </p>
      <p className="mt-4 rounded-lg bg-surface-alt px-3.5 py-3 text-[0.82rem] leading-relaxed text-muted">
        Demo visual: el inicio de sesión se conectará a la API (<code>/api/v1/auth/login/</code>) en la etapa de
        integración.
      </p>
    </div>
  )
}
