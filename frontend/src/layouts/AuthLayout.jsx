import { Outlet } from 'react-router-dom'

export default function AuthLayout() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-6 bg-gradient-to-b from-indigo-50 to-surface-alt px-4 py-8">
      <div className="flex items-center gap-4">
        <span className="inline-flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-brand text-base font-bold tracking-wide text-white">
          TD
        </span>
        <div>
          <p className="text-xl font-bold text-ink">Tienda Digital</p>
          <p className="mt-0.5 text-sm text-muted">Tu tienda online, lista para vender por WhatsApp.</p>
        </div>
      </div>

      <main className="w-full max-w-[440px] rounded-2xl border border-line bg-white p-8 shadow-sm">
        <Outlet />
      </main>

      <p className="text-sm text-muted">Panel para dueños de tiendas · MVP</p>
    </div>
  )
}
